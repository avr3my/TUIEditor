from typing import TYPE_CHECKING

from src.constants import DOCUMNET_EMPTY
if TYPE_CHECKING:
    from src.editor import Editor
    
from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widget import Widget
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

    
class Sidebar(Widget):
    def __init__(self, editor: "Editor"):
        super().__init__()
        
        self.editor = editor 
        
        
    def compose(self) -> ComposeResult:
#        with Container(id="buttons"):
#            yield Button(label=DOCUMNET_EMPTY)
#            yield Button(label=DOCUMNET_EMPTY)
#            yield Button(label=DOCUMNET_EMPTY)
#            yield Button(label=DOCUMNET_EMPTY)
        with Container(id="tree"):
            yield DirectoryTree(self.editor.directory)
