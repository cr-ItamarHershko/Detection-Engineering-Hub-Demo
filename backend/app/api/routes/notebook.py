"""
Notebook execution API — run ipynb automation notebooks against uploaded rule files.

Accepts a .ipynb file + rule files, writes them to a temp directory,
executes the notebook via papermill Python API, and streams cell output back.

NOTE: This module uses papermill's Python API to execute notebooks.
It does NOT import subprocess or run git operations.
"""

import json
import os
import shutil
import tempfile
import threading
import time
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.models import User

router = APIRouter()

# In-memory store: run_id → {"status", "output": [str], "done": bool, "error": str|None}
_RUNS: dict[str, dict] = {}
_RUNS_LOCK = threading.Lock()


def _strip_ansi(text: str) -> str:
    import re
    return re.sub(r'\x1b\[[0-9;]*[mGKHF]', '', text)


def _stream_output(run_id: str, notebook_path: str, rules_dir: str, env_vars: dict | None = None):
    """Execute notebook via papermill with per-cell output streaming via a log handler.
    env_vars: injected into os.environ so the spawned kernel subprocess inherits them.
    """
    import logging

    def _push(line: str):
        with _RUNS_LOCK:
            _RUNS[run_id]["output"].append(line)

    out_path = notebook_path.replace(".ipynb", "_out.ipynb")
    _push(f"[HUB] Starting notebook execution…\n")
    _push(f"[HUB] Rules directory: {rules_dir}\n")
    _push(f"[HUB] Notebook: {Path(notebook_path).name}\n\n")

    # Inject env vars into os.environ so the spawned kernel subprocess inherits them
    _original_env = {}
    if env_vars:
        for k, v in env_vars.items():
            _original_env[k] = os.environ.get(k)
            os.environ[k] = str(v)
        _push(f"[HUB] Injected {len(env_vars)} env var(s): {', '.join(env_vars.keys())}\n\n")

    try:
        import papermill as pm
        import nbformat

        with open(notebook_path) as f:
            nb_meta = nbformat.read(f, as_version=4)
        total_code = sum(1 for c in nb_meta.cells if c.cell_type == "code")
        _push(f"[HUB] {len(nb_meta.cells)} cells total ({total_code} code cells)\n\n")

        def _push_cell_outputs(nb_data: dict, from_cell: int = 0) -> int:
            """Push outputs for all executed code cells starting from from_cell index.
            Returns the index of the last cell pushed."""
            code_idx = -1
            last_pushed = from_cell - 1
            for cell in nb_data.get("cells", []):
                if cell.get("cell_type") != "code":
                    continue
                code_idx += 1
                if code_idx < from_cell:
                    continue
                if cell.get("execution_count") is None:
                    continue  # not yet executed
                raw_src = cell.get("source") or ""
                src = ("".join(raw_src) if isinstance(raw_src, list) else raw_src).strip()
                preview = (src[:80].replace("\n", " ") + "…") if len(src) > 80 else src.replace("\n", " ")
                _push(f"\n[CELL {code_idx + 1}/{total_code}] {preview}\n")
                for out in cell.get("outputs", []):
                    otype = out.get("output_type", "")
                    if otype in ("stream", "display_data", "execute_result"):
                        text = out.get("text") or out.get("data", {}).get("text/plain", "")
                        if isinstance(text, list):
                            text = "".join(text)
                        if text:
                            _push(_strip_ansi(str(text)))
                    elif otype == "error":
                        _push(f"[ERROR] {out.get('ename')}: {out.get('evalue')}\n")
                        for tb in out.get("traceback", []):
                            _push(_strip_ansi(tb) + "\n")
                last_pushed = code_idx
            return last_pushed

        # ── Live watcher: poll output notebook every 3 s for new completed cells ─
        _last_cell_pushed = [-1]
        _watcher_done = threading.Event()

        def _watch():
            while not _watcher_done.wait(timeout=3):
                if not Path(out_path).exists():
                    continue
                try:
                    data = Path(out_path).read_text()
                    nb_data = json.loads(data)
                    pushed = _push_cell_outputs(nb_data, from_cell=_last_cell_pushed[0] + 1)
                    if pushed > _last_cell_pushed[0]:
                        _last_cell_pushed[0] = pushed
                except Exception:
                    pass  # file may be mid-write; retry next tick

        watcher = threading.Thread(target=_watch, daemon=True)
        watcher.start()

        try:
            pm.execute_notebook(
                notebook_path,
                out_path,
                cwd=str(Path(notebook_path).parent),
                progress_bar=False,
                log_output=False,
                report_mode=False,
                kernel_name="python3",
                execution_timeout=7200,
            )
        finally:
            _watcher_done.set()
            watcher.join(timeout=6)
            # Final guaranteed pass for any cells the watcher missed
            if Path(out_path).exists():
                try:
                    nb_final = json.loads(Path(out_path).read_text())
                    _push_cell_outputs(nb_final, from_cell=_last_cell_pushed[0] + 1)
                except Exception as _fe:
                    _push(f"[HUB] Warning: could not read final outputs: {_fe}\n")

        _push(f"\n[HUB] Execution finished successfully.\n")
        with _RUNS_LOCK:
            _RUNS[run_id]["status"] = "done"
            _RUNS[run_id]["exit_code"] = 0

    except Exception as exc:
        err_msg = str(exc)
        # CellExecutionError is very verbose — show first meaningful line
        first_line = next(
            (l.strip() for l in err_msg.splitlines() if l.strip() and not l.startswith("-")),
            err_msg[:300],
        )
        _push(f"\n[HUB] ERROR: {first_line}\n")

        # Salvage partial outputs from whatever papermill wrote
        if Path(out_path).exists():
            try:
                with open(out_path) as f:
                    nb_partial = json.load(f)
                _push("\n[HUB] ── Partial output from completed cells ──\n")
                for i, cell in enumerate(nb_partial.get("cells", []), 1):
                    if cell.get("cell_type") != "code":
                        continue
                    for out in cell.get("outputs", []):
                        otype = out.get("output_type", "")
                        if otype in ("stream", "display_data", "execute_result"):
                            text = out.get("text") or out.get("data", {}).get("text/plain", "")
                            if isinstance(text, list):
                                text = "".join(text)
                            if text:
                                _push(_strip_ansi(str(text)))
                        elif otype == "error":
                            _push(f"[CELL {i} ERROR] {out.get('ename')}: {out.get('evalue')}\n")
            except Exception:
                pass

        with _RUNS_LOCK:
            _RUNS[run_id]["status"] = "error"
            _RUNS[run_id]["error"] = err_msg
            _RUNS[run_id]["exit_code"] = 1

    finally:
        # Restore env vars
        for k, orig in _original_env.items():
            if orig is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = orig

        def _cleanup():
            time.sleep(300)
            try:
                shutil.rmtree(Path(notebook_path).parent, ignore_errors=True)
            except Exception:
                pass
        threading.Thread(target=_cleanup, daemon=True).start()

        with _RUNS_LOCK:
            _RUNS[run_id]["done"] = True


@router.post("/run")
async def start_notebook_run(
    notebook: UploadFile = File(..., description="The .ipynb notebook to execute"),
    rules: list[UploadFile] = File(default=[], description="Rule files to pass to the notebook"),
    supplemental_zips: list[UploadFile] = File(default=[], description="Zip archives to extract into working dir"),
    env_vars: Optional[str] = Form(default=None, description="JSON string of env vars to inject"),
    engine_id: Optional[int] = Form(default=None),
    current_user: User = Depends(get_current_user),
):
    """Start a notebook execution. Returns a run_id for polling."""
    if not notebook.filename.endswith(".ipynb"):
        raise HTTPException(400, "Only .ipynb notebook files are accepted")

    run_id = str(uuid.uuid4())
    tmp_dir = tempfile.mkdtemp(prefix=f"hub_run_{run_id[:8]}_")

    # Write notebook
    nb_path = os.path.join(tmp_dir, notebook.filename)
    nb_content = await notebook.read()
    with open(nb_path, "wb") as f:
        f.write(nb_content)

    # Write rule files into a rules/ sub-directory
    rules_dir = os.path.join(tmp_dir, "rules")
    os.makedirs(rules_dir, exist_ok=True)
    for rule_file in rules:
        rule_content = await rule_file.read()
        with open(os.path.join(rules_dir, rule_file.filename), "wb") as f:
            f.write(rule_content)

    # Extract supplemental zips into the working directory
    if supplemental_zips:
        import zipfile as _zipfile
        import io as _io
        for zf in supplemental_zips:
            zip_bytes = await zf.read()
            try:
                with _zipfile.ZipFile(_io.BytesIO(zip_bytes)) as zarch:
                    zarch.extractall(tmp_dir)
            except Exception as ze:
                raise HTTPException(400, f"Failed to extract zip '{zf.filename}': {ze}")

    # Parse env vars JSON
    parsed_env: dict = {}
    if env_vars:
        try:
            parsed_env = json.loads(env_vars)
        except Exception:
            raise HTTPException(400, "env_vars must be a valid JSON object string")

    with _RUNS_LOCK:
        _RUNS[run_id] = {
            "status": "running",
            "output": [],
            "done": False,
            "exit_code": None,
            "error": None,
        }

    t = threading.Thread(
        target=_stream_output,
        args=(run_id, nb_path, rules_dir, parsed_env or None),
        daemon=True,
    )
    t.start()

    return {"run_id": run_id, "status": "running"}


@router.get("/run/{run_id}/poll")
def poll_run_output(
    run_id: str,
    after: int = 0,
    current_user: User = Depends(get_current_user),
):
    """Non-streaming poll: returns all new output lines since `after` index."""
    with _RUNS_LOCK:
        run = _RUNS.get(run_id)
    if run is None:
        raise HTTPException(404, f"Run {run_id} not found")

    lines = run["output"][after:]
    return {
        "lines": lines,
        "next_after": after + len(lines),
        "done": run["done"],
        "status": run["status"],
        "exit_code": run.get("exit_code"),
    }


@router.get("/run/{run_id}/status")
def get_run_status(
    run_id: str,
    current_user: User = Depends(get_current_user),
):
    """Quick status check for a run."""
    with _RUNS_LOCK:
        run = _RUNS.get(run_id)
    if run is None:
        raise HTTPException(404, f"Run {run_id} not found")
    return {
        "run_id": run_id,
        "status": run["status"],
        "done": run["done"],
        "lines_count": len(run["output"]),
        "exit_code": run.get("exit_code"),
    }

