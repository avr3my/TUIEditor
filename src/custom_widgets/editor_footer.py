from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widget import Widget
from textual.widgets import Footer, Label

from src.lib.utils.editor_type import EditorType
from src.objects.constants import Icons


class EditorFooter(Footer):
    def __init__(self, editor: EditorType, *children: Widget):
        self.editor = editor
        super().__init__(*children)

    def compose(self) -> ComposeResult:
        with Horizontal():
            yield from super().compose()
            yield Label(
                f" {Icons.BRANCH} {self.editor.git_manager.branch}", id="footer-left"
            )
