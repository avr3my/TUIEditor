import asyncio
from textual.widget import Widget
from textual.widgets import Input, Log
from textual.containers import Vertical
from textual.app import ComposeResult

class Terminal(Widget):
    def compose(self) -> ComposeResult:
        yield Vertical(
            Log(id="output", highlight=True),
            Input(placeholder="Type a command and press Enter...", id="input"),
        )

    async def on_mount(self) -> None:
        self.output = self.query_one("#output", Log)
        self.input = self.query_one("#input", Input)
        self.process = None

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        command = event.value.strip()
        self.input.value = ""
        if not command:
            return

        self.output.write(f"$ {command}\n")

        # Run command asynchronously and stream output
        process = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

        async def stream(reader: asyncio.StreamReader, prefix=""):
            while True:
                line = await reader.readline()
                if not line:
                    break
                self.output.write(prefix + line.decode(errors="ignore").rstrip() + "\n")

        await asyncio.gather(
            stream(process.stdout),
            stream(process.stderr, prefix="[err] "),
        )

        await process.wait()
        self.output.write(f"[green]Process exited with code {process.returncode}[/]\n")

