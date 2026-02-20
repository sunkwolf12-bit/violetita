# Información de la Empresa: Mutualidad Proteg-rt

## Descripción General
Mutualidad Proteg-rt es una empresa de seguros familiar con sede en Jalisco, México. Se dedica a la protección vehicular y gestión de siniestros.

## Estructura Organizacional
- **Director General:** Óscar (hermano de Fer).
- **Gerente de Cobranza:** Elena (esposa de Fer).
- **Encargado de Sistemas:** Fer (trabaja de forma remota y cubre guardias de ajustador).

### Personal y Roles
La empresa gestiona su personal mediante una tabla de empleados con los siguientes roles y atributos clave:
- **Multiroles:** Es común y fundamental. Un empleado puede tener múltiples funciones activas. 
  - **Óscar:** Director General, Ajustador, Vendedor y Cobrador.
  - **Fer:** Sistemas (arma secreta), Vendedor y Ajustador.
  - **Vendedores:** Pueden ser habilitados como cobradores tras cierto tiempo para asegurar su comisión.
- **Diferenciación de Comisiones:** 
  - Existe una distinción crítica entre **Vendedor** y **Colaborador**.
  - Ambos comisionan de forma distinta y tienen prestaciones diferentes.
- **Identificación y Atributos:** `id_empleado`, `nombre`, `nombre_completo`, `nombre_clave` (V1, JORGE, M8, etc.), `telegram_id`, `username`, `password` (bcrypt).
- **Códigos Operativos (Inmutabilidad):**
  - **Vendedores (V1, V2...):** Son incrementales y **nunca se reciclan**. Si un vendedor se da de baja, su código queda inactivo permanentemente para evitar colisiones de datos históricos (herencia del manejo en Excel).
  - **Ajustadores (Móvil 1, Móvil 7...):** Actualmente no se reciclan, aunque hay espacio en la numeración. (M1: Óscar, M7: Fer, M8: Liz, M10: Fidel).
  - **Cobradores Puros:** Existen empleados que son exclusivamente cobradores (Jorge, Edgar, Francisco, Eduardo) y no realizan ventas. No tienen acceso a cobro de comisiones por venta.
- **Uso de Telegram (Automatización):**
  - **Notificaciones Individuales:** Se notifican pólizas listas, problemas de pago de clientes o cancelaciones para que el vendedor intente recuperar la venta/comisión.
  - **Grupos de Siniestros:** Existe un grupo principal de la Mutualidad donde se reportan los siniestros registrados. El sistema envía automáticamente los datos del siniestro al grupo.

### Estructura de Departamentos
Se manejan varios departamentos, algunos con personal de oficina y otros con personal de campo:

1. **Dirección General:** Liderado por Óscar.
2. **Ventas:** Gerente: Gabriela López. Personal de campo (cambaceo, visitas).
3. **Cobranza:** Gerente: Elena. Se divide en:
   - *Administrativo/Oficina:* Gestión interna.
   - *Campo/Calle:* Cobradores (objetivo de la futura app móvil).
4. **Administración:** Gerente: Violeta. Auxiliar: Lupita (hermana de Fer).
5. **Recursos Humanos:** Gerente: Violeta. Departamento de nueva creación para gestionar vacaciones, permisos sin goce de sueldo, contrataciones, etc.
6. **Sistemas:** No se creará como departamento formal; lo integra Fer (y Claudy como "arma secreta").

### Hallazgos de la Auditoría Inicial (Base de Datos de Copia)
- **Conexión:** Exitosa al host Hostinger (MySQL). Credenciales protegidas.
- **Tabla `empleados`:** Se detectó redundancia de flags (`es_vendedor`, `es_ajustador`) y mezcla de atributos de distintos perfiles en una sola tabla ancha. **El usuario considera esta unificación un error**.
- **Inconsistencias:** Uso de IDs entre corchetes en campos de texto (ej. `[1] Nombre`), herencia directa de lógica de Excel.
- **Tablas Redundantes Detectadas:** 
  - `vendedor`, `cobrador`, `adjusters`: Confirmado por Fer como **BASURA LEGACY**. No se migrarán tal cual.
  - **Estrategia de Migración:** **ETL Total**. Se diseñará una estructura nueva e ideal en PostgreSQL sin retrocompatibilidad. Se crearán scripts para extraer, transformar y cargar los datos útiles. Lo que falte se capturará manualmente. **Prioridad: Cero vicios del pasado.**
- **Inventario:** Se han listado 62 tablas listas para auditar por áreas.

### Mapa de Datos Reales vs Nombres de Columna (Tabla `polizas`)
| Nombre Columna | Contenido Real | Ejemplo (Sample) | Notas de Migración |
| :--- | :--- | :--- | :--- |
| `tipo` | **Modelo Comercial** | "TSURU", "CHEVY", "SPARK" | Renombrar a `vehicle_model_name`. |
| `modelo` | **Año del Vehículo** | "1990", "1999" | Renombrar a `vehicle_year`. |
| `tipo_vehiculo` | **Categoría/Clase** | "PICKUP", "AUTOMOVIL" | Renombrar a `vehicle_class_label`. Redundante con `clave`. |
| `clave_vehiculo` | **ID Categoría** | 101 (Auto), 103 (Pickup) | **DATO MAESTRO TARIFAS**. Vinculado a `coverages`. |
| `marca` | Marca (Correcto) | "NISSAN", "CHEVROLET" | OK. |
| `entrega` | **Comisionista Entrega** | "Vendedor", "Cobrador" | **REGLA DE NEGOCIO:** Genera comisión por entregar la póliza física. |
| `folio` | ID Principal (Público) | 11000, 11001 | Mantener como identificador clave |
| `renewal_folio` | Enlace a póliza anterior | NULL, Int | Clave para armar historial |
| `folio_contrato` | **Folio Papel Físico** | Int | Control de inventario de blocks de notas/contratos pre-impresos. |
| `servicios_grua_disponibles` | **Saldo de Grúas** | Int (Ej: 2, 1, 0) | **LÓGICA:** Se inicializa según cobertura. Se resta al usar servicio. |
| `has_payment_issues` | **Riesgo de Pago** | Bool | Afecta elegibilidad para "Amplia Select". Futura Blacklist. |
| `has_fraud_observation` | **Riesgo de Fraude** | Bool | Afecta elegibilidad para "Amplia Select". Futura Blacklist. |
| `servicio` | Uso del vehículo | "COMERCIAL", "PARTICULAR" | `service_type` |
| `cobertura` | Plan contratado | "RC PREMIUM", "AMPLIA" | `coverage_plan` |

**Corrección Importante:** `tipo` es el nombre comercial del coche (Tsuru, Spark). `tipo_vehiculo` y `clave_vehiculo` son la clasificación que define el precio (Automóvil vs Pickup).
**Regla de Negocio:** El campo `entrega` no es solo informativo; determina el pago de una comisión por entrega de documento físico.
**Inventario de Papel:** `folio_contrato` controla los folios físicos que los vendedores traen en la calle.
**Saldo de Servicios:** `servicios_grua_disponibles` no es estático; se consume con el uso.

- **Pólizas y Vehículos:**
  - Actualmente los datos del vehículo (`marca`, `modelo`, `serie`, `placas`) están embebidos en la tabla `polizas`. Esto genera duplicidad si un cliente asegura el mismo coche varias veces.
  - **Decisión:** Los datos históricos se migrarán vía ETL a una estructura limpia.
- **Pagos y Recibos:**
  - `recibos` tiene un campo `asignado` con códigos tipo "V38".
  - `pagos` vincula `folio` (póliza), `id_vendedor` y `numero_recibo`.

- **Siniestros (`incidents`):**
  - Vinculado a `folio_poliza` (no ID).
  - Incluye datos del ajustador (`adjuster_id`) y del responsable (`responsible`).
  - **Pipeline de Estados (Nuevo Diseño):** El flujo actual es insuficiente. Se requiere un pipeline granular para monitoreo de tiempos y SLA:
    1.  **Recepción/Validación:** Llamada entra, se valida vigencia, pagos y datos de seguridad (placas, nombre).
    2.  **Asignación:** Se asigna ajustador/proveedor. Se notifica al grupo de Telegram.
    3.  **En Camino:** Ajustador va en ruta.
    4.  **En Sitio (Contacto):** Ajustador llega, toma fotos, versión inicial.
    5.  **Dictamen:** Se determina responsabilidad (Causante, Afectado, Compartida (2), No Procede).
    6.  **Ajuste/Documentación:** Generación de pases médicos/taller, convenios, deslinde.
    7.  **Revisión Administrativa (Cierre):** Ajustador entrega expediente físico a Óscar para auditoría y cierre final.
  - **Cancelación/Rechazo:** Puede ocurrir en cualquier punto (Arreglo entre partes, Cliente se va, No Procede por alcohol/licencia).

  **Sub-Flujos Post-Siniestro (Gastos):**
  - Si se derivan gastos (Taller/Hospital), inicia un nuevo ciclo de vida vinculado al siniestro:
    1.  **Emisión Pase:** Ajustador entrega pase (papel/digital).
    2.  **Presupuesto:** Proveedor envía costo estimado.
    3.  **Revisión (Violeta -> Óscar):** Gerencia revisa. Si se rechaza, cambia proveedor y repite.
    4.  **Autorización:** Óscar aprueba presupuesto.
    5.  **Atención/Reparación:** Paciente/Vehículo en proceso.
    6.  **Facturación y Pago:** Proveedor cobra, empresa paga.
    7.  **Cierre de Gasto.**
  - **Reglas de Cobertura:**
    - Si Cliente NO es Amplia y es Afectado (Tercero culpable): NO cubrimos daños materiales (Taller), pero SÍ Gastos Médicos (si aplica).
    - Si Cliente es Amplia y Afectado (Tercero fuga): Cubrimos todo.

- **Grúas (`tow_services`):**
  - **Doble Naturaleza:**
    1.  **Independiente (Asistencia Vial):** Falla mecánica, traslado por gusto. Se descuenta del saldo de la póliza (`servicios_grua_disponibles`).
    2.  **Derivada de Siniestro:** Si sale de un choque cubierto, **NO se descuenta del saldo**. Es parte de la cobertura del siniestro.
  - **Logística Avanzada (Futuro):**
    - Se usará **PostGIS** para geolocalización y ruteo inteligente.
    - Objetivo: Optimizar rutas de ajustadores y cobradores. Notificar clientes cercanos.
    - Se requieren zonas de cobertura definidas geográficamente.

- **Cobranza y Flujo de Dinero:**
  - **Transición Digital:** Migración de recibos de papel a App Móvil + Impresora Bluetooth.
  - **Candado de Recibos (Lógica de Negocio):**
    - Los cobradores tienen un **Límite de Recibos Asignados** (Slots).
    - Para liberar un slot y poder seguir cobrando, deben sincronizar/entregar el cobro realizado.
  - **Flujo Operativo (Campo -> Oficina):**
    1.  **Cobro en Sitio:** Cobrador recibe dinero, entrega recibo (físico/digital).
    2.  **Reporte Inmediato:** Envía foto/dato. Auxiliar captura en sistema como "Pago Temporal".
    3.  **Aprobación Gerencial (Elena):** Valida la captura.
    4.  **Liberación de Servicio:** Al aprobarse, el cliente aparece "Al Corriente" (puede pedir grúa/siniestro) y recibe notificación WhatsApp.
    5.  **Liquidación de Efectivo (Arqueo):** El dinero sigue en manos del cobrador. Debe depositar o entregar en oficina al llegar a un límite (ej. $10k) para "cerrar" el ciclo del dinero.
  - **Doble Estado del Pago:**
    - `status_cliente`: PAGADO (El cliente ya cumplió).
    - `status_tesoreria`: EN_TRANSITO / DEPOSITADO / ENTREGADO_OFICINA.
  - **Asignación Inteligente (Futuro):**
    - Algoritmo basado en: Ubicación (Zonas), Carga de Trabajo y **Productividad** (Recuperación vs Rezago).
    - Regla actual: Si trae mucho rezago, se le bloquea asignación nueva.

- **Pases Médicos y Taller:**
  - `medical_passes` y `workshop_passes` vinculan `incident_id` con `hospital_id` o `workshop_id`.
  - Manejan un flujo de "cotización aceptada" (`quote_accepted_amount`).

### Decisiones de Diseño (PostgreSQL)
- **Separación de Roles:** Dado que la unificación en `empleados` fue problemática, el nuevo diseño debe evitar una "tabla sábana". Se explorará un modelo de **Entidad Base (Usuarios)** + **Tablas de Rol (Extensión)** o tablas separadas si la lógica es muy divergente.
- **Vehículos:** Se propone extraer los vehículos a una tabla `vehicles` independiente, vinculada al cliente, para evitar repetición de datos en cada renovación de póliza.
- **Identificadores:** `folio` de póliza se mantiene como identificador principal para humanos (búsquedas), pero internamente se usarán IDs seriales/UUIDs para integridad referencial.
- **Estructura Geográfica:** Normalización de direcciones (Municipios, Colonias) es deseable para evitar texto libre propenso a errores en Siniestros y Grúas.

## Reglas de Negocio Clave
- **Comisiones de Ventas:** El vendedor cobra su comisión solo después de que el cliente realiza al menos el primer pago. Por ello, se les permite cobrar iniciales.
- **Cotizaciones (Snapshots):** Las cotizaciones tienen una validez de un mes.
- **Limitación por Peso:** Vehículos denominados "CAMIONETA_PESADA" (>2.1 toneladas) no son elegibles para Cobertura Amplia, solo Responsabilidad Civil (RC).
  - *Nota:* El límite de 2.1 ton proviene de una conversión de libras a kilos.
- **Planes de Cobertura:** Las coberturas de RC para unidades de tonelaje bajo se encuentran bajo el tipo de vehículo "CAMION" en los planes de cobertura.
- **Coberturas (`coverages`):** Define los precios y reglas. Campos clave: `vehicle_type`, `service_type` (PARTICULAR/COMERCIAL), `credit_price`, `cash_price`.

- **Metodología de Trabajo:** Utilizo una skill dedicada (`extractor-metodologia`) para procesar información. El flujo es: (1) Usuario da información, (2) Yo proceso y hago preguntas, (3) Se documenta todo en `EMPRESA_CONTEXTO.md` sin resumir mucho, (4) Solo cuando esté todo claro se genera el esquema de Postgres.
- **Seguridad de Datos:** Las credenciales de la base de datos de copia se manejan únicamente a través de scripts internos en el entorno seguro del workspace. Nunca se muestran en texto claro en los mensajes de chat ni se guardan en archivos públicos.

## Desafío Técnico Actual
- Existe una base de datos migrada desde Excel que carece de estructura relacional adecuada (datos redundantes, falta de normalización).
- El objetivo es realizar un "revamp" completo del sistema, comenzando por una reestructuración profunda de la base de datos en PostgreSQL.
