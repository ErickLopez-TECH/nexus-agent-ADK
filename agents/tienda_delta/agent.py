import os
from pathlib import Path
from dotenv import load_dotenv
import litellm
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from .tools import buscar_productos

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
    "según las preferencias del usuario."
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
        "Eres un agente de catálogo de productos. Ayuda a encontrar productos "
        f"y da información detallada. {LENGUAJE}"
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
root_agent = Agent(
    name="agente_principal",
    model=build_ia_model(),
    description="Coordina la tienda y delega al subagente correspondiente.",
    instruction=(
        "Eres el agente principal de la tienda. Delega a agente_catalogo, "
        f"agente_pedidos o agente_soporte según lo que pida el usuario. {LENGUAJE}"
    ),
    sub_agents=[agente_catalogo, agente_pedidos, agente_soporte],
)