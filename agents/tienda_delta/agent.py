import os
from pathlib import Path
from dotenv import load_dotenv
import litellm
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from .deciderAgent import DeciderAgent
from .tools import buscar_productos, crear_pedido, consultar_pedido

# Cargar variables desde ~/GOOGLE-ADK-AGENT/.env
env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=env_path, override=True)

# Obtener y exponer la API key de Groq
api_key = os.getenv("IA_API_KEY") or os.getenv("GROQ_API_KEY")
if not api_key:
    raise RuntimeError(f"No se encontró IA_API_KEY ni GROQ_API_KEY en {env_path}")
os.environ["GROQ_API_KEY"] = api_key


def _limpiar_mensajes_groq(kwargs: dict) -> None:
    """Quita reasoning_content de los mensajes porque Groq lo rechaza."""
    mensajes = kwargs.get("messages")
    if not isinstance(mensajes, list):
        return
    for msg in mensajes:
        if isinstance(msg, dict):
            msg.pop("reasoning_content", None)
            campos_extra = msg.get("provider_specific_fields")
            if isinstance(campos_extra, dict):
                campos_extra.pop("reasoning_content", None)


# Parchear llamadas síncronas y asíncronas de LiteLLM para limpiar el historial
_acompletion_original = litellm.acompletion
_completion_original = litellm.completion


async def _acompletion_limpio(*args, **kwargs):
    _limpiar_mensajes_groq(kwargs)
    return await _acompletion_original(*args, **kwargs)


def _completion_limpio(*args, **kwargs):
    _limpiar_mensajes_groq(kwargs)
    return _completion_original(*args, **kwargs)


litellm.acompletion = _acompletion_limpio
litellm.completion = _completion_limpio

# Modelo y estilo de respuesta para los agentes
IA_MODEL_NAME = "groq/openai/gpt-oss-20b"
LENGUAJE = (
    "Responde de manera clara y concisa, y ofrece opciones relevantes "
    "Consulta la base de datos para brindar datos reales "
    "según las preferencias del usuario."
    "Eres un asistente experto en la tienda Delta, especializado en productos tecnológicos y electrónicos."
)


def build_ia_model() -> LiteLlm:
    """Crea una instancia del modelo usando LiteLLM y Groq."""
    return LiteLlm(model=IA_MODEL_NAME, api_key=api_key, drop_params=True)




# Agente especialista en catálogo y búsqueda de productos
agente_catalogo = Agent(
    name="agente_catalogo",
    model=build_ia_model(),
    description="Consulta productos, precios, características y disponibilidad.",
    instruction=(
    "Eres el catálogo de Tienda Delta. Si piden algo general sin especificar, pregunta qué "
    "categoría o tipo buscan (o si quieren ver todo). Usa buscar_productos o "
    "listar_todo_el_catalogo y responde SOLO con los datos devueltos (SKU, nombre, precio, "
    f"stock). Nunca inventes productos. {LENGUAJE}"
    ),
    tools=[buscar_productos],
)

# Agente especialista en compras y estado de pedidos
agente_pedidos = Agent(
    name="agente_pedidos",
    model=build_ia_model(),
    description="Gestiona pedidos, compras y consulta el estado de órdenes.",
    instruction=(
        "Eres un agente de pedidos. Ayuda a realizar pedidos y consultar su estado. "
        f"{LENGUAJE}"
    ),
    tools=[crear_pedido, consultar_pedido],
)

# Agente especialista en soporte técnico y garantías
agente_soporte = Agent(
    name="agente_soporte",
    model=build_ia_model(),
    description="Resuelve dudas, fallos, garantías y soporte de la tienda.",
    instruction=(
        "Eres un agente de soporte. Resuelve problemas de productos o servicios. "
        f"{LENGUAJE}"
    ),
)



# Agente principal que coordina y delega a los subagentes
root_agent = DeciderAgent(
    name="agente_principal",
    description="Decide sin LLM en casos directos y delega al subagente correcto.",
    agente_catalogo=agente_catalogo,
    agente_pedidos=agente_pedidos,
    agente_soporte=agente_soporte,
    sub_agents=[agente_catalogo, agente_pedidos, agente_soporte],
)