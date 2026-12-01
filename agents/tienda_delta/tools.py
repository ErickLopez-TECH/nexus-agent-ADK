import uuid
import sqlite3
from .database import get_db_connection, initialize_database

#ejecutamos la creacion de la base de datos 
initialize_database()  # Esto asegura que la base de datos y las tablas estén creadas antes de cualquier operación.

def listar_todo_el_catalogo() -> dict:
    """Lista todos los productos de la base de datos SQLite."""
    try:
        with get_db_connection() as conn:
            filas = conn.execute(
                """
                SELECT id, sku, nombre, categoria, precio, stock
                FROM productos
                ORDER BY categoria ASC, nombre ASC
                """
            ).fetchall()

        productos = [dict(fila) for fila in filas]
        return {"total": len(productos), "productos": productos}
    except sqlite3.Error as exc:
        return {"error": f"Error al listar el catálogo: {exc}"}

    
def buscar_productos(consulta: str) -> dict:
    """Busca productos en SQL por nombre, categoria o sku"""
    termino = f"%{consulta.strip()}%" # esto hace que la consulta sea más flexible, permitiendo encontrar coincidencias parciales en los nombres o categorías de los productos.
    
    try:
        with get_db_connection() as conn:
            filas = conn.execute(
                """
                SELECT id, sku, nombre, categoria, precio, stock
                FROM productos
                WHERE nombre LIKE ? OR categoria LIKE ? OR sku LIKE ? 
                order by nombre ASC
                Limit 10
                """,
                (termino, termino, termino) #esto hace que la consulta busque coincidencias en el nombre, categoría o SKU del producto, utilizando el término de búsqueda proporcionado por el usuario.
            ).fetchall() #esto es una lista de filas que coinciden con la consulta, cada fila representa un producto que cumple con los criterios de búsqueda.

        productos = [dict(fila) for fila in filas]
        return {"consulta": consulta, "total": len(productos), "productos": productos}
    except sqlite3.Error as exc:
        return {"error": f"Error al consultar productos: {exc}"}


def crear_pedido(cliente: str, items: list[dict]) -> dict:
    """Crea un pedido con uno o varios productos.
    
    Args:
        cliente: Nombre completo del comprador.
        items: Lista de diccionarios con las claves 'sku' (str) y 'cantidad' (int).
               Ejemplo: [{"sku": "TD-001", "cantidad": 1}, {"sku": "TD-002", "cantidad": 2}]
    """
    if not items:
        return {"error": "Debes incluir al menos un producto en el pedido."}

    try:
        with get_db_connection() as conn:
            total_general = 0.0
            detalles_preparados = []

            # 1. Validar stock y calcular subtotales antes de modificar nada
            for item in items:
                sku = str(item.get("sku", "")).strip().upper()
                cantidad = int(item.get("cantidad", 0))

                if cantidad <= 0:
                    return {"error": f"La cantidad para el SKU '{sku}' debe ser mayor a 0."}

                prod = conn.execute(
                    "SELECT id, nombre, precio, stock FROM productos WHERE sku = ?",
                    (sku,),
                ).fetchone()

                if not prod:
                    return {"error": f"No existe ningún producto con SKU '{sku}'."}

                if prod["stock"] < cantidad:
                    return {
                        "error": f"Stock insuficiente para {prod['nombre']} ({sku}). Disponible: {prod['stock']}."
                    }

                subtotal = round(prod["precio"] * cantidad, 2)
                total_general = round(total_general + subtotal, 2)
                detalles_preparados.append(
                    {
                        "producto_id": prod["id"],
                        "sku": sku,
                        "nombre": prod["nombre"],
                        "cantidad": cantidad,
                        "precio_unitario": prod["precio"],
                        "subtotal": subtotal,
                    }
                )

            # 2. Insertar cabecera del pedido
            codigo = f"ORD-{uuid.uuid4().hex[:6].upper()}"
            cursor = conn.execute(
                """
                INSERT INTO pedidos (codigo, cliente, total, estado)
                VALUES (?, ?, ?, 'confirmado')
                """,
                (codigo, cliente.strip(), total_general),
            )
            pedido_id = cursor.lastrowid

            # 3. Insertar detalles y descontar inventario
            for det in detalles_preparados:
                conn.execute(
                    """
                    INSERT INTO detalle_pedidos (pedido_id, producto_id, cantidad, precio_unitario, subtotal)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        pedido_id,
                        det["producto_id"],
                        det["cantidad"],
                        det["precio_unitario"],
                        det["subtotal"],
                    ),
                )
                conn.execute(
                    "UPDATE productos SET stock = stock - ? WHERE id = ?",
                    (det["cantidad"], det["producto_id"]),
                )

            conn.commit()

        return {
            "mensaje": "Pedido multi-producto creado correctamente",
            "codigo_pedido": codigo,
            "cliente": cliente.strip(),
            "items": detalles_preparados,
            "total": total_general,
            "estado": "confirmado",
        }
    except sqlite3.Error as exc:
        return {"error": f"Error al procesar el pedido: {exc}"}  


def consultar_pedido(codigo_pedido: str) -> dict:
    """Consulta un pedido y sus productos por código (ej. ORD-1A2B3C)."""
    codigo = codigo_pedido.strip().upper()
    try:
        with get_db_connection() as conn:
            pedido = conn.execute(
                """
                SELECT id, codigo, cliente, total, estado, creado_en
                FROM pedidos
                WHERE codigo = ?
                """,
                (codigo,),
            ).fetchone()

            if not pedido:
                return {"error": f"No existe ningún pedido con código '{codigo}'."}

            detalles = conn.execute(
                """
                SELECT p.sku, p.nombre, d.cantidad, d.precio_unitario, d.subtotal
                FROM detalle_pedidos d
                JOIN productos p ON p.id = d.producto_id
                WHERE d.pedido_id = ?
                """,
                (pedido["id"],),
            ).fetchall()

        return {
            "codigo": pedido["codigo"],
            "cliente": pedido["cliente"],
            "estado": pedido["estado"],
            "creado_en": pedido["creado_en"],
            "total": pedido["total"],
            "items": [dict(fila) for fila in detalles],
        }
    except sqlite3.Error as exc:
        return {"error": f"Error al consultar el pedido: {exc}"}