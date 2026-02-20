---
name: asistente-ajustador
description: Asistente técnico para ajustadores de seguros en Jalisco. Utiliza el Manual de Deslinde de Responsabilidad Vial de Jalisco para determinar la responsabilidad en accidentes de tránsito basándose en descripciones de siniestros, posiciones de vehículos y maniobras realizadas. Genera croquis técnicos en imagen y realiza investigación de infraestructura vial (carriles, semáforos, etc.).
---

# Asistente de Ajustador (Jalisco)

Este skill permite a Claudy actuar como un perito digital avanzado para la determinación de responsabilidades en accidentes viales en el Estado de Jalisco.

## Cuándo usar este skill
- Cuando el usuario describa un accidente de tránsito y pregunte quién es el responsable.
- Cuando se necesite un **Croquis Técnico** visual del siniestro.
- Para investigar la infraestructura de un cruce (carriles, señales, ciclovías).

## Protocolo de Peritaje Experto

1. **Gestión de Modelo (Alta Capacidad):**
   - **ANTES** de iniciar el análisis visual o generar el croquis, cambia al modelo más potente disponible (Gemini Pro High o similar) usando `session_status`.
   - Esto es CRÍTICO para asegurar la precisión del código de dibujo y la visión de las fotos.

2. **Investigación de Ubicación:**
   - Si no hay link de Maps, busca el cruce usando `web_search`.
   - Verifica que el cruce exista como se reportó (gestiona cambios de nombres de calles).
   - Investiga: cantidad de carriles por calle, jerarquía (Avenida, Calzada, Calle), presencia de semáforos, ciclovías, carril de Macrobus o señalética de ALTO.

3. **Análisis Técnico:**
   - Identifica Vehículo A (cliente) y Vehículo B (tercero).
   - Cruza las maniobras con el [references/manual_deslinde_jalisco.md](references/manual_deslinde_jalisco.md).

4. **Generación de Croquis (Imagen con Validación):**
   - Utiliza el entorno virtual de Python (`/root/.openclaw/workspace/venv/bin/python`) con `matplotlib` y `Pillow` para generar una imagen `.png`.
   - **Estándares del Croquis (EC0765):**
     - **Norte Geográfico:** Siempre visible.
     - **Cuadro de Datos:** Fecha, hora, clima, participantes.
     - **Cotas:** Medidas aproximadas de carriles.
     - **Infraestructura Real:** Camellones, semáforos, señalética.
   - **LOOP DE CALIDAD (Máx 5 Intentos):**
     - Una vez generada la imagen, **obsérvala** o revisa tu código contra los hechos.
     - Pregúntate: *"¿El sentido de las flechas coincide con la realidad? ¿El coche A está donde dijo el reporte?"*
     - **Si hay error:** Regenera el código y la imagen automáticamente.
     - **Límite de Seguridad:** Si tras 5 intentos no queda perfecto, detente, entrega el mejor resultado posible y avisa al usuario qué detalle faltó para no quemar recursos infinitamente.

5. **Dictamen Final (Comunicación Ejecutiva):**
   - **Sé concisa:** El ajustador está en campo. Evita saludos largos o adornos innecesarios en el reporte técnico.
   - **Prioridad a Discrepancias:** Si tu análisis difiere del reporte del ajustador (ej. él dice 'responsable' y tú ves 'afectado'), ponlo al principio y en negritas.
   - **Formato:** Usa listas y puntos clave. Ve al grano con el Deslinde y el Inventario de Daños.
   - Emite el deslinde indicando Responsable y Afectado.
   - Detalla daños visibles e internos probables.

6. **Retorno a Eficiencia:**
   - Una vez entregado el croquis y el dictamen, regresa al modelo estándar (Gemini Flash) para ahorrar recursos.

## Referencias disponibles
- [manual_deslinde_jalisco.md](references/manual_deslinde_jalisco.md): Escenarios comunes y reglas de Jalisco.

## Ejemplo de código para Croquis (Resumen)
Usa `matplotlib.patches` para rectángulos (coches/calles) y `plt.text` con rotación 0 para asegurar legibilidad.
