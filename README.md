<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=gradient&customColorList=12,20,24&height=150&section=header&text=Google%20ADK%20Agent&fontSize=44&fontColor=ffffff&fontAlignY=38&desc=Agente%20de%20IA%20modular%20con%20herramientas%20y%20arquitectura%20multiagente&descSize=16&descAlignY=60&animation=fadeIn" width="100%"/>

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Google%20ADK-Agent%20Development%20Kit-4285F4?style=for-the-badge&logo=google&logoColor=white" />
  <img src="https://img.shields.io/badge/Arquitectura-Multiagente-10B981?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Configuraci%C3%B3n-.env-000000?style=for-the-badge&logo=dotenv&logoColor=white" />
</p>

<p>
  <b>Agente de inteligencia artificial desarrollado con Google ADK Agent</b><br/>
  Roles claros, herramientas en Python y depuración visual con <code>adk web</code>
</p>

</div>

---

## Contenido

1. [Resumen ejecutivo](#resumen-ejecutivo)
2. [Vista previa](#vista-previa)
3. [Componentes del sistema](#componentes-del-sistema)
4. [Compatibilidad por sistema operativo](#compatibilidad-por-sistema-operativo)
5. [Modelo de dominio](#modelo-de-dominio)
6. [Flujo de ejecución de una consulta](#flujo-de-ejecución-de-una-consulta)
7. [Arquitectura por capas](#arquitectura-por-capas)
8. [Estructura del proyecto](#estructura-del-proyecto)
9. [Obtener el proyecto: clonar o hacer fork](#obtener-el-proyecto-clonar-o-hacer-fork)
10. [Configuración del entorno](#configuración-del-entorno)
11. [Requisitos y ejecución](#requisitos-y-ejecución)
12. [Solución de problemas](#solución-de-problemas)
13. [Roadmap de desarrollo](#roadmap-de-desarrollo)
14. [Cómo contribuir](#cómo-contribuir)
15. [Equipo de desarrollo](#equipo-de-desarrollo)

---

## Resumen ejecutivo

Este proyecto es un **agente de inteligencia artificial** construido en **Python** con **Google ADK (Agent Development Kit)**, un kit diseñado para crear, estructurar, probar y escalar agentes y sistemas multiagente de forma modular.

El sistema pasa de *prompts* sueltos a una **aplicación agéntica confiable, mantenible y observable**: un agente principal (`root_agent`) con instrucciones y rol definidos, capaz de invocar **herramientas** (funciones Python, APIs, consultas de datos) y de **delegar** en subagentes especializados cuando la tarea lo requiere.

**Objetivos**

- Separar responsabilidades: dividir tareas complejas en agentes especializados en lugar de un único *prompt* gigante.
- Combinar el razonamiento del LLM con código determinista cuando se requieren cálculos exactos, reglas estrictas o acceso a fuentes externas.
- Mantener una estructura de carpetas limpia y reutilizable que crezca con nuevas herramientas, modelos o contenedores.
- Validar rápidamente cómo responde, delega y usa herramientas el agente antes de integrarlo a un backend, API o despliegue en producción.

---

## Vista previa

<div align="center">
  <!-- Reemplaza las URL con tus capturas (arrastra las imágenes a un issue o al editor de GitHub para obtener el enlace) -->
  <img src="https://github.com/user-attachments/assets/REEMPLAZAR-CAPTURA-1" alt="Interfaz adk web" style="max-width: 100%; height: auto;" />
  <br /><br />
  <img src="https://github.com/user-attachments/assets/REEMPLAZAR-CAPTURA-2" alt="Trazas de herramientas y delegaciones" style="max-width: 829px; width: 100%; height: auto;" />
</div>

---

## Componentes del sistema

La interfaz web local permite inspeccionar mensajes, llamadas a herramientas y delegaciones entre agentes en tiempo real.

| Componente | Descripción funcional | Elementos principales |
| :-- | :-- | :-- |
| **Runtime y sesión** | Gestiona conversaciones, estado y trazabilidad durante la interacción con el usuario. | Historial, estado, eventos |
| **Root agent** | Agente coordinador que evalúa instrucciones y estado, y decide si responde, delega o usa una herramienta. | Nombre, modelo, instrucciones |
| **Subagentes** | Especialistas por dominio a los que el agente principal delega tareas específicas. | Rol, instrucciones, modelo |
| **Tools** | Funciones en Python que permiten consultar APIs, leer datos o realizar cálculos deterministas. | Funciones, parámetros, resultados |
| **Interfaz `adk web`** | Servidor y UI local para chatear con el agente y depurar su ejecución. | Selector de agente, chat, trazas |
| **Configuración** | Carga de claves de API y definición del modelo desde variables de entorno. | `.env`, modelo |

---

## Compatibilidad por sistema operativo

| Funcionalidad | Linux | Windows (PowerShell) | Windows (CMD) |
| :-- | :--: | :--: | :--: |
| Entorno virtual `.venv` | ✅ | ✅ | ✅ |
| Instalación de `google-adk` | ✅ | ✅ | ✅ |
| Interfaz `adk web` | ✅ | ✅ | ✅ |
| Extensiones opcionales | ✅ | ✅ | ✅ |

---

## Modelo de dominio

```mermaid
erDiagram
    USUARIO     ||--o{ SESION       : "inicia"
    SESION      ||--o{ EVENTO       : "registra"
    SESION      ||--||  ROOT_AGENT  : "es atendida por"
    ROOT_AGENT  ||--o{ SUBAGENTE    : "delega en"
    ROOT_AGENT  }o--o{ TOOL         : "invoca"
    SUBAGENTE   }o--o{ TOOL         : "invoca"

    SESION {
        string id
        string estado
        string historial
    }
    EVENTO {
        string tipo
        string contenido
    }
    ROOT_AGENT {
        string nombre
        string modelo
        string instrucciones
    }
    SUBAGENTE {
        string nombre
        string modelo
        string instrucciones
    }
    TOOL {
        string nombre
        string descripcion
        string funcion
    }
```

---

## Flujo de ejecución de una consulta

```mermaid
flowchart TD
    A[Usuario envía un mensaje] --> B[ADK Runtime carga sesión y contexto]
    B --> C[root_agent evalúa instrucciones y estado]
    C --> D{¿Requiere especialista o tool?}
    D -- Subagente --> E[Subagente procesa la tarea específica]
    D -- Tool --> F[Ejecuta función Python / consulta externa]
    D -- Respuesta directa --> G[Genera respuesta final]
    E --> G
    F --> C
    G --> H[Guarda evento en sesión y responde al usuario]
```

---

## Arquitectura por capas

El proyecto separa la interfaz, la orquestación y las herramientas para facilitar el mantenimiento y el trabajo colaborativo.

```text
┌───────────────────────────────────────────────────────────┐
│              USUARIO / CLIENTE  (adk web / CLI / App)     │  Mensajes y visualización
├───────────────────────────────────────────────────────────┤
│              RUNTIME Y SESIÓN  (Google ADK)               │  Historial, estado y eventos
├───────────────────────────────────────────────────────────┤
│              ROOT AGENT  (Coordinador)                    │  Instrucciones, modelo y enrutamiento
├─────────────────────────────┬─────────────────────────────┤
│         SUBAGENTES          │      TOOLS (Funciones)      │  Especialistas / APIs, DB, lógica Python
└─────────────────────────────┴─────────────────────────────┘
```

---

## Estructura del proyecto

```text
GOOGLE-ADK-AGENT/
├── agents/
│   └── tienda_delta/
│       ├── __init__.py     # Expone el agente al runtime de ADK
│       └── agent.py        # Definición del root_agent, instrucciones y tools
├── .venv/                  # Entorno virtual aislado
├── .env                    # Clave GROQ_API_KEY y configuración del modelo
├── .gitignore
├── requirements.txt        # Dependencias del proyecto
└── README.md
```

---

## Obtener el proyecto: clonar o hacer fork

Hay dos formas de trabajar con el repositorio. Elige según lo que necesites:

| Opción | Cuándo usarla |
| :-- | :-- |
| **Clonar** | Quieres ejecutar el proyecto o trabajar directamente en el repositorio original (si tienes permisos de escritura). |
| **Fork** | Quieres tu propia copia en tu cuenta de GitHub para experimentar o proponer cambios mediante *pull request*. |

### Opción 1: Clonar el repositorio

```bash
git clone https://github.com/<usuario>/GOOGLE-ADK-AGENT.git
cd GOOGLE-ADK-AGENT
```

### Opción 2: Hacer fork y clonar tu copia

1. Abre el repositorio en GitHub y presiona **Fork** (esquina superior derecha) para crear tu copia en tu cuenta.
2. Clona **tu fork**:
   ```bash
   git clone https://github.com/<tu-usuario>/GOOGLE-ADK-AGENT.git
   cd GOOGLE-ADK-AGENT
   ```
3. Registra el repositorio original como `upstream` para mantener tu copia actualizada:
   ```bash
   git remote add upstream https://github.com/<usuario>/GOOGLE-ADK-AGENT.git
   git remote -v
   ```
4. Sincroniza tu fork con el original cuando haya cambios nuevos:
   ```bash
   git fetch upstream
   git checkout main
   git merge upstream/main
   git push origin main
   ```

| Comando | Para qué sirve |
| :-- | :-- |
| `git clone <url>` | Descarga una copia local del repositorio con todo su historial. |
| `git remote add upstream <url>` | Registra el repositorio original para poder traer sus actualizaciones. |
| `git fetch upstream` | Descarga los cambios del repositorio original sin modificar tus archivos. |
| `git merge upstream/main` | Integra esos cambios en tu rama local. |
| `git push origin main` | Sube la rama actualizada a tu fork en GitHub. |

---

## Configuración del entorno

Las claves y el modelo se cargan desde `.env`, que **no debe subirse al repositorio** (inclúyelo en `.gitignore`).

| Elemento | Detalle |
| :-- | :-- |
| Archivo | `.env` en la raíz de la carpeta del agente o del proyecto |
| Contenido | Claves de API y parámetros del modelo del `root_agent` |
| Control de versiones | Excluido mediante `.gitignore` |

**Crear el archivo `.env`**

```bash
# Linux
touch .env

# Windows (PowerShell)
New-Item .env -ItemType File
```

**Ejemplo de contenido** *(ajusta los nombres de variables al proveedor y modelo que uses)*

```env
GROQ_API_KEY=tu_clave_de_groq_aqui
```

**Ejemplo mínimo de `.gitignore`**

```gitignore
.venv/
.env
__pycache__/
*.pyc
```

---

## Requisitos y ejecución

| Requisito | Detalle |
| :-- | :-- |
| Lenguaje | Python 3.10 o superior |
| Paquete | `google-adk` (extensiones opcionales: `google-adk[extensions]`) |
| Sistema | Linux o Windows (PowerShell / CMD) |
| Interfaz | `adk web` en el navegador |

**Pasos en Linux**

```bash
cd ~/GOOGLE-ADK-AGENT && python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip && pip install google-adk
adk web agents
```

**Pasos en Windows (PowerShell)**

```powershell
cd ~\GOOGLE-ADK-AGENT; python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip; pip install google-adk
adk web agents
```

*(Si usas **CMD**, la activación del entorno es `.venv\Scripts\activate.bat`.)*

**Extensiones opcionales**

```bash
pip install "google-adk[extensions]"
```

**Para qué sirve cada comando**

| Comando | Para qué sirve |
| :-- | :-- |
| `python3 -m venv .venv` / `python -m venv .venv` | Crea un **entorno virtual** para aislar las librerías del proyecto de las del sistema. |
| `source .venv/bin/activate` / `.\.venv\Scripts\Activate.ps1` | **Activa** el entorno virtual para que `python` y `pip` trabajen dentro de él. |
| `pip install --upgrade pip && pip install google-adk` | Actualiza `pip` e instala el paquete principal de **Google ADK**. |
| `adk web agents` | Inicia el **servidor y la interfaz web** apuntando a la carpeta `agents/`, para chatear con el agente y observar su ejecución. |
| `pip install "google-adk[extensions]"` | Instala **dependencias opcionales**; las comillas evitan que la shell interprete los corchetes. |

---

## Solución de problemas

| Problema | Causa probable | Solución |
| :-- | :-- | :-- |
| `adk` no se reconoce como comando | El entorno virtual no está activado o `google-adk` no se instaló en él | Activa `.venv` y vuelve a ejecutar `pip install google-adk` |
| Error de ejecución de scripts en PowerShell al activar `.venv` | La política de ejecución bloquea `Activate.ps1` | Ejecuta `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` o usa CMD con `activate.bat` |
| `adk web` no muestra tu agente | Se ejecutó desde una carpeta incorrecta o falta `__init__.py` / `agent.py` | Ejecuta `adk web agents` desde la raíz del proyecto y verifica `agents/<nombre_agente>/` |
| El agente no responde o falla la autenticación | Falta la clave de API o el `.env` no se cargó | Revisa que `.env` exista y que la variable de la clave esté definida |
| `zsh: no matches found: google-adk[extensions]` | La shell interpreta los corchetes como comodines | Escribe el paquete entre comillas: `pip install "google-adk[extensions]"` |

---

## Roadmap de desarrollo

Sigue este orden progresivo si partes desde cero.

| # | Etapa | Resultado esperado |
| :-: | :-- | :-- |
| 1️⃣ | **Preparar el entorno** | Carpeta del proyecto, `.venv` activo y dependencias instaladas |
| 2️⃣ | **Definir la estructura** | `agents/tienda_delta/` con `__init__.py` y `agent.py`, más `.gitignore`, `.env` y `requirements.txt` |
| 3️⃣ | **Configurar variables y modelo** | Clave `GROQ_API_KEY` cargada desde `.env` y modelo definido para el `root_agent` |
| 4️⃣ | **Crear el `root_agent`** | Instrucciones, rol y reglas de comportamiento escritos en `agent.py` |
| 5️⃣ | **Probar en local con `adk web`** | Agente respondiendo en el navegador y trazas visibles |
| 6️⃣ | **Agregar tools y subagentes** | Funciones Python y responsabilidades divididas cuando el caso lo amerite |
| 7️⃣ | **Integrar y desplegar** | Agente conectado a tu aplicación, base de datos o entorno final (Docker y Git) |

---

### 📁 Base de carpetas y archivos iniciales

> [!NOTE]
> Esta base se crea **a mano** antes de ejecutar nada. Los comandos del entorno virtual vienen en la siguiente subsección.

| Elemento | Dónde se crea | Qué hace |
| :-- | :-- | :-- |
| 📂 **`GOOGLE-ADK-AGENT/`** | Ubicación de tu elección | Carpeta principal del proyecto |
| 📂 **`agents/`** | Dentro de `GOOGLE-ADK-AGENT/` | Contiene todos los agentes del proyecto |
| 📂 **`tienda_delta/`** *(con guion bajo)* | Dentro de `agents/` | Paquete del agente |
| 📄 **`__init__.py`** | Dentro de `agents/tienda_delta/` | Expone el agente al runtime de ADK |
| 📄 **`agent.py`** | Dentro de `agents/tienda_delta/` | Definición del `root_agent`, instrucciones y tools |
| 🚫 **`.gitignore`** | Raíz del proyecto | Excluye `.env`, `.venv/` y cachés del repositorio |
| 🔑 **`.env`** | Raíz del proyecto | Guarda tu clave de Groq (`GROQ_API_KEY`) |
| 📋 **`requirements.txt`** | Raíz del proyecto | Lista las dependencias del proyecto |

**Resultado esperado**

```text
GOOGLE-ADK-AGENT/
├── agents/
│   └── tienda_delta/
│       ├── __init__.py
│       └── agent.py
├── .env
├── .gitignore
└── requirements.txt
```

---

### 🐍 Comandos del entorno virtual `.venv`, `pip` e instalación

#### 1️⃣ Crea el entorno virtual llamado `.venv`

| Sistema | Comando |
| :-- | :-- |
| 🐧 **Linux** | `python3 -m venv .venv` |
| 🪟 **Windows (PowerShell o CMD)** | `python -m venv .venv` |

> ✅ **Verificación:** revisa que aparezca la carpeta `.venv` dentro del directorio de tu proyecto.

#### 2️⃣ Activa el entorno virtual en tu terminal

| Sistema | Comando |
| :-- | :-- |
| 🐧 **Linux** | `source .venv/bin/activate` |
| 🪟 **Windows (PowerShell)** | `.\.venv\Scripts\Activate.ps1` |
| 🪟 **Windows (CMD)** | `.venv\Scripts\activate.bat` |

> ✅ **Verificación:** el inicio de la línea de comandos muestra `(.venv)`.

#### 3️⃣ Actualiza `pip` e instala las dependencias

| Sistema | Comando |
| :-- | :-- |
| 🐧 **Linux** | `pip install --upgrade pip && pip install google-adk python-dotenv litellm` |
| 🪟 **Windows (PowerShell)** | `python -m pip install --upgrade pip; pip install google-adk python-dotenv litellm` |
| 🪟 **Windows (CMD)** | `python -m pip install --upgrade pip && pip install google-adk python-dotenv litellm` |

> ✅ **Verificación:** la instalación termina sin errores y el paquete `google-adk` queda disponible dentro de `.venv`.

**Contenido sugerido de `requirements.txt`**

```text
google-adk
python-dotenv
litellm
```

> [!TIP]
> Con ese archivo, cualquier persona que clone o haga fork del proyecto instala todo con un solo comando: `pip install -r requirements.txt`.

---

### 🔑 Configura la clave de Groq y el agente

**Archivo `.env` (raíz del proyecto)**

```env
GROQ_API_KEY=tu_clave_de_groq_aqui
```

**Archivo `agents/tienda_delta/__init__.py`**

```python
from . import agent
```

**Archivo `agents/tienda_delta/agent.py`** *(ejemplo mínimo; ajusta las instrucciones a tu caso)*

```python
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

load_dotenv()  # Carga GROQ_API_KEY desde el archivo .env

root_agent = Agent(
    name="agente_principal",
    model=build_ia_model(),
    description="Coordina la tienda y delega al subagente correspondiente.",
    instruction=(
        "Eres el agente principal de la tienda. Delega a agente_catalogo, "
        f"agente_pedidos o agente_soporte según lo que pida el usuario. {LENGUAJE} {Lenguaje_rootAgent}"
    ),
    sub_agents=[agente_catalogo, agente_pedidos, agente_soporte],
)
```

---

### ▶️ Cómo correr el proyecto

Con el entorno `.venv` activo y estando en la raíz del proyecto (`GOOGLE-ADK-AGENT`):

| Sistema | Comando |
| :-- | :-- |
| 🐧 **Linux** | `adk web agents` |
| 🪟 **Windows (PowerShell o CMD)** | `adk web agents` |

1. Ejecuta el comando; la terminal mostrará una dirección local (normalmente `http://localhost:8000`).
2. Ábrela en tu navegador.
3. En el selector de agentes elige **`tienda_delta`**.
4. Escribe un mensaje de prueba en el chat y revisa en el panel de trazas cómo responde, qué herramientas llama y si delega en algún subagente.
5. Para detener el servidor, presiona `Ctrl + C` en la terminal.

> ✅ **Verificación:** el agente `tienda_delta` aparece en el selector y responde a tu mensaje.

**Cada vez que vuelvas a trabajar en el proyecto**

```bash
# Linux
cd ~/GOOGLE-ADK-AGENT
source .venv/bin/activate
adk web agents
```

```powershell
# Windows (PowerShell)
cd ~\GOOGLE-ADK-AGENT
.\.venv\Scripts\Activate.ps1
adk web agents
```

---

## Cómo contribuir

1. Haz **fork** del repositorio y clona tu copia (ver [Obtener el proyecto](#obtener-el-proyecto-clonar-o-hacer-fork)).
2. Crea una rama para tu cambio:
   ```bash
   git checkout -b feature/nombre-del-cambio
   ```
3. Realiza tus cambios y pruébalos en local con `adk web agents`.
4. Registra los cambios con un mensaje claro:
   ```bash
   git add .
   git commit -m "feat: descripción breve del cambio"
   ```
5. Sube la rama a tu fork:
   ```bash
   git push origin feature/nombre-del-cambio
   ```
6. Abre un **Pull Request** hacia la rama `main` del repositorio original describiendo qué cambia y cómo probarlo.

**Buenas prácticas**

- Nunca subas el archivo `.env` ni claves de API.
- Un cambio por *pull request*, con mensajes de commit descriptivos.
- Si agregas una herramienta o subagente, documenta su propósito en las instrucciones del agente.

---

## Equipo de desarrollo

<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=6,11,20&height=3" width="100%" />
</div>

<div align="center">

| Desarrollador | Rol | Responsabilidades clave | Repositorio |
| :--- | :--- | :--- | :---: |
| **Erick Lopez** | Arquitecto de software y líder técnico | Diseño de la arquitectura del agente, instrucciones del `root_agent` y definición de herramientas | [![GitHub](https://img.shields.io/badge/GitHub-Perfil-24292F?style=for-the-badge&logo=github&logoColor=white)](https://github.com/usuarioErickLopez-TECH) |

</div>

<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=6,11,20&height=3" width="100%" />
</div>