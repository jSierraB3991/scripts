"""Capa de I/O desacoplada del agente."""


class UIAdapter:
    def print(self, message="", end="\n", flush=False):
        raise NotImplementedError

    def input(self, prompt=""):
        raise NotImplementedError

    def spinner_start(self):
        pass

    def spinner_stop(self):
        pass


class ConsoleUI(UIAdapter):
    def print(self, message="", end="\n", flush=False):
        print(message, end=end, flush=flush)

    def input(self, prompt=""):
        return input(prompt)

    def spinner_start(self):
        print("\033[91mCargando\033[0m", flush=True)

    def spinner_stop(self):
        print("\033[92mListo\033[0m", flush=True)
