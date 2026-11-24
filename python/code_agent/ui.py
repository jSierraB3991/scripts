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

    def confirm_tool(self, function_name, arguments):
        """Devuelve (allowed, reason)."""
        raise NotImplementedError


class ConsoleUI(UIAdapter):
    def print(self, message="", end="\n", flush=False):
        print(message, end=end, flush=flush)

    def input(self, prompt=""):
        return input(prompt)

    def spinner_start(self):
        print("\033[91mCargando\033[0m", flush=True)

    def spinner_stop(self):
        print("\033[92mListo\033[0m", flush=True)

    def confirm_tool(self, function_name, arguments):
        import json
        while True:
            verification_tool = f"voy a usar la herramienta: {function_name} con los argumentos: {arguments}  \n está de acuerdo? Y/n: "
            response_user = input(verification_tool)
            if response_user.lower() == "y":
                return (True, "")
            else:
                while True:
                    why_user = input("Porque no lo ha verificado?: ")
                    if why_user.strip() != "":
                        return (False, why_user.strip())
