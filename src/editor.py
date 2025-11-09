from dataclasses import dataclass
from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container
from textual.widgets import (
    TextArea,
    Tabs,
    Header
)
from src.lib.logger import logger
from src.objects.constants import Icons
from src.custom_widgets.tab import Tab
from src.objects.general import OpenFile
from src.pages.diff_viewer import DiffViewer
from src.custom_widgets.editor_footer import EditorFooter
from src.lib.git_manager import GitManager
from src.objects.git_objects import GitFileChange
from src.custom_widgets.prompt_screen import PromptScreen
from src.pages.sidebar import Sidebar
import src.lib.utils as utils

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
        self.git_manager = GitManager(self.directory)
        
        self.title = "Terminal Editor"
        self.sub_title = self.directory
        
        self.logger = logger

    def compose(self) -> ComposeResult:
        yield Header(icon="⌬")
        yield Sidebar(self)
        with Container(id="main"):
            yield Tabs(id="tabs")
            yield TextArea.code_editor(id="editor", theme="css")
            yield DiffViewer(self)
            
        yield EditorFooter(self)
        
    def popup(self, prompt: str, place_holder: str):
        result = self.push_screen_wait(PromptScreen(prompt, place_holder))
        return result

    def on_mount(self) -> None:
        self.editor_window.display = False
        self.diff_window.display = False
        
    def on_tabs_tab_activated(self, event: Tabs.TabActivated) -> None:  
        tab: Tab[Path | GitFileChange] = event.tab
        if isinstance(tab.data, Path):
            self.handle_open_file(tab.data)
        elif isinstance(tab.data, GitFileChange):
            self.handle_open_git_change(tab.data)
        else:
            self.notify(f"Invalid tab type {type(tab.data)}")
        
    def handle_open_file(self, path: Path):
        self.diff_window.display = False
        
        self.editor_window.language = utils.get_language_from_extension(path)
        self.editor_window.load_text(self.open_files[path].file_content)
        self.editor_window.display = True
        self.editor_window.focus()
        
    def handle_open_git_change(self, file_change: GitFileChange):
        self.editor_window.display = False
        
        self.diff_window.load_change(file_change)
        self.diff_window.display = True
    
    def on_directory_tree_file_selected(self, event) -> None:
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
                tab = Tab(path, label=path.name)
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
            tabs.remove_tab(tab)
            self.notify(text, severity="error") 

    async def action_close_file(self):
        tabs = self.query_one(Tabs)
        active_tab: Tab = tabs.active_tab
        if active_tab is not None and isinstance(active_tab.data, Path):
            await tabs.remove_tab(active_tab.id)
            del self.open_files[active_tab.data]
            self.editor_window.display = False
        
        if tabs.tab_count == 0:
            self.disable_binding("ctrl+s")
            self.disable_binding("ctrl+t")
            
    def action_save_file(self) -> None:
        try:
            tab: Tab = self.query_one(Tabs).active_tab
            if tab is None or not isinstance(tab.data, Path):
                raise ValueError("No active file")
            path = tab.data
            path.write_text(self.editor_window.text, encoding="utf-8")
            self.notify("File saved.", severity="information")
        except Exception as e:
            self.notify(f"Error saving: {e}", severity="error")
        
    @property
    def editor_window(self):
        return self.query_one(TextArea)
    
    @property
    def diff_window(self):
        return self.query_one(DiffViewer)
    
    def disable_binding(self, key: str):
        vals = self._bindings.get_bindings_for_key(key)
        self.logger.warning(vals)
        self._bindings.bind(key, vals[0].action, show=False)

        self.refresh_bindings()

