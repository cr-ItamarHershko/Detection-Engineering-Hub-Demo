"""Tests for commit message and git instruction generation.

CRITICAL: These tests verify that the commit service NEVER executes git commands.
It only generates text strings.
"""

import inspect

from app.services.commit import generate_commit_message, generate_git_instructions
from app.models.models import ReleaseType


class TestGenerateCommitMessage:
    def test_sprint_message(self):
        msg = generate_commit_message("1.2.0", ReleaseType.SPRINT, 10, 5, 3, 2)
        assert "Sprint Release" in msg
        assert "v1.2.0" in msg
        assert "+5 added" in msg
        assert "~3 modified" in msg
        assert "-2 removed" in msg

    def test_hotfix_message(self):
        msg = generate_commit_message("1.2.1", ReleaseType.HOT_FIX, 2, 1, 1, 0)
        assert "Hot Fix" in msg
        assert "v1.2.1" in msg

    def test_with_description(self):
        msg = generate_commit_message("1.0.0", ReleaseType.SPRINT, 1, 1, 0, 0, "test desc")
        assert "test desc" in msg


class TestGenerateGitInstructions:
    def test_returns_list_of_strings(self):
        steps = generate_git_instructions("1.0.0", ReleaseType.SPRINT, "msg")
        assert isinstance(steps, list)
        assert all(isinstance(s, str) for s in steps)

    def test_contains_manual_warning(self):
        steps = generate_git_instructions("1.0.0", ReleaseType.SPRINT, "msg")
        joined = "\n".join(steps)
        assert "does NOT commit" in joined or "does NOT" in joined

    def test_contains_git_commands(self):
        steps = generate_git_instructions("1.0.0", ReleaseType.SPRINT, "msg")
        joined = "\n".join(steps)
        assert "git commit" in joined
        assert "git push" in joined
        assert "git rev-parse HEAD" in joined


class TestCommitServiceDoesNotExecuteGit:
    """Verify the commit service module has no subprocess or os.system imports."""

    def test_no_subprocess_import(self):
        import app.services.commit as mod
        source = inspect.getsource(mod)
        assert "subprocess" not in source
        assert "os.system" not in source
        assert "os.popen" not in source
        assert "shutil" not in source

    def test_no_execution_functions(self):
        import app.services.commit as mod
        # Module should not have any callable that runs shell commands
        assert not hasattr(mod, "run")
        assert not hasattr(mod, "execute")
        assert not hasattr(mod, "shell")
