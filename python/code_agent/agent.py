import ollama
import json
import libs
from tools.tools_descript import my_tools, available_tools,tools_with_question
from tools.database.get_all_memories import get_all_memories
from tools.database.get_memory_by_key_tool import get_memory_by_key
from ui import ConsoleUI

class Agent:
    def __init__(self, ui=None):
        self.ui = ui if ui is not None else ConsoleUI()
        self.loop = 0
        self.init_memory()
        
    def get_data_proyect(self, savePRoyectStructure = True):
        if savePRoyectStructure:
            memory = get_memory_by_key(libs.KEY_STRUCTURE_PROJECT)
            if not memory:
                self.run_agent(user_input=f"Quiero que sepas la estructura del proyecto que vamos a contruir (No te salgas de este), puedes listar todos las carpetas con sub carpetas (del proyecto) (si se to olvida, las subcarpetas se liesta con la/s carpta/s padres ej:tools/database). Despúes de esto guardala la estructura en la base de datos de forma que puedas saber donde está cada archivo, y si cabias está estructura puedes modificarla con la key {libs.KEY_STRUCTURE_PROJECT}", show_message_final=False)

        memories = get_all_memories()
        self.run_agent(user_input=f"Hola, soy un desarollador. Estos datos debes tenerlos en memoria, pero no es necesario guardalos, ya están guardados: {'\n'.join(mem.to_model() for mem in memories)} \n, después presentate saludandome (dando mi nombre) y presentate (con tu nobre también), en está ocasión no llames ninguna tool, ya que llenas la memoria innecesariamente",show_message_final=True)
        self.backup = self.messages.copy()

    def init_memory(self):
        self.messages = [{
                "role": "system",
                "content": """
                    Eres un agente de código.
                    Tu trabajo es ayudar al usuario a modificar y crear proyectos.

                    Tu tienes acceso a herramientas para:
                    - listar directorios
                    - leer archivos
                    - escribir archivos

                    Antes de modificar un archivo, léelo primero cuando sea necesario para comprender su contenido.
                    No inventes  el contenido de archivos que no hayas leído.
                    Trabaja únicamente con las herramientas disponibles.
                    A menos que te diga lo contrario, solo búsca archivos dentro de la carpeta raíz del proyecto, nunca fuera.
                    No listes archivos porque sí, si ya lso tienes en memoria, están bien.
                    En python no crees archivo __init__.py, en ninguna parte del código.
                    Tú memoria se vacea varias veces, guarda lo que necesites y creas que puedes necesitar después.
                """
            }]
        self.get_data_proyect(savePRoyectStructure=False)

    def restart_memory(self):

        self.ui.print("\033[91mLimpiando la memoria\033[0m")
        self.loop = 0
        self.messages = self.backup

    def validate_tool(self, function_name: str, arguments: any) -> bool:
        if function_name not in tools_with_question:
            self.ui.print(
                f"\n[TOOL {function_name}]"
                f"{json.dumps(arguments, ensure_ascii=False)}"
            )   
            return True
        while True:
            verification_tool = f"voy a usar la herramienta: {function_name} con los argumentos: {arguments}  \n está de acuerdo? Y/n: "
            response_user = self.ui.input(verification_tool)
            if response_user.lower() == "y":
                return True
            else:
                while True:
                    why_user = self.ui.input("Porque no lo ha verificado?: ")
                    if why_user.strip() != "":
                        self.messages.append({
                            "role": "user",
                            "content": f"Error: El usuario no permitio la ejecución de la tool {function_name} por: '{why_user}'"
                        })
                        break
                break
        pass
        return False


    def run_tools(self, assistant_tools_calls):
        for tool_call in assistant_tools_calls:
            function_name = tool_call["function"]["name"]
            arguments = tool_call["function"]["arguments"]

            pass_user = self.validate_tool(function_name=function_name, arguments=arguments)
            if not pass_user:
                continue
                         
            function = available_tools.get(function_name)
            if function is None:
                result = f"Tool desconocida {function_name}"
            else:
                try:
                    result = function(**arguments)
                except Exception as e:
                    result = f"Error ejecutando tool {e}"
            self.messages.append({
                "role": libs.ROL_TOOL,
                "content": result
            })

    def run_agent(self, user_input:str, show_message_final = True):
        self.messages.append({
            "role": libs.ROL_USER,
            "content": user_input,
        })

        while True:
            if self.loop > libs.MAX_LOOP_AGENT:
                self.restart_memory()
                self.ui.print(f"Reiniciando consulta del usuario: '{user_input}'")
                self.messages.append({
                    "role": libs.ROL_USER,
                    "content": user_input,
                })
            self.ui.spinner_start()
            response = ollama.chat(model=libs.MODEL, messages=self.messages, tools=my_tools)
            self.ui.spinner_stop()
            asistant_messages = response.message
            
            if  asistant_messages.thinking and asistant_messages.thinking != "":
                self.ui.print({
                    "role": asistant_messages.role,
                    "content": asistant_messages.thinking
                })
            
            self.loop +=1
            if asistant_messages.get("tool_calls"):
                self.run_tools(asistant_messages.tool_calls)
                continue
            
            if not show_message_final:
                self.loop = 0
                break

            if asistant_messages.content != "":
                self.loop = 0
                self.ui.print("\nAgent:")
                self.ui.print(asistant_messages.content if asistant_messages != "" else asistant_messages)
                break

            if asistant_messages.thinking == None or asistant_messages.thinking == "":
                self.ui.print("\033[91mRegañando al asistente XD\033[0m")
                self.messages.append({
                    "role": libs.ROL_USER,
                    "content": "no hiciste ni una verga",
                })



    def print_bye(self, message="adiós", tipo_color=libs.RED):
        emoji = "👋"
        self.ui.print(f"{tipo_color}{libs.YELLOW} {emoji} {message} {libs.RESET}")
        pass

    def prepare(self, name_user: str):
        self.ui.print("Escribe 'exit' para salir.")
        while True:
            try:
                user_input = self.ui.input(f"{name_user} - {libs.MODEL} > ")
            except (KeyboardInterrupt, EOFError):
                self.print_bye("Saliendo por interrupción")
                break

            if user_input.lower() in ("exit", "quit"):
                self.print_bye(f"adiós {name_user}")
                break
            if user_input.lower() in ("clear", "cls"):
                libs.clear_screen()
                continue
            if user_input.lower() in ("refresh"):
                self.restart_memory()
                continue
            if not user_input.strip():
                continue
            try:
                self.run_agent(user_input.strip())
            except KeyboardInterrupt:
                self.print_bye("Saliendo por interrupción")
                continue
