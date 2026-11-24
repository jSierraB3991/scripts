from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.containers import Vertical, Horizontal
from textual.widgets import Label, Button, Input
from textual.binding import Binding


class ConfirmToolModal(ModalScreen):
    """Modal de confirmacion para tools sensibles."""

    BINDINGS = [Binding("escape", "cancel", "Cancelar")]

    def __init__(self, function_name: str, arguments):
        super().__init__()
        self.function_name = function_name
        self.arguments = arguments
        self.result = (False, "")

    CSS = """
    #dialog { width: 60; height: auto; border: thick $primary; padding: 1; align: center middle; }
    """

    def compose(self) -> ComposeResult:
        with Vertical(id="dialog"):
            yield Label(f"Confirmar: {self.function_name}", id="title")
            yield Label(str(self.arguments)[:200], id="args")
            yield Input(placeholder="Motivo si rechaza...", id="reason")
            with Horizontal():
                yield Button("Confirmar", id="yes", variant="success")
                yield Button("Cancelar", id="no", variant="error")

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "yes":
            self.result = (True, "")
            self.dismiss(self.result)
        else:
            reason = self.query_one("#reason", Input).value.strip()
            self.result = (False, reason)
            self.dismiss(self.result)

    def action_cancel(self):
        self.result = (False, "cancelado")
        self.dismiss(self.result)
