from pathlib import Path
from typing import cast

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container
from textual.widgets import (
    TextArea,
    Tabs,
    Header
)

from src.lib.file_manager import FileManager
from src.lib.utils import general
from src.lib.logger import Logger
from src.custom_widgets.tab import Tab
from src.pages.diff_viewer import DiffViewer
from src.custom_widgets.editor_footer import EditorFooter
from src.lib.git_manager import GitManager
from src.objects.git_objects import GitFileChange
from src.custom_widgets.prompt_screen import PromptScreen
from src.pages.sidebar import Sidebar


class Editor(App):
    BINDINGS = [
        Binding("ctrl+s", "save_file", "Save File"),
        Binding("ctrl+t", "close_file", "Close File")
    ]
    CSS_PATH = "terminal_editor.tcss"
    
    def __init__(self, directory: Path):
        super().__init__()
        self.logger = Logger()

        if not directory.is_dir():
            self.logger.warning(f"Invalid directory", directory)
            self.notify(f"Invalid directory '{directory}', Opening cwd", severity="warning")
            directory = Path.cwd()
        self.directory = directory.resolve()
        
        self.file_manager = FileManager(self)
        self.git_manager = GitManager(self.directory)
        
        self.title = "Terminal Editor"
        self.sub_title = str(self.directory)
        

    def compose(self) -> ComposeResult:
        yield Header(icon="⌬")
        
        yield Sidebar(self)
        with Container(id="main"):
            yield Tabs(id="tabs")
            yield TextArea.code_editor(id="editor", theme="css")
            yield DiffViewer(self, id="diff-viewer")

        yield EditorFooter(self)

    def on_mount(self) -> None:
        self.editor_window.display = False
        self.diff_window.display = False
        
    def popup(self, prompt: str, place_holder: str):
        result = self.push_screen_wait(PromptScreen(prompt, place_holder))
        return result
        
    def on_tabs_tab_activated(self, event: Tabs.TabActivated) -> None:  
        tab = cast(Tab[Path | GitFileChange], event.tab)
        if isinstance(tab.data, Path):
            self.handle_open_file(tab.data)
        elif isinstance(tab.data, GitFileChange):
            self.handle_open_git_change(tab.data)
        else:
            self.notify(f"Invalid tab type {type(tab.data)}", severity="error")
        
    def handle_open_file(self, path: Path):
        self.diff_window.display = False
        
        self.editor_window.language = general.get_language_from_extension(path)
        self.editor_window.load_text(self.file_manager.open_files[path].file_content)
        self.editor_window.display = True
        self.editor_window.focus()
        
    def handle_open_git_change(self, file_change: GitFileChange):
        self.editor_window.display = False
        
        self.diff_window.load_change(file_change)
        self.diff_window.display = True

    def action_save_file(self) -> None:
        self.file_manager.save_file()

    async def action_close_file(self):
        await self.file_manager.close_file()     
        
    @property
    def editor_window(self):
        return self.query_one(TextArea)
    
    @property
    def diff_window(self):
        return self.query_one(DiffViewer)
    
    def disable_binding(self, key: str):
        vals = self._bindings.get_bindings_for_key(key)
        self._bindings.bind(key, vals[0].action, show=False)

        self.refresh_bindings()
