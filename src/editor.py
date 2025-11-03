from dataclasses import dataclass
from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container
from textual.widgets import (
    DirectoryTree,
    TextArea,
    Footer,
    Tab,
    Tabs,
    Header,
    Tree,
    Button
)

from src.constants import DOCUMENT
from src.sidebar import Sidebar
import src.utils as utils




@dataclass
class OpenFile:
    path: Path
    tab_id: str
    file_content: str

class Editor(App):
    BINDINGS = [
        Binding("ctrl+s", "save_file", "Save File"),
        Binding("ctrl+t", "close_file", "Close File")
    ]
    CSS_PATH = "terminal_editor.tcss"
    
    def __init__(self, directory: Path):
        super().__init__()
        if not directory.is_dir():
            self.notify(f"Invalid directory '{directory}', Opening cwd", severity="warning")
            directory = Path.cwd()
        self.directory = directory.resolve()
        self.open_files: dict[Path, OpenFile] = {}
        
        
        self.title = "Terminal Editor"
        self.sub_title = self.directory

    def compose(self) -> ComposeResult:
        yield Header(icon="⌬")
        yield Sidebar(self)
        with Container():
            yield Tabs(id="tabs")
            yield TextArea.code_editor(id="editor", theme="css")
        yield Footer(show_command_palette=False)

    def on_mount(self) -> None:
        self.editor.display = False
        
    def get_tree(self):
        tree = Tree[Path](self.directory.name, self.directory)
        Editor.get_sub_tree(tree.root, self.directory)
        return tree
        
    @staticmethod
    def get_sub_tree(root, path: Path):
        children = items = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        for dir in children:
            if dir.is_dir():
                subroot = root.add(label=dir.name, data=dir)
                Editor.get_sub_tree(subroot, dir)
            else:
                root.add_leaf(label=f"{DOCUMENT} {dir.name}", data=dir)
        
        
    def on_tabs_tab_activated(self, event: Tabs.TabActivated) -> None:        
        path: Path = event.tab.__path__
        self.editor.language = utils.get_language_from_extension(path)
        self.editor.load_text(self.open_files[path].file_content)
        self.editor.display = True
        self.editor.focus()

    async def on_directory_tree_file_selected(self, event) -> None:
        try:
            path = getattr(event, "path", None)
            
            if path is None:
                node = getattr(event, "node", None)
                path = getattr(node, "data", None)
            if isinstance(path, Path):
                self.load_file(path)
                
        except Exception:
            self.notify("Failed to load file", severity="error")

    def load_file(self, path: Path) -> None:
        try:
            tabs = self.query_one(Tabs)
            path = path.resolve()
            if path in self.open_files:
                tab_id = self.open_files[path].tab_id
            else:
                tab = Tab(label=path.name)
                tab.__path__ = path
                tabs.add_tab(tab)
            
                file_content = path.read_text(encoding="utf-8")
                self.open_files[path] = OpenFile(
                    path=path,
                    tab_id=tab.id,
                    file_content=file_content
                )
                tab_id = tab.id
            tabs.active = tab_id            
            
        except Exception as e:
            text = f"Error reading file: {e}"
            self.notify(text, severity="error") 

    def action_close_file(self):
        tabs = self.query_one(Tabs)
        active_tab = tabs.active_tab
        if active_tab is not None:
            tabs.remove_tab(active_tab.id)
            del self.open_files[active_tab.__path__]
            self.editor.display = False
            
    async def action_save_file(self) -> None:
        try:
            tab = self.query_one(Tabs).active_tab
            if tab is None:
                raise ValueError("No active file")
            path: Path = tab.__path__
            path.write_text(self.editor.text, encoding="utf-8")
            self.notify("File saved.", severity="information")
        except Exception as e:
            self.notify(f"Error saving: {e}", severity="error")
        
    @property
    def editor(self):
        return self.query_one(TextArea)
