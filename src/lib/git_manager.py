from pathlib import Path
import subprocess
import sys

from src.lib.utils.singleton import Singleton
from src.objects.git_objects import GitFileChange, GitFileStatus, GitStatusResult


class GitManager(metaclass=Singleton):
    def __init__(self, cwd: Path):
        self.cwd = cwd
        
    def run_git_command(self, *args: str):
        try:
            result = subprocess.run(
                ["git", *args],
                cwd=self.cwd,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            print(f"Git error: {e.stderr}", file=sys.stderr)
            return None
        
    @property
    def branch(self):
        res = self.run_git_command("branch", "--show-current")
        if res is None:
            return "unknown"
        
        return res
    
    def status(self) -> GitStatusResult:
        raw = self.run_git_command("status", "--porcelain=v2", "-z", "--branch")
        if raw is None:
            return GitStatusResult(branch="unknown", clean=False)

        # Split on null bytes
        entries = raw.split("\0")
        if entries and not entries[-1]:
            entries.pop()

        status_res = GitStatusResult(branch=self.branch)
        staged: list[GitFileChange] = []
        unstaged: list[GitFileChange] = []
        untracked: list[GitFileChange] = []
        conflicts: list[GitFileChange] = []

        for entry in entries:
            if not entry.strip():
                continue

            # --- Header lines ---
            if entry.startswith("#"):
                fields = entry[2:].split()
                for field in fields:
                    if field.startswith("branch.head "):
                        status_res.branch = field.split(" ", 1)[1]
                    elif field.startswith("branch.ab "):
                        ab = field.split(" ", 1)[1]
                        if ab.startswith("+"):
                            parts = ab[1:].split("-")
                            status_res.ahead = int(parts[0]) if parts[0] else 0
                            status_res.behind = int(parts[1]) if len(parts) > 1 else 0
                continue

            # --- File entries ---
            parts = entry.split()

            kind = parts[0]

            # Untracked: ? path
            if kind == "?":
                path = " ".join(parts[1:])
                untracked.append(GitFileChange(GitFileStatus.UNTRACKED, path))
                continue
            if len(parts) < 9:
                continue

            # Ordinary changed file: 1 XY SUB ...
            if kind == "1":
                xy = parts[1]  # e.g., ".M" or "M."
                index_char, worktree_char = xy[0], xy[1]

                def to_status(c: str):
                    if c in ". ":
                        return None
                    try:
                        return GitFileStatus(c)
                    except ValueError:
                        return None

                index_status = to_status(index_char)
                worktree_status = to_status(worktree_char)

                # Path starts at index 8
                path_str = " ".join(parts[8:])

                # Handle renames: "old/path -> new/path"
                original_path = None
                if " -> " in path_str:
                    original_path, path = path_str.split(" -> ", 1)
                else:
                    path = path_str

                # Use worktree status for display; fallback to MODIFIED
                status = worktree_status or GitFileStatus.MODIFIED

                change = GitFileChange(
                    status=status,
                    path=path,
                    original_path=original_path
                )

                if index_status:
                    staged.append(change)
                elif worktree_status:
                    unstaged.append(change)
                continue

            # Conflicts (rare in v2): handle if needed later
            # For now: ignore unknown kinds

        status_res.staged = staged
        status_res.unstaged = unstaged
        status_res.untracked = untracked
        status_res.conflicts = conflicts
        status_res.clean = not (staged or unstaged or untracked or conflicts)

        return status_res
    
    def get_file_diff(self, file: GitFileChange):
        text = self.run_git_command("diff", "--no-prefix", "-U1000", file.path)

        if text is None:
            return []

        lines = text.splitlines()
        lines = [
            line for line in lines 
                if not line.startswith(("diff --git", "index", "---", "+++"))
                and not line.startswith("@@")
            ]
        if not lines[-1].startswith("\\"):
            lines.append(" ")
        
        return lines

