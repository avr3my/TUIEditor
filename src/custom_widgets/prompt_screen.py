from textual.app import ComposeResult
from textual.widgets import Input, Label, Button
from textual.screen import ModalScreen
from textual.containers import Vertical

class PromptScreen(ModalScreen[str]):
    def __init__(self, prompt: str, place_holder: str = "", name = None, id = None, classes = None):
        self.prompt = prompt
        self.place_holder = place_holder
        super().__init__(name, id, classes)
    def compose(self) -> ComposeResult:
        yield Vertical(
            Label(self.prompt),
            Input(placeholder=self.place_holder),
            Button("OK", id="ok"),
        )

    def on_button_pressed(self, event: Button.Pressed):
        value = self.query_one(Input).value
        self.dismiss(value)

