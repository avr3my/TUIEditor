from pathlib import Path

from textual import on
from textual.app import ComposeResult
from textual.containers import Container, Vertical
from textual.widget import Widget
from textual.widgets import DirectoryTree, Button, Tree
from textual.widgets._tree import TreeNode

from src.lib.utils import general
from src.lib.utils.editor_type import EditorType
from src.objects.constants import Icons
from src.objects.git_objects import GitFileChange, GitFileStatus


class Sidebar(Widget):
    def __init__(self, editor: EditorType):
        super().__init__()

        self.editor = editor
        self._active_sidebar = "dir"

    def compose(self) -> ComposeResult:
        with Vertical():
            yield Button(label=Icons.DOCUMENT_EMPTY, id="btn-dir")
            yield Button(label=Icons.MAGNIFYING_GLASS, id="btn-search")
            yield Button(label=Icons.SOURCE_CONTROL, id="btn-git")

        with Container(id="content"):
            yield Button(label=Icons.DOCUMENT_EMPTY, id="btn-add-file", compact=True)
            yield DirectoryTree(self.editor.directory)

    def on_directory_tree_file_selected(self, event) -> None:
        try:
            path = getattr(event, "path", None)

            if path is None:
                node = getattr(event, "node", None)
                path = getattr(node, "data", None)
            if isinstance(path, Path):
                self.editor.file_manager.load_file(path)

        except Exception:
            self.notify("Failed to load file", severity="error")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        if button_id is None or not button_id.startswith("btn-"):
            return
        button_id = button_id[len("btn-") :]

        if button_id in ["dir", "search", "git"]:
            if self._active_sidebar == button_id:
                self.toggle_expanded()
                return

            self.expand()
            self._active_sidebar = button_id
            await self._refresh_sidebar()
            return

        if button_id == "add-file":
            self.editor.run_worker(self.create_new_file())

    async def _refresh_sidebar(self):
        content = self.query_one("#content", Container)
        await content.remove_children()

        if self._active_sidebar == "dir":
            button = Button(label=Icons.DOCUMENT_EMPTY, id="btn-add-file", compact=True)
            directory_tree = DirectoryTree(self.editor.directory)
            content.mount(button, directory_tree)
        elif self._active_sidebar == "search":
            pass
        elif self._active_sidebar == "git":
            git_tree = self.get_git_trees()
            content.mount(git_tree)

    async def create_new_file(self):
        res = await self.editor.popup("Enter file path", "/path/to/file")
        if res is None:
            return
        try:
            path = Path(res)
            if general.is_outside_project_dir(self.editor.directory, path):
                raise IOError("Cannot create files outside project route")
            if path.exists():
                raise IOError(f"{path} already exist")

            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch(exist_ok=False)

            self.notify(f"Created {path}", severity="information")
            self.editor.file_manager.load_file(path)

        except Exception as e:
            self.notify(f"{e}", severity="error")

    def get_directory_tree(self):
        tree = Tree[Path](self.editor.directory.name, self.editor.directory)
        Sidebar.get_sub_directory_tree(tree.root, self.editor.directory)
        return tree

    @staticmethod
    def get_sub_directory_tree(root: TreeNode[Path], path: Path):
        children = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        for dir in children:
            if dir.is_dir():
                subtree = root.add(label=dir.name, data=dir)
                Sidebar.get_sub_directory_tree(subtree, dir)
            else:
                root.add_leaf(label=f"{Icons.DOCUMENT} {dir.name}", data=dir)

    def get_git_trees(self):
        git_manager = self.editor.git_manager

        status = git_manager.status()

        git_tree = Tree[GitFileChange]("Git Changes")

        staged_tree = git_tree.root.add("Staged")
        unstaged_tree = git_tree.root.add("Unstaged")
        untracked_tree = git_tree.root.add("Untracked")

        git_tree.root.expand_all()

        for staged_file in status.staged:
            staged_tree.add_leaf(staged_file.path, staged_file)

        for unstaged_file in status.unstaged:
            unstaged_tree.add_leaf(unstaged_file.path, unstaged_file)

        for untracked_file in status.untracked:
            untracked_tree.add_leaf(untracked_file.path, untracked_file)

        return git_tree

    @on(Tree.NodeSelected)
    def on_tree_node_selected(self, event: Tree.NodeSelected[GitFileChange]):
        data = event.node.data
        if data is None or not isinstance(data, GitFileChange):
            return

        if data.status == GitFileStatus.MODIFIED:
            self.editor.editor_window.display = False
            self.editor.diff_window.load_change(data)
            self.editor.diff_window.display = True
        else:
            self.notify(
                f"Git change of type {data.status.name} is not yet supported",
                severity="information",
            )

    def expand(self):
        container = self.query_one("#content", Container)
        container.display = True

    def toggle_expanded(self):
        container = self.query_one("#content", Container)
        container.display = not container.display
