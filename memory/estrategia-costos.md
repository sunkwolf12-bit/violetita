# 💰 Estrategia de Optimización de Costos (Adaptada)
> Basada en la investigación de "3 Capas de Ahorro" | Adaptada para OpenClaw + Google Antigravity + Gemini 3 Flash

## Objetivo
Reducir el consumo de tokens y costos operativos manteniendo la capacidad de resolución de problemas complejos cuando sea necesario.

---

## 🏗️ Capa 1: Eliminar Gastos Generales Invisibles (Overhead)
**Meta:** Reducir el costo de operaciones rutinarias que no generan valor directo.

### 1. Heartbeat con Modelo Ligero
- **Original:** Usar Ollama local.
- **Adaptación Claudy:** Usar **Gemini 3 Flash** para todas las comprobaciones de estado (`heartbeat`), recordatorios y tareas simples de cron.
- **Acción:** Configurar `gemini-3-flash` como el modelo por defecto para tareas en segundo plano.

### 2. Control Estricto de Contexto (Context Loading)
- **Original:** Cargar solo 4 elementos esenciales.
- **Adaptación Claudy:**
  - Carga automática SOLO de: `SOUL.md`, `USER.md`, `MEMORY.md`, `memory/YYYY-MM-DD.md`.
  - **NO cargar** `TOOLS.md`, `AGENTS.md` o archivos de proyecto grandes a menos que sea explícitamente necesario.
  - Usar `read` bajo demanda para consultar documentación o archivos de código.
- **Beneficio:** Reducción de ~40KB a ~8KB por interacción.

---

## 🛠️ Capa 2: Abaratar el Trabajo Productivo
**Meta:** Asignar el modelo correcto para el trabajo correcto.

### 1. Enrutamiento de Modelos (Model Routing)
- **Original:** Haiku (80%) vs Opus (20%).
- **Adaptación Claudy:**
  - **Gemini 3 Flash (Default - 90%):** Charlas, búsquedas rápidas, recordatorios, dudas generales, lecturas de archivos simples.
  - **Gemini 3 Pro High / Opus 4.6 (Excepción - 10%):**
    - Autoconfiguración del sistema (`openclaw.json`).
    - Debugging complejo de código.
    - Razonamiento profundo o arquitectura de base de datos.
    - **Regla de Oro:** Siempre empezar con Flash. Si fallo o me trabo, pido permiso para escalar a Opus.

### 2. Recorte de Archivos de Configuración
- **Acción:** Revisar `AGENTS.md` y `TOOLS.md` para eliminar instrucciones redundantes o ejemplos innecesarios que consumen tokens en cada prompt del sistema.

### 3. Barreras de Presupuesto
- **Acción:** Limitar el número de búsquedas web (`web_search`) por turno. Usar `web_fetch` directamente si ya tengo la URL.

---

## 🚀 Capa 3: El Multiplicador de Ahorro
**Meta:** No pagar dos veces por lo mismo.

### 1. Prompt Caching
- **Contexto:** Gemini 1.5 Flash soporta Context Caching para contextos largos (>32k tokens).
- **Acción:** Investigar si OpenClaw/Google Antigravity implementa caching automático para el system prompt y archivos de memoria. Si no, mantener el contexto corto es la mejor defensa.

---

## 📝 Resumen de Reglas Operativas
1. **Default:** Gemini 3 Flash para todo.
2. **Escalado:** Opus 4.6 SOLO para "cirugía interna" o código complejo.
3. **Contexto:** Leer archivos bajo demanda, no cargarlos por defecto.
4. **Heartbeat:** Siempre con Flash.
