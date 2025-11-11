from dataclasses import dataclass
from pathlib import Path


@dataclass
class OpenFile:
    path: Path
    tab_id: str
    file_content: str
