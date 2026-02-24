"""Git Operations - Ferramentas práticas para operações Git."""

from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path
from typing import Any

from fastmcp import Context, FastMCP


def register(mcp: FastMCP) -> None:
    """Register git operations tools."""

    async def _run_git(*args: str, cwd: str = ".") -> tuple[str, str, int]:
        """Run a git command."""
        cmd = ("git", *args)
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=cwd,
        )
        stdout, stderr = await proc.communicate()
        return (
            stdout.decode().strip(),
            stderr.decode().strip(),
            proc.returncode,
        )

    @mcp.tool(name="git_status", description="Get git status with file counts")
    async def git_status(cwd: str = ".", ctx: Context = None) -> dict:
        """Get git status with additional context."""
        stdout, stderr, code = await _run_git("status", "--porcelain", cwd=cwd)

        if code != 0:
            return {"error": stderr or "Not a git repository"}

        lines = stdout.splitlines()
        staged = [l for l in lines if l.startswith("M") or l.startswith("A")]
        modified = [l for l in lines if l.startswith(" M")]
        untracked = [l for l in lines if l.startswith("??")]

        branch, _, _ = await _run_git("branch", "--show-current", cwd=cwd)

        return {
            "branch": branch or "(detached)",
            "staged": len(staged),
            "modified": len(modified),
            "untracked": len(untracked),
            "has_changes": len(lines) > 0,
        }

    @mcp.tool(name="git_diff_summary", description="Get a summary of changes")
    async def git_diff_summary(cwd: str = ".", ctx: Context = None) -> dict:
        """Get summary of changes."""
        staged, _, _ = await _run_git("diff", "--stat", "--cached", cwd=cwd)
        unstaged, _, _ = await _run_git("diff", "--stat", cwd=cwd)

        return {
            "staged": staged,
            "unstaged": unstaged,
        }

    @mcp.tool(name="git_log_short", description="Get recent commits in short form")
    async def git_log_short(
        limit: int = 10,
        cwd: str = ".",
        ctx: Context = None,
    ) -> list[dict]:
        """Get recent commits."""
        stdout, _, code = await _run_git("log", f"-{limit}", "--oneline", "--decorate", cwd=cwd)

        if code != 0:
            return []

        commits = []
        for line in stdout.splitlines():
            parts = line.split(" ", 1)
            if len(parts) == 2:
                commits.append({"sha": parts[0], "message": parts[1]})

        return commits

    @mcp.tool(name="git_branches", description="List local and remote branches")
    async def git_branches(cwd: str = ".", ctx: Context = None) -> dict:
        """List branches."""
        local, _, _ = await _run_git("branch", cwd=cwd)
        remote, _, _ = await _run_git("branch", "-r", cwd=cwd)

        current, _, _ = await _run_git("branch", "--show-current", cwd=cwd)

        return {
            "current": current or "(detached)",
            "local": [b.strip().replace("* ", "") for b in local.splitlines() if b.strip()],
            "remote": [b.strip() for b in remote.splitlines() if b.strip()],
        }

    @mcp.tool(name="git_file_history", description="Get commit history for a file")
    async def git_file_history(
        file_path: str,
        limit: int = 10,
        ctx: Context = None,
    ) -> list[dict]:
        """Get file history."""
        stdout, _, code = await _run_git("log", f"-{limit}", "--oneline", "--", file_path)

        if code != 0:
            return []

        commits = []
        for line in stdout.splitlines():
            parts = line.split(" ", 1)
            if len(parts) == 2:
                commits.append({"sha": parts[0], "message": parts[1]})

        return commits

    @mcp.tool(name="git_find_commit", description="Find commit that introduced a string")
    async def git_find_commit(
        search: str,
        cwd: str = ".",
        ctx: Context = None,
    ) -> list[dict]:
        """Find commits containing a string."""
        stdout, _, code = await _run_git("log", "-S", search, "--oneline", "-10", cwd=cwd)

        if code != 0:
            return []

        commits = []
        for line in stdout.splitlines():
            parts = line.split(" ", 1)
            if len(parts) == 2:
                commits.append({"sha": parts[0], "message": parts[1]})

        return commits

    @mcp.tool(name="git_show_commit", description="Show commit details")
    async def git_show_commit(
        sha: str,
        cwd: str = ".",
        ctx: Context = None,
    ) -> dict:
        """Show commit details."""
        msg, _, code = await _run_git("show", sha, "--no-patch", cwd=cwd)

        if code != 0:
            return {"error": "Commit not found"}

        diff, _, _ = await _run_git("show", sha, "--stat", cwd=cwd)

        return {
            "sha": sha,
            "message": msg,
            "stats": diff,
        }

    @mcp.tool(name="git_current_branch", description="Get current branch name")
    async def git_current_branch(cwd: str = ".", ctx: Context = None) -> dict:
        """Get current branch."""
        branch, _, code = await _run_git("branch", "--show-current", cwd=cwd)

        if code != 0:
            return {"error": "Not a git repository"}

        return {"branch": branch or "(detached HEAD)"}

    @mcp.tool(name="git_stash_list", description="List git stashes")
    async def git_stash_list(cwd: str = ".", ctx: Context = None) -> list[dict]:
        """List stashes."""
        stdout, _, code = await _run_git("stash", "list", cwd=cwd)

        if code != 0:
            return []

        stashes = []
        for i, line in enumerate(stdout.splitlines()):
            stashes.append({"index": i, "description": line})

        return stashes
