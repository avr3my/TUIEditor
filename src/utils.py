from pathlib import Path


def get_language_from_extension(path: Path) -> str:
    ext = path.suffix.lower()
    mapping = {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".json": "json",
        ".html": "html",
        ".css": "css",
        ".tcss": "css",
        ".md": "markdown",
        ".yml": "yaml",
        ".yaml": "yaml",
        ".c": "c",
        ".cpp": "cpp",
        ".h": "c",
        ".java": "java",
        ".rs": "rust",
        ".go": "go",
        ".sh": "bash",
    }
    return mapping.get(ext, None)
