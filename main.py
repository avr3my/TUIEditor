

from pathlib import Path
import sys

from src.editor import Editor


# change for dif editor

if __name__ == "__main__":
    if len(sys.argv) < 2:
        path = Path.cwd()
    else:
        path = Path(sys.argv[1]) 
    te = Editor(path)
    te.run()
