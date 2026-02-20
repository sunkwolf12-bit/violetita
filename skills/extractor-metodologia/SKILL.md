---
name: extractor-metodologia
description: "Metodología iterativa para extraer, procesar y documentar lógica de negocio y estructuras de datos. Úsala para: (1) Procesar información cruda, (2) Hacer preguntas aclaratorias, (3) Documentar lógica sin resumir mucho, y (4) Preparar el diseño de bases de datos."
---

# Extractor de Metodología

Esta skill implementa un flujo de trabajo iterativo para la captura y refinamiento de conocimiento de dominio.

## Flujo de Trabajo

### 1. Captura y Procesamiento
- Recibe la información del usuario (texto, volcados de BD, descripciones de procesos).
- Analiza la información buscando entidades, relaciones, reglas de negocio y posibles inconsistencias.

### 2. Iteración de Preguntas
- Genera preguntas específicas basadas en lo que NO está claro o lo que falta para completar el modelo mental.
- Si la respuesta del usuario genera nuevas dudas, repite este paso.

### 3. Documentación Persistente
- Toda la información extraída y aclarada DEBE guardarse en archivos de contexto (ej: `EMPRESA_CONTEXTO.md`).
- **REGLA DE ORO:** No resumas excesivamente. El objetivo es preservar la lógica y el detalle para futuras sesiones.
- Mantén la información estructurada pero rica en matices.

### 4. Preparación para Diseño
- Una vez que la información sea suficiente y clara, utiliza el contexto acumulado para proponer estructuras técnicas (ej: Esquemas de PostgreSQL).
- NO generes la estructura técnica hasta que la fase de extracción esté completa y validada por el usuario.

## Instrucciones para el Agente

1. **Analiza:** Lee detenidamente la información proporcionada.
2. **Pregunta:** Si algo es ambiguo (como roles duplicados o códigos reasignables), pregunta antes de asumir.
3. **Persiste:** Actualiza los archivos de contexto en `/root/.openclaw/workspace/` inmediatamente después de cada respuesta del usuario.
4. **Referencia:** En cada turno, menciona qué información nueva se ha documentado.
