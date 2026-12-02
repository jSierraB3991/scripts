from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import Header, Footer, Static, Input, RichLog
from textual.binding import Binding
from textual import work
import libs

from agent import Agent
from tui.ui_adapter import TextualUI


class TuiApp(App):
    CSS = """
    #chat { height: 1fr; border: solid $primary; }
    #status { height: 1; }
    #input { dock: bottom; }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "Salir"),
        Binding("ctrl+l", "clear", "Limpiar"),
    ]

    def __init__(self, name_user: str):
        super().__init__()
        self.title = f"Code Agent - {libs.MODEL}"
        self.name_user = name_user
        self.agent = None
        self.ui = None
        self._history = []
        self._hist_idx = 0

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield RichLog(id="chat", markup=True, wrap=True)
        yield Static("Listo", id="status")
        yield Input(placeholder="Escribe un mensaje... (exit/quit/clear/refresh)", id="input")

    def on_mount(self):
        self.ui = TextualUI(self)
        self.agent = Agent(ui=self.ui)
        self.query_one("#input", Input).focus()
        self.run_worker(self._bootstrap, thread=True)

    @work(thread=True)
    def _bootstrap(self):
        self.agent.get_data_proyect(savePRoyectStructure=False)

    def append_message(self, text: str):
        self.query_one("#chat", RichLog).write(text)

    def set_status(self, text: str):
        self.query_one("#status", Static).update(text)

    def focus_input(self):
        self.query_one("#input", Input).focus()

    def on_input_submitted(self, event: Input.Submitted):
        text = event.value.strip()
        event.input.value = ""
        if not text:
            return
        self._history.append(text)
        self._hist_idx = len(self._history)
        if text.lower() in ("exit", "quit"):
            self.exit()
            return
        if text.lower() in ("clear", "cls"):
            self.query_one("#chat", RichLog).clear()
            return
        if text.lower() == "refresh":
            self.agent.restart_memory()
            self.append_message("Memoria reiniciada.")
            return
        self.append_message(f"[bold]{self.name_user}[/bold] > {text}")
        self.run_worker(lambda: self.agent.run_agent(text), thread=True)

    def action_clear(self):
        self.query_one("#chat", RichLog).clear()

    def on_key(self, event):
        inp = self.query_one("#input", Input)
        if not inp.has_focus:
            return
        if event.key == "up" and self._history:
            self._hist_idx = max(0, self._hist_idx - 1)
            inp.value = self._history[self._hist_idx]
            event.stop()
        elif event.key == "down" and self._history:
            self._hist_idx = min(len(self._history), self._hist_idx + 1)
            inp.value = self._history[self._hist_idx] if self._hist_idx < len(self._history) else ""
            event.stop()
