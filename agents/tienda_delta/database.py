from pathlib import Path
import sqlite3

## Configuración de la base de datos SQLite
DB_PATH = Path(__file__).resolve().parents[2] / "tienda_delta"

def get_db_connection()-> sqlite3.Connection:
    """Establece y devuelve una conexión a la base de datos SQLite."""
    conn = sqlite3.connect(DB_PATH, timeout=5.0) #esta linea establece la conexión a la base de datos SQLite ubicada en DB_PATH, con un tiempo de espera de 5 segundos.
    conn.row_factory = sqlite3.Row  # Permite acceder a las filas como diccionarios, lo que facilita la manipulación de los datos.
    conn.execute("PRAGMA journal_mode=WAL;")  # Configura el modo de diario de la base de datos a WAL (Write-Ahead Logging) para mejorar el rendimiento y la concurrencia.
    conn.execute("PRAGMA synchronous=NORMAL;")  # Configura el modo de sincronización a NORMAL, lo que puede mejorar el rendimiento en ciertas situaciones.
    conn.execute("PRAGMA busy_timeout=5000;")  # Establece un tiempo de espera de 5000 milisegundos para las operaciones de la base de datos, lo que ayuda a manejar bloqueos y conflictos de acceso.
    conn.execute("PRAGMA foreign_keys=ON;")  # Habilita el soporte para claves foráneas, lo que permite mantener la integridad referencial entre tablas relacionadas.
    return conn  # Devuelve la conexión a la base de datos para su uso en otras partes del código.

def initialize_database() -> None:
    """Inicializa la base de datos si no existe."""
    with get_db_connection() as conn:
        conn.executescript( 
            """
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                categoria TEXT NOT NULL,
                precio REAL NOT NULL,
                stock INTEGER NOT NULL DEFAULT 0
            );

             CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                cliente TEXT NOT NULL,
                total REAL NOT NULL,
                estado TEXT NOT NULL DEFAULT 'confirmado',
                creado_en TEXT DEFAULT (datetime('now', 'localtime'))
            );

            CREATE TABLE IF NOT EXISTS detalle_pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pedido_id INTEGER NOT NULL,
                producto_id INTEGER NOT NULL,
                cantidad INTEGER NOT NULL,
                precio_unitario REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE,
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            );
            """
        )

        total = conn.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
        if total == 0:
            conn.executemany(
                """
                INSERT INTO productos (sku, nombre, categoria, precio, stock)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    ("TD-001", "Teclado Mecánico RGB", "Periféricos", 45.00, 12),
                    ("TD-002", "Mouse Inalámbrico Pro", "Periféricos", 24.50, 20),
                    ("TD-003", "Monitor 24 pulgadas IPS", "Monitores", 165.00, 6),
                    ("TD-004", "Hub USB-C 7 en 1", "Accesorios", 32.00, 15),
                    ("TD-005", "Cámara Solar 4G Exterior", "Seguridad", 115.00, 5),
                ],
            )
        conn.commit()