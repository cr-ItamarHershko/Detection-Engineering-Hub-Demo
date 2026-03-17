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
    """Execute notebook via papermill Python API; write output to _RUNS[run_id].
    env_vars: dict of environment variables to inject into the notebook kernel.
    """

    def _push(line: str):
        with _RUNS_LOCK:
            _RUNS[run_id]["output"].append(line)

    out_path = notebook_path.replace(".ipynb", "_out.ipynb")
    _push(f"[HUB] Starting notebook execution…\n")
    _push(f"[HUB] Rules directory: {rules_dir}\n")
    _push(f"[HUB] Notebook: {Path(notebook_path).name}\n\n")

    try:
        import papermill as pm
        import nbformat
        from io import StringIO

        class _PushHandler:
            """Custom progress handler that pushes cell outputs to the run store."""
            def notebook_start(self, nb, **kwargs):
                _push(f"[HUB] Notebook has {len(nb.cells)} cells\n")
            def cell_start(self, cell, cell_index, **kwargs):
                src = (cell.get("source") or "").strip()
                preview = (src[:60] + "…") if len(src) > 60 else src
                _push(f"\n[CELL {cell_index + 1}] {preview}\n")
            def cell_complete(self, cell, cell_index, **kwargs):
                for out in cell.get("outputs", []):
                    otype = out.get("output_type", "")
                    if otype in ("stream", "display_data", "execute_result"):
                        text = out.get("text", out.get("data", {}).get("text/plain", ""))
                        if isinstance(text, list):
                            text = "".join(text)
                        _push(_strip_ansi(text))
                    elif otype == "error":
                        _push(f"[ERROR] {out.get('ename')}: {out.get('evalue')}\n")
                        for tb in out.get("traceback", []):
                            _push(_strip_ansi(tb) + "\n")
            def notebook_complete(self, nb, **kwargs):
                _push(f"\n[HUB] All cells executed.\n")

        handler = _PushHandler()

        # Inject env vars into the OS environment before papermill runs
        # so the notebook kernel inherits them via os.environ
        _original_env = {}
        if env_vars:
            for k, v in env_vars.items():
                _original_env[k] = os.environ.get(k)
                os.environ[k] = str(v)
            _push(f"[HUB] Injected {len(env_vars)} environment variable(s): {', '.join(env_vars.keys())}\n")

        pm.execute_notebook(
            notebook_path,
            out_path,
            cwd=rules_dir,
            progress_bar=False,
            log_output=False,
            report_mode=False,
            kernel_name="python3",
        )

        # Restore original env
        for k, orig in _original_env.items():
            if orig is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = orig
        # Parse output notebook for any remaining outputs we might have missed
        if Path(out_path).exists():
            with open(out_path) as f:
                nb = json.load(f)
            _push("\n[HUB] ── Final cell outputs ──\n")
            for i, cell in enumerate(nb.get("cells", []), 1):
                if cell.get("cell_type") != "code":
                    continue
                cell_outputs = cell.get("outputs", [])
                if not cell_outputs:
                    continue
                _push(f"\n[CELL {i}]\n")
                for out in cell_outputs:
                    otype = out.get("output_type", "")
                    if otype in ("stream", "display_data", "execute_result"):
                        text = out.get("text", out.get("data", {}).get("text/plain", ""))
                        if isinstance(text, list):
                            text = "".join(text)
                        _push(_strip_ansi(text))
                    elif otype == "error":
                        _push(f"[ERROR] {out.get('ename')}: {out.get('evalue')}\n")
                        for tb in out.get("traceback", []):
                            _push(_strip_ansi(tb) + "\n")

        _push(f"\n[HUB] Execution finished successfully.\n")
        with _RUNS_LOCK:
            _RUNS[run_id]["status"] = "done"
            _RUNS[run_id]["exit_code"] = 0

    except Exception as exc:
        err_msg = str(exc)
        _push(f"\n[HUB] ERROR: {err_msg}\n")
        # If papermill wrote partial output, try to extract it
        if Path(out_path).exists():
            try:
                with open(out_path) as f:
                    nb = json.load(f)
                for i, cell in enumerate(nb.get("cells", []), 1):
                    for out in cell.get("outputs", []):
                        if out.get("output_type") == "error":
                            _push(f"[CELL {i} ERROR] {out.get('ename')}: {out.get('evalue')}\n")
            except Exception:
                pass

        with _RUNS_LOCK:
            _RUNS[run_id]["status"] = "error"
            _RUNS[run_id]["error"] = err_msg
            _RUNS[run_id]["exit_code"] = 1
    finally:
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

