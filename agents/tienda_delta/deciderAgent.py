import re
from typing import AsyncGenerator
from typing_extensions import override
from pydantic import ConfigDict
from google.adk.agents import Agent, BaseAgent, InvocationContext
from google.adk.events import Event
from google.genai import types
from .tools import consultar_pedido, listar_todo_el_catalogo


def _evento_texto(autor: str, texto: str) -> Event:
    return Event(
        author=autor,
        content=types.Content(
            role="model",
            parts=[types.Part.from_text(text=texto)],
        ),
    )


class DeciderAgent(BaseAgent):
    """Enruta sin gastar tokens del LLM cuando el patrón es directo; si no, delega."""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    agente_catalogo: Agent
    agente_pedidos: Agent
    agente_soporte: Agent

    @override
    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        texto = ""
        if ctx.user_content and ctx.user_content.parts:
            texto = " ".join(
                p.text.strip() for p in ctx.user_content.parts if getattr(p, "text", None)
            ).strip()

        bajo = texto.lower()

        # Saludos simples -> 0 tokens
        if bajo in {"hola", "buenas", "buenos dias", "buenos días", "buenas tardes", "buenas noches", "hey"}:
            yield _evento_texto(
                self.name,
                "¡Hola! Soy el asistente de Tienda Delta. ¿Buscas un producto, un pedido o soporte?",
            )
            return

        #  Pregunta general sin especificar -> pregunta categoría/tipo (0 tokens)
        if bajo in {"que cosas tienes", "qué cosas tienes", "que tienes", "qué tienes", "que venden", "qué venden"}:
            yield _evento_texto(
                self.name,
                "¿Qué categoría o tipo de producto buscas (periféricos, monitores, accesorios o seguridad), o quieres ver todo el inventario?",
            )
            return

        #  Consulta directa por código de pedido ORD-XXXXXX -> SQLite directo (0 tokens)
        match_ord = re.search(r"\b(ord-[a-z0-9]{4,10})\b", bajo, re.IGNORECASE)
        if match_ord and any(k in bajo for k in ("pedido", "orden", "consulta", "estado", "ver", "buscar")):
            data = consultar_pedido(match_ord.group(1).upper())
            if "error" in data:
                yield _evento_texto(self.name, data["error"])
            else:
                items_txt = ", ".join(
                    f"{i['nombre']} ({i['sku']}) x{i['cantidad']}" for i in data["items"]
                )
                yield _evento_texto(
                    self.name,
                    f"Pedido **{data['codigo']}** | Cliente: {data['cliente']} | "
                    f"Estado: {data['estado']} | Total: **${float(data['total']):.2f}** | Items: {items_txt}",
                )
            return

        # Todo el inventario / catálogo -> SQLite directo (0 tokens)
        frases_inventario = (
            "todo el inventario",
            "productos disponibles",
            "ver productos",
            "listar productos",
            "que producto hay",
            "qué producto hay",
            "productos",
            "el inventario",
            "ver inventario",
            "listar inventario",
            "todo el catalogo",
            "todo el catálogo",
            "ver catalogo",
            "ver catálogo",
            "ver todo",
        )
        if any(p in bajo for p in frases_inventario):
            data = listar_todo_el_catalogo()
            if "error" in data:
                yield _evento_texto(self.name, data["error"])
            elif not data.get("productos"):
                yield _evento_texto(self.name, "No hay productos registrados en el inventario.")
            else:
                lineas = [
                    f"- [{p['sku']}] {p['nombre']} ({p['categoria']}) - ${float(p['precio']):.2f} (Stock: {p['stock']})"
                    for p in data["productos"]
                ]
                yield _evento_texto(self.name, "Inventario disponible:\n" + "\n".join(lineas))
            return

        # 5. Delegación directa al subagente correspondiente
        if any(k in bajo for k in ("soporte", "garantia", "garantía", "falla", "problema", "devolucion", "devolución", "envio", "envío")):
            async for event in self.agente_soporte.run_async(ctx):
                yield event
        elif any(k in bajo for k in ("pedido", "orden", "comprar", "compra", "carrito", "ord-", "llevar", "pedir")):
            async for event in self.agente_pedidos.run_async(ctx):
                yield event
        else:
            async for event in self.agente_catalogo.run_async(ctx):
                yield event