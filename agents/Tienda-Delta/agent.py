import os #interactuar con el sistema operativo y variables .env
from pathlib  import Path #para manejar rutas de archivos y directorios
from dotenv import load_dotenv #para cargar variables de entorno desde un archivo .env
from google.adk.agent import Agent #para crear un agente de Google ADK
from google.adk.models.lite_llm import LiteLLM #para usar un modelo de lenguaje ligero fuera de gemini

env_path = Path(__file__).resolve().parent[2] /  ".env" #ruta al archivo .env y parent[2] para subir dos niveles en la jerarquía de directorios
load_dotenv(dotenv_path=env_path, override=True) #cargar variables de entorno desde el archivo y override=True para sobrescribir variables existentes

if not os.getenv("IA_API_KEY"): #si no se encuentra la variable de entorno GOOGLE_ADK_API_KEY
    raise RuntimeError("No se encontró la variable de entorno IA_API_KEY en la ruta {env_path}") #lanzar un error indicando que la variable no está definida

IA_MODEL_NAME = "groq/llama-3.3-70b-versatile"
Lenguaje = "Debes responder de manera clara y concisa, y siempre ofrecer opciones relevantes basadas en las preferencias del usuario.", #instrucciones para el agente

def build_IA_model() -> LiteLlm:#definir una función para construir el modelo de lenguaje ligero
    return LiteLlm(model=IA_MODEL_NAME) #retornar una instancia de LiteLlm con el modelo especificado


#Creacion del agente'
agente_Catalogo = Agent(
    name="Agente Catalogo", #nombre del agente   
    model = build_IA_model(), #modelo de lenguaje ligero construido
    Instructions="Eres un agente de catalogo de productos, tu tarea es ayudar a los usuarios a encontrar productos en la tienda y proporcionar información detallada sobre ellos. {lenguaje}", #instrucciones para el agente
)

agente_pedidos = Agent(
    name="Agente Pedidos", #nombre del agente
    model = build_IA_model(), #modelo de lenguaje ligero construido
    Instructions="Eres un agente de pedidos, tu tarea es ayudar a los usuarios a realizar pedidos de productos en la tienda y proporcionar información sobre el estado de los pedidos. {lenguaje}", #
)

agente_soporte = Agent(
    name="Agente Soporte", #nombre del agente
    model = build_IA_model(), #modelo de lenguaje ligero construido
    Instructions="Eres un agente de soporte, tu tarea es ayudar a los usuarios a resolver problemas relacionados con los productos y servicios de la tienda. {lenguaje}", #instrucciones para el agente
)
root_agent = Agent(
    name="Agente Principal", #nombre del agente
    model = build_IA_model(), #modelo de lenguaje ligero construido
    Instructions="Eres un agente principal, tu tarea es coordinar las interacciones entre los diferentes agentes de la tienda y proporcionar una experiencia de usuario fluida. {lenguaje}", #instrucciones para el agente
)

root_agent = Agent(
    name="Agente Principal", #nombre del agente
    model = build_IA_model(), #modelo de lenguaje ligero construido
    Instructions="Eres un agente principal, tu tarea es coordinar las interacciones entre los diferentes agentes de la tienda y proporcionar una experiencia de usuario fluida. {lenguaje}", #instrucciones para el agente
)
