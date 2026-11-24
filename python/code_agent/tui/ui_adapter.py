import threading


class TextualUI:
    """Adapter UIAdapter para la TUI de Textual."""

    def __init__(self, app):
        self.app = app
        self._input_event = threading.Event()
        self._input_result = ""

    def print(self, message="", end="\n", flush=False):
        self.app.call_from_thread(self.app.append_message, str(message))

    def input(self, prompt=""):
        if prompt:
            self.app.call_from_thread(self.app.append_message, prompt)
        self._input_event.clear()
        self._input_result = ""
        self.app.call_from_thread(self.app.focus_input)
        self._input_event.wait()
        return self._input_result

    def spinner_start(self):
        self.app.call_from_thread(self.app.set_status, "Cargando...")

    def spinner_stop(self):
        self.app.call_from_thread(self.app.set_status, "Listo")

    def submit_input(self, text):
        self._input_result = text
        self._input_event.set()
