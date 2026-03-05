# 📖 Manual de Uso: Cómo aprovechar tu `skills.py`

Este manual detalla exactamente cómo poner a trabajar el código que tu Agente Evolutivo (`core_engine.py`) ha escrito dentro del archivo `skills.py`.

Imagina que `skills.py` es una **Caja de Herramientas**. El agente es el herrero que forja los martillos, pero tú eres quien elige cuándo usarlos y contra qué clavo.

---

## 🛡️ Concepto Previo: El "Bloque de Seguridad" (`__main__`)

Para usar cualquier herramienta del agente, primero debes entender la regla de oro constructiva que le hemos impuesto: **El bloque `__main__`**.

En el archivo `skills.py` verás siempre algo como esto al final:
```python
# Definición de herramientas (Disponibles para uso externo)
def mi_herramienta_1(): ...
def mi_herramienta_2(): ...

# Bloque de Seguridad:
if __name__ == "__main__":
    # Solo el código dentro de este bloque se ejecutará 
    # de forma automática al hacer doble clic en skills.py
    mi_herramienta_1()
```

Gracias a este escudo protector, **importar `skills.py` es siempre seguro**. Nunca borrará archivos ni enviará emails a menos que tú llames explícitamente a sus herramientas por su nombre.

---

## 🛠️ Método 1: Uso Interactivo (El Laboratorio)
*Ideal para: Pruebas rápidas, jugar con las nuevas herramientas o usarlas como calculadora avanzada.*

Python trae una consola interactiva donde puedes usar tus herramientas sobre la marcha, sin crear archivos nuevos.

**Paso a paso:**
1. Abre tu terminal (consola) dentro de la carpeta `agent-zero`.
2. Activa el entorno virtual si aplica: `.\venv\Scripts\activate`
3. Escribe únicamente: `python` y presiona Enter. (Aparecerá el prompt `>>>`).
4. Importa la caja de herramientas con este comando:
   ```python
   >>> import skills
   ```
5. Ahora puedes usar cualquier función escribiendo `skills.` seguido del nombre de la función que el agente creó.

**Ejemplo Práctico:**
Si en tu backlog le pediste: *"Crea una función llamada `genera_fechas`..."*, ahora puedes hacer:
```python
>>> import skills
>>> mis_fechas = skills.genera_fechas(cantidad=5)
>>> print(mis_fechas)
```

---

## 🏗️ Método 2: Como una Librería en tus Scripts Personales 
*Ideal para: Desarrollar tus propios proyectos más rápido usando el código de la IA como bloques de piezas.*

No tienes por qué tocar el código de `skills.py`. La idea es que aproveches ese código en **tus propios programas**.

**Paso a paso:**
1. En la misma carpeta `agent-zero` (al lado de `skills.py`), crea un archivo nuevo. Llámalo, por ejemplo, `mi_proyecto.py`.
2. Dentro de tu archivo nuevo, pon al principio: `import skills`.
3. Llama a las funciones del agente donde te convenga.

**Ejemplo Práctico (`mi_proyecto.py`):**
Supongamos que le pediste a la IA que programara una función analítica de textos en el backlog. Tú puedes crear este programa:

```python
import skills
import os

print("--- Bienvenido a mi App de Auditoría ---")
# Usamos la función de la IA para leer el backlog
contenido = skills.read_from_file('backlog.txt')

# Usamos la función Matemática de la IA que cuenta la longitud
longitud = skills.count_character_frequency(contenido)

print(f"El texto analizado tiene {len(longitud)} caracteres únicos.")
```
Luego vas a tu consola normal y ejecutas: `python mi_proyecto.py`. ¡El trabajo duro de lógica y matemáticas lo hizo la IA, tú solo unes las piezas!

---

## ⚡ Método 3: La Terminal Mágica (CLI)
*Ideal para: Automatización desde el sistema operativo, o no querer escribir código Python nunca más.*

Esta es la forma **más profesional**. En vez de importar `skills.py`, lo conviertes en un programa de "Línea de Comandos" (CLI). Para que esto funcione, **debes pedírselo al LLM en el backlog**.

**Paso 1: La petición en el Backlog.txt**
Escribe como tarea final algo así: 
> *"[ ] Añade una interfaz de línea de comandos (usando la librería 'argparse') dentro del bloque `__main__` para que yo pueda mandar a ejecutar cualquiera de tus habilidades directamente desde la terminal del sistema."*

**Paso 2: La ejecución de la "Alerta Tormenta"**
Una vez la IA te programe el menú en el bloque `__main__`, ya ni siquiera tienes que programar módulos de Python. Si el LLM construyó la función `alerta_tormenta()`, ejecutarás esa función enviándole datos desde Windows (PowerShell/CMD) así:

```bash
# Estando en la consola normal del sistema:
python skills.py --ejecutar alerta_tormenta --ciudad "Madrid" --email "yo@test.com"
```

El script de `skills.py` se encenderá, leerá los argumentos de Windows, llamará internamente a su propia herramienta pasándole `"Madrid"` como parámetro, enviará el email, y se volverá a apagar.

Esta mecánica es la que permite que, en el futuro, un script de la Raspberry Pi llame al script de la IA directamente desde el Cron del sistema operativo todos los días a las 8:00 AM sin que tú tengas que tocar una sola línea de código Python.
