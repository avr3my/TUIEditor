from textual.widgets import Tab as _Tab
from textual.content import ContentText


class Tab[T](_Tab):
    def __init__(
        self,
        data: T,
        label: ContentText,
        *,
        id: str | None = None,
        classes: str | None = None,
        disabled=False,
    ):
        super().__init__(label, id=id, classes=classes, disabled=disabled)
        self.data = data
