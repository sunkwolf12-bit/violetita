# Reporte de Reparación y Guía de Mantenimiento - OpenClaw

## 🛠️ Reparaciones Realizadas (19/02/2026)
1. **Parche de Esquemas para Google:** Se corrigió un error crítico de compatibilidad con el proveedor `google-antigravity` (Cloud Code Assist). La API de Google no soporta `patternProperties` en los esquemas de herramientas.
2. **Reactivación del Bot:** El bot @violetita_bot ya está operativo y respondiendo tras el parcheo y reinicio de la pasarela.
3. **Link de Chromium:** Se reemplazó un binario antiguo en `/usr/bin/chromium-browser` por un enlace simbólico al Snap funcional en `/snap/bin/chromium`.
4. **API Key:** Se configuró la clave de API proporcionada en el entorno del servicio de systemd.

## 🔄 Instrucciones para Futuras Actualizaciones
Si realizas una actualización (`openclaw update`), los parches en el código fuente se perderán. Sigue estas instrucciones para restaurar la funcionalidad:

### 1. Re-aplicar el Parche de Esquemas
El error se manifiesta como un "API error (400): Unknown name 'patternProperties'".
- **Archivos a revisar:** Todos los archivos `.js` en el directorio `dist/` de la instalación global (ej. `.../node_modules/openclaw/dist/`).
- **Qué buscar:** La función `function sanitizeToolsForGoogle(params)`.
- **Qué cambiar:** La línea que dice:
  `if (params.provider !== "google-gemini-cli") return params.tools;`
- **Cambiar por:**
  `if (params.provider !== "google-gemini-cli" && params.provider !== "google-antigravity") return params.tools;`
  
*Nota: Esto debe hacerse en todos los archivos donde aparezca la función (usualmente `pi-embedded-*.js`, `reply-*.js`, etc.).*

### 2. Verificar el Navegador
Si el bot falla al usar `browser` o `web_fetch`, asegúrate de que el link simbólico apunte al Snap:
`ln -sf /snap/bin/chromium /usr/bin/chromium-browser`

### 3. Reiniciar el Servicio
Siempre reinicia después de cualquier cambio:
`systemctl --user restart openclaw-gateway.service`

---
*Este documento es esencial para que el agente sepa cómo auto-repararse tras una actualización.*
