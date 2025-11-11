from dataclasses import dataclass, field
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
    staged: list[GitFileChange] = field(default_factory=list)
    unstaged: list[GitFileChange] = field(default_factory=list)
    untracked: list[GitFileChange] = field(default_factory=list)
    conflicts: list[GitFileChange] = field(default_factory=list)
    clean: bool = False
