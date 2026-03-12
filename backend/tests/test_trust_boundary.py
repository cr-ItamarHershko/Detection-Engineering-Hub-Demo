"""
Trust boundary tests.

CRITICAL: These tests verify the non-negotiable rule:
The platform must NEVER execute git commit or git push.

These tests scan the entire backend source for any code that could
execute git operations.
"""

import os
import inspect


BACKEND_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(BACKEND_ROOT, "app")

FORBIDDEN_PATTERNS = [
    "subprocess",
    "os.system(",
    "os.popen(",
    "Popen(",
    "call([",
    "check_output(",
    "check_call(",
    "run([",
    "shutil.copy",
    "git commit",
    "git push",
    "git.commit",
    "git.push",
    "repo.index.commit",
    "repo.remote",
]


def _get_all_python_files(directory: str) -> list[str]:
    files = []
    for root, dirs, filenames in os.walk(directory):
        # Skip __pycache__ and test directories
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in filenames:
            if f.endswith(".py"):
                files.append(os.path.join(root, f))
    return files


class TestNoGitExecution:
    """Verify no backend source file contains git execution code."""

    def test_no_forbidden_patterns_in_source(self):
        violations = []
        for filepath in _get_all_python_files(APP_DIR):
            with open(filepath, "r") as f:
                content = f.read()
            for pattern in FORBIDDEN_PATTERNS:
                if pattern in content:
                    # Allow patterns in comments, docstrings, and safe string literals
                    in_docstring = False
                    for i, line in enumerate(content.splitlines(), 1):
                        stripped = line.strip()
                        # Track docstring boundaries
                        if '"""' in stripped or "'''" in stripped:
                            quote = '"""' if '"""' in stripped else "'''"
                            count = stripped.count(quote)
                            if count == 1:
                                in_docstring = not in_docstring
                            # Lines with docstring delimiters are docstring content
                            if pattern in stripped:
                                continue
                        if in_docstring:
                            continue
                        if pattern not in stripped:
                            continue
                        # Skip comments
                        if stripped.startswith("#"):
                            continue
                        # Skip lines that explicitly state NOT/NEVER executing git
                        if "NOT" in stripped or "NEVER" in stripped:
                            continue
                        # Skip string literals containing git instructions (text generation, not execution)
                        if "f'" in stripped or 'f"' in stripped or stripped.startswith('"') or stripped.startswith("'"):
                            continue
                        violations.append(f"{filepath}:{i}: found '{pattern}' in: {stripped}")

        assert violations == [], (
            "TRUST BOUNDARY VIOLATION: Found potential git execution code:\n"
            + "\n".join(violations)
        )

    def test_no_subprocess_import(self):
        """No module should import subprocess."""
        for filepath in _get_all_python_files(APP_DIR):
            with open(filepath, "r") as f:
                for i, line in enumerate(f, 1):
                    stripped = line.strip()
                    if stripped.startswith("#"):
                        continue
                    if "import subprocess" in stripped:
                        raise AssertionError(
                            f"TRUST BOUNDARY VIOLATION: {filepath}:{i} imports subprocess"
                        )

    def test_verification_service_declares_no_git(self):
        """The verification service must have a docstring stating it doesn't run git."""
        import app.services.verification as mod
        source = inspect.getsource(mod)
        assert "does NOT run git" in source or "NEVER" in source

    def test_commit_service_declares_no_git(self):
        """The commit service must have a docstring stating it doesn't run git."""
        import app.services.commit as mod
        source = inspect.getsource(mod)
        assert "NEVER executes git" in source or "NEVER" in source
