from textual.app import ComposeResult
from textual.widgets import Input, Label, Button
from textual.screen import ModalScreen
from textual.containers import Vertical, Horizontal

class PromptScreen(ModalScreen[str]):
    def __init__(self, prompt: str, place_holder: str = "", name = None, id = None, classes = None):
        self.prompt = prompt
        self.place_holder = place_holder
        super().__init__(name, id, classes)
    def compose(self) -> ComposeResult:
        with Vertical(id="prompt-screen"):
            yield Label(self.prompt)
            yield Input(placeholder=self.place_holder)
            with Horizontal():
                yield Button("OK", id="ok", variant="primary", compact=True)
                yield Button("Cancel", id="cancel", variant="error", compact=True)

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "ok":
            value = self.query_one(Input).value
        else:
            value = None
        self.dismiss(value)
