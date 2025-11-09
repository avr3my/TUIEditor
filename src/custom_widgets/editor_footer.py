from typing import TYPE_CHECKING

from src.objects.constants import Icons
if TYPE_CHECKING:
    from src.editor import Editor

from textual.widgets import Footer, Label
from textual.containers import Horizontal
from textual.app import ComposeResult
from textual.widget import Widget

class EditorFooter(Footer):
    def __init__(self, editor: "Editor", *children: Widget, name = None, id = None, classes = None, disabled = False, show_command_palette = True, compact = False):
        self.editor = editor
        super().__init__(*children, name=name, id=id, classes=classes, disabled=disabled, show_command_palette=show_command_palette, compact=compact)
    def compose(self) -> ComposeResult:
        with Horizontal():
            yield from super().compose()
            yield Label(f" {Icons.BRANCH} {self.editor.git_manager.branch}", id="footer-left")
