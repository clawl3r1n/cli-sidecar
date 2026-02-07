from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Header, Footer, Static, Log, Input
from textual.worker import Worker
from textual import on
import subprocess
import asyncio
import os
import sys
import shlex
import time
from analyzer import analyze_chunk

class SidecarApp(App):
    CSS = """
    Screen {
        layout: horizontal;
    }

    #left-pane {
        width: 60%;
        height: 100%;
        border-right: solid green;
    }

    #right-pane {
        width: 40%;
        height: 100%;
        padding: 1;
    }

    Log {
        height: 100%;
        border: none;
    }

    .tip {
        margin-bottom: 1;
        padding: 1;
        background: $primary-background-darken-2;
        border-left: solid $accent;
    }
    """

    def __init__(self, command: str):
        super().__init__()
        self.command = command
        self.process = None
        self.output_buffer = ""

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        with Horizontal():
            with Vertical(id="left-pane"):
                yield Log(id="process-log", highlight=True, markup=True)
            with Vertical(id="right-pane"):
                yield Static("💡 [bold yellow]Learning Sidecar[/bold yellow]\nWaiting for interesting output...", id="tips-area")
        yield Footer()

    async def on_mount(self) -> None:
        """Start the subprocess when the app starts."""
        self.run_process()

    @on(Worker.StateChanged)
    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        if event.worker.name == "process_runner" and event.state == "finished":
            self.query_one("#process-log").write("[bold red]Process finished.[/bold red]")

    def run_process(self) -> None:
        """Run the command in a worker thread/async task."""
        self.run_worker(self._process_task(), name="process_runner", group="process")
        self.run_worker(self._analysis_task(), name="analyzer", group="analysis")

    async def _process_task(self) -> None:
        """Run the subprocess and stream output to the log."""
        log_widget = self.query_one("#process-log")
        
        # Using shell=True for simple command wrapping
        self.process = await asyncio.create_subprocess_shell(
            self.command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        async def read_stream(stream, callback):
            while True:
                line = await stream.readline()
                if not line:
                    break
                decoded_line = line.decode().strip()
                if decoded_line:
                    callback(decoded_line)
                    self.output_buffer += decoded_line + "\n"

        await asyncio.gather(
            read_stream(self.process.stdout, log_widget.write_line),
            read_stream(self.process.stderr, lambda x: log_widget.write_line(f"[red]{x}[/red]"))
        )
        
        await self.process.wait()

    async def _analysis_task(self) -> None:
        """Periodically analyze the output buffer."""
        tips_widget = self.query_one("#tips-area")
        last_analyzed_len = 0
        
        while True:
            await asyncio.sleep(5)  # Analyze every 5 seconds
            current_len = len(self.output_buffer)
            
            if current_len > last_analyzed_len:
                new_content = self.output_buffer[last_analyzed_len:]
                last_analyzed_len = current_len
                
                # Call the analyzer (mock or real)
                tip = await analyze_chunk(new_content)
                if tip:
                    # Append tip to the right pane
                    current_text = tips_widget.renderable
                    tips_widget.update(f"{current_text}\n\n[bold cyan]Insight:[/bold cyan]\n{tip}")
                    tips_widget.scroll_end()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <command>")
        sys.exit(1)
        
    cmd = " ".join(sys.argv[1:])
    app = SidecarApp(cmd)
    app.run()
