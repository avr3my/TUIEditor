from contextlib import contextmanager
from pathlib import Path
from typing import cast

from textual.widgets import Tabs

from src.custom_widgets.tab import Tab
from src.objects.git_objects import GitFileChange
from src.objects.general import OpenFile
from src.lib.logger import Logger
from src.lib.utils.editor_type import EditorType


class FileManager:
    def __init__(self, editor: EditorType):
        self.editor = editor

        self.logger = Logger()

        self.open_files: dict[Path, OpenFile] = {}

    def load_file(self, path: Path) -> None:
        try:
            tabs = self.editor.query_one(Tabs)
            path = path.resolve()
            if path in self.open_files:
                tab_id = self.open_files[path].tab_id
            else:
                tab = Tab(path, label=path.name)
                tabs.add_tab(tab)
                tab_id = cast(str, tab.id)

                file_content = path.read_text(encoding="utf-8")
                self.open_files[path] = OpenFile(
                    path=path, tab_id=tab_id, file_content=file_content
                )

            tabs.active = tab_id

        except Exception as e:
            text = f"Error reading file: {e}"
            tabs.remove_tab(tab)
            self.editor.notify(text, severity="error")

    def save_file(self) -> None:
        with self.active_tab_content() as file_data:
            if file_data is None:
                return
            file_data.file_content = self.editor.editor_window.text
            file_data.path.write_text(file_data.file_content)
            self.editor.notify("File saved.", severity="information")

    def save_file_content_locally(self):
        with self.active_tab_content() as file_data:
            if file_data is None:
                return
            file_data.file_content = self.editor.editor_window.text

    @contextmanager
    def active_tab_content(self):
        try:
            tab = cast(
                Tab[Path | GitFileChange], self.editor.query_one(Tabs).active_tab
            )
            file_data: OpenFile | None = None
            if tab is not None and isinstance(tab.data, Path):
                path = tab.data
                file_data = self.open_files[path]
            yield file_data
        except Exception as e:
            self.logger.error(f"Error retrieving or handling tab content", e)
            self.editor.notify(f"Error: {e}", severity="error")

    async def close_file(self):
        tabs = self.editor.query_one(Tabs)
        active_tab = cast(Tab[Path | GitFileChange], tabs.active_tab)
        if active_tab is not None and isinstance(active_tab.data, Path):
            await tabs.remove_tab(active_tab.id)
            del self.open_files[active_tab.data]
            self.editor.editor_window.display = False

        if tabs.tab_count == 0:
            self.editor.disable_binding("ctrl+s")
            self.editor.disable_binding("ctrl+t")
