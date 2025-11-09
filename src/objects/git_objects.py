from dataclasses import dataclass
from enum import Enum
from typing import Optional

class GitFileStatus(Enum):
    UNMODIFIED = "."
    MODIFIED = "M"
    ADDED = "A"
    DELETED = "D"
    RENAMED = "R"
    COPIED = "C"
    UNTRACKED = "?"
    IGNORED = "!"
    CONFLICT = "U"

@dataclass
class GitFileChange:
    status: GitFileStatus
    path: str
    original_path: Optional[str] = None  # for renames
    submodule: bool = False

@dataclass
class GitStatusResult:
    branch: str
    ahead: int = 0
    behind: int = 0
    staged: list[GitFileChange] = None
    unstaged: list[GitFileChange] = None
    untracked: list[GitFileChange] = None
    conflicts: list[GitFileChange] = None
    clean: bool = False

    def __post_init__(self):
        self.staged = self.staged or []
        self.unstaged = self.unstaged or []
        self.untracked = self.untracked or []
        self.conflicts = self.conflicts or []