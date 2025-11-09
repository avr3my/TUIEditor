from typing import TYPE_CHECKING
from winsound import Beep
from textual.widget import Widget
from textual.widgets import Label
from textual.containers import Vertical
from rich.text import Text
from rich.style import Style

if TYPE_CHECKING:
    from src.editor import Editor
from src.objects.git_objects import GitFileChange


class DiffViewer(Widget):
    def __init__(self, editor: "Editor", *children: Widget, name=None, id=None, classes=None, disabled=False, markup=True):
        self.editor = editor
        super().__init__(*children, name=name, id=id, classes=classes, disabled=disabled, markup=markup)

    def compose(self):
        yield Vertical(id="left-numbers")
        yield Vertical(id="left")
        yield Vertical(id="right-numbers")
        yield Vertical(id="right")

    def load_change(self, file: GitFileChange):

        self.focus()
        lines = self.editor.git_manager.get_file_diff(file)

        line_number_new = 0
        line_number_old = 0
        
        left_numbers = []
        right_numbers = []

        old_lines = []
        new_lines = []
        
        line_numbers = {
            "left": [],
            "right": []
        }
        
        def add_number(left: int | None, right: int | None):
            line_numbers["left"].append(
                Text(f"{left:4d}" if left is not None else "", style="grey")
            )
            line_numbers["right"].append(
                Text(f"{right:4d}" if right is not None else "", style="grey")
            )

        for line in lines:
            prefix = line[:1]
            content = line[1:]

            if prefix == "-":
                line_number_old += 1
                old_lines.append(Text(content, style=Style(bgcolor="dark_red")))
                new_lines.append(Text(""))
                add_number(line_number_old, None)
            elif prefix == "+":
                line_number_new += 1
                old_lines.append(Text(""))
                new_lines.append(Text(content, style=Style(bgcolor="chartreuse4")))
                add_number(None, line_number_new)
            elif prefix == "\\":
                add_number(None, None)
                continue
            else:
                line_number_new += 1
                line_number_old += 1
                line = Text(content, style="white")
                old_lines.append(line)
                new_lines.append(line)
                add_number(line_number_old, line_number_new)
                
                

        left = self.query_one("#left", Vertical)
        left_numbers = self.query_one("#left-numbers", Vertical)
        right = self.query_one("#right", Vertical)
        right_numbers = self.query_one("#right-numbers", Vertical)

        left.remove_children()
        left_numbers.remove_children()
        right.remove_children()
        right_numbers.remove_children()
        
        left_numbers.mount_all(Label(t) for t in line_numbers["left"])
        left.mount_all(Label(t) for t in old_lines)
        right_numbers.mount_all(Label(t) for t in line_numbers["right"])
        right.mount_all(Label(t) for t in new_lines)
