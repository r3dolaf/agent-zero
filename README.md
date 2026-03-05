# 🧬 The Morphing Agent (Agent-Zero)

Bienvenido a **The Morphing Agent**, un proyecto experimental de Inteligencia Artificial enfocado en la creación de un sistema de software capaz de **reescribirse a sí mismo** de forma autónoma, controlada y segura usando Modelos de Lenguaje Locales (Ollama).

## 🚀 Arquitectura del Bucle Evolutivo

Este proyecto implementa una arquitectura de **Sandbox (Caja de Arena)** con barreras estrictas de seguridad (Fitness Testing) para evitar que la IA rompa su núcleo o ejecute acciones destructivas durante su evolución.

El sistema consta de 3 piezas clave:

1.  **`core_engine.py` (El Cerebro Inmutable)**:
    Es el motor de evolución. Este archivo **nunca se muta a sí mismo**. Se encarga de correr en un bucle infinito que:
    - Lee las misiones pendientes del `backlog.txt`.
    - Pasa el código actual a **Ollama** (`llama3.2`) vía API local y le pide una mejora/refactorización.
    - Somete el código resultante a **Pruebas de Aptitud (Fitness Checks)** aislando posibles efectos secundarios.
    - Si el test de sintaxis pasa, genera registros visuales (diffs) y sobrescribe las habilidades del agente.

2.  **`skills.py` (La Caja de Herramientas Mutante)**:
    Es el "tabula rasa" del sistema. Este es el archivo de código que la IA reescribe en cada iteración. Aquí van a parar todas las funciones matemáticas, de procesamiento de texto o de sistema que el `core_engine` obliga a desarrollar al LLM.

3.  **Los Registros y Auditorías (Transparencia)**:
    - `backlog.txt`: La lista de tareas pendientes (Currículum) para la IA. Si está vacío, la IA refactorizará su código para hacerlo más limpio.
    - `evolution_log.md`: Un changelog textual escrito por la propia IA donde explica *qué ha cambiado y por qué*.
    - Directorio `audits/`: Archivos forenses visuales (`.html` y `.diff`) generados automáticamente en cada iteración para poder hacer code-review humano de cada mutación.
    - Directorio `backups/`: Copias de seguridad de cada versión de `skills.py` previas a la mutación.

## 🛠️ Requisitos de Instalación

1.  **Entorno Virtual**: Requiere Python 3.
    ```bash
    python -m venv venv
    .\venv\Scripts\activate
    ```
2.  **Dependencias**:
    ```bash
    pip install ollama
    ```
3.  **Motor LLM**:
    Tener instalado [Ollama](https://ollama.com/) en ejecución local con el modelo `llama3.2` descargado (`ollama run llama3.2`).

## ▶️ Uso Básico

1. Añade instrucciones o tareas de programación puras en tu archivo `backlog.txt`. Ejemplo: `[ ] Crea una función para organizar listas`.
2. Lanza el motor de evolución:
   ```bash
   python core_engine.py
   ```
3. Observa cómo el sistema diseña el código y verifica los archivos resultantes en la consola.
4. Consulta el archivo `manual_uso_skills.md` para aprender cómo integrar las funciones fabricadas en tus propios proyectos o cómo llamarlas desde la consola de Python.

---
*Este proyecto fue desarrollado íntegramente de la mano de un Agente IA para explorar arquitecturas de automatización basadas en Software Evolutivo Local.*
