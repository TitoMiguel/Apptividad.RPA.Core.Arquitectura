---
title: "Configuración UDC y Extended Properties"
description: "Referencia: familias de UDC por servicio, parámetros esenciales y globales, y los filtros ExtendedProperties/RpaRequestFilters."
category: "Referencia"
c4Level: "Code"
position: 3
tags: [referencia, udc, extended-properties]
---

# Configuración UDC y Extended Properties

## Configuración UDC

### Familias por servicio

| Familia | Visibilidad | Contenido |
|---|---|---|
| `[SERVICIO]_RPA_DEF` | Privada | Ejecución, workflow, navegador, URL, captcha, sesiones, reintentos y referencias. |
| `[SERVICIO]_RPA_RESPONSE` | Privada | Mapeo de datos: TargetId, SourceId y SourceType. |
| `[SERVICIO]_RPA_RESULTVALIDATION` | Pública/privada | XPath para reutilizar o clonar resultados. |
| `[SERVICIO]_RPA_TTY_CONFIG` | Pública/privada | Activación, request/response y tiempos. |
| `OZONO_RPA_SECURITY_CONFIG` | Pública/privada | Referencia de servicio, roles y seguridad. |
| `OZONO_RPA_CONFIG` | Global | Shell, Activities, monitor, logs, versiones, timeout y correo. |
| `COMMAND_CONFIGURATION` | Modelo/sentencia | Registro de `HTMLCommand` y correlativo. |
| `EXPIRATION` | Global/servicio | Vigencia para reutilizar resultados. |

### Parámetros esenciales de `[SERVICIO]_RPA_DEF`

| UDCID | Función | Riesgo |
|---|---|---|
| `ASSEMBLY_CLASS_NAME` | Clase y ensamblado raíz. | No se puede crear el robot. |
| `ID_SERVICE` | Identificador funcional y de cola. | Enrutamiento incorrecto. |
| `URL` | Sitio objetivo. | Ambiente o endpoint incorrecto. |
| `CONTEXT_MODEL_TYPE` | Tipo de contexto/navegador. | Incompatibilidad con Activities. |
| `USE_EXTERNAL_BROWSER` | Navegador externo. | Comportamiento diferente. |
| `KEEP_ALIVE` | Sesión persistente. | Pérdida de sesión o consumo excesivo. |
| `MAX_SESSIONS` | Sesiones simultáneas. | Saturación o subutilización. |
| `MAX_RETRY_NUMBER` | Reintentos. | Bucles o poca resiliencia. |
| `RESTART_DELAY` | Espera entre ciclos. | Polling agresivo o latencia. |
| `TIMEOUT_TO_CLOSE_SESSION` | Expiración de sesión. | Sesiones caducadas o reinicios frecuentes. |
| `FOCUS_WEB_BROWSER` | Mantener navegador al frente. | Interferencia o fallo de UI Automation. |
| `CAPTCHA_ENABLED` | Presencia de captcha. | Bloqueo o consumo innecesario. |
| `CAPTCHA_AUTOMATIC` | Modo automático/manual. | Espera indefinida o uso no autorizado. |
| `CAPTCHA_RETRY` | Reintentos de captcha. | Bloqueos o costo excesivo. |
| `AUTOMATIC_WEB_CERTIFICATE` | Selección automática de certificado. | Selección errónea o intervención. |
| `URL_BASE` | URL con la que `ValidateWebSite.xaml` vuelve a cargar el sitio al reintentar. | Recarga en una página incorrecta. |
| `WAITING_SECONDS` | Validación del sitio después de cada evento, como un clic o la carga de una URL. Valor A: segundos de espera; valor B: habilita (`TRUE`, predeterminado) o deshabilita la validación; valor C: reintentos (1 de forma predeterminada; -1 no reintenta). | Esperas largas o errores del sitio que no se detectan. |
| `WEBSITE_SERVER_ERROR` | Expresión regular con los mensajes de error conocidos del sitio. | Errores no detectados o falsos positivos. |
| `WEBSITE_MESSAGE` | Frase con la que se antepone el mensaje que devolvió el sitio en el resultado del RPA. | Mensaje poco claro para el usuario. |
| `DISABLE_JAVASCRIPT_ALERT` | Script que se ejecuta en la página para neutralizar las alertas de JavaScript durante la validación. | Una alerta del sitio detiene la validación. |
| `COMPLETE_WHEN_NO_MATCH` | Opcional. Con `TRUE`, `ValidateWebSite.xaml` termina en cuanto el HTML no contiene ninguna expresión de error, sin esperar todo el tiempo configurado (`FALSE` si no existe). | Con `TRUE`, un error del sitio que aparece después de la primera lectura del HTML no se detecta en esa validación. |
| `UDC_CONFIG_XML_RESPONSE` | Mapeo de respuesta. | Resultado vacío/incompleto. |
| `UDC_CONFIG_RESULT_VALIDATION` | Validación de clonación. | Reutilización incorrecta. |

### Parámetros globales relevantes

| UDCID | Función |
|---|---|
| `WAIT_ACTIVITY_TIMEOUT_SECONDS` | Timeout base de Activities. |
| `RETRIES_BY_ACTIVITY` | Reintentos por Activity. |
| `CHECK_WEBSITE_STATUS` | Validación de sitio. |
| `SEND_EMAIL_ERROR_NOTIFICATION` | Alertas y destinatarios. |
| `SAVE_LOG_RESULT` | Persistencia/retención de log. |
| `RPA_SERVICE_DEBUG_ENABLE` | Trazas del servicio. |
| `RPA_MONITOR_ROOM_ENABLE` | Heartbeat y control remoto. |
| `RPA_MONITOR_ROOM_HEARTBEAT_TIMEOUT` | Tiempo, en segundos, después del cual un heartbeat se considera vencido (30 s si no está configurado). |
| `RPA_MONITOR_ROOM_HEARTBEAT_INTERVAL` | Segundos entre dos heartbeats del Shell (10 de forma predeterminada; entre 5 y la mitad de `RPA_MONITOR_ROOM_HEARTBEAT_TIMEOUT`). Versión 3.1.0.1. |
| `RPA_MONITOR_ROOM_ACTION_EXTRA_MARGIN` | Margen, en segundos, sobre `RPA_MONITOR_ROOM_HEARTBEAT_TIMEOUT` para marcar detenido un Shell sin heartbeat (40 si el UDC falta o no es válido). Versión 3.1.0.1. |
| `RPA_MONITOR_ROOM_ACTION_POLL_SECONDS` | Segundos entre dos búsquedas de acciones del Command Center, independientes del heartbeat (5 de forma predeterminada). Versión 3.1.0.1. |
| `RPA_MONITOR_ROOM_ACTION_RETRY` | Intentos de una acción del Command Center; al superarlos, la acción termina en `WARNING` (3 de forma predeterminada). Versión 3.1.0.1. |
| `RPA_EMPTY_QUEUE_WAIT_MILLISECONDS` | Espera, en milisegundos, antes de volver a consultar la cola cuando no hay solicitudes; 0 conserva el comportamiento sin espera. Versión 3.1.0.1. |
| `RPA_MONITOR_ROOM_LOG` | Adjuntar log/XML al heartbeat. |
| `RPA_MONITOR_ROOM_REQUEST_QUEUE` | Limpieza de requests antiguos. |
| `RPA_MONITOR_ROOM_ACTION_EXPIRATION` | Expiración de acciones. |
| `RPA_SHELL_RUNTIME_PATH` | Ruta raíz del runtime. |
| `RPA_SHELL_VERSION_ENABLE` | Gestor de versiones. |
| `RPA_SHELL_VERSION_ALLOWED_EXTENSIONS` | Extensiones permitidas. |
| `RPA_SHELL_VERSION_UPLOAD_METHOD` | Método con el que el RPA Command Center envía los archivos de una versión del Shell: `COMPRESSION_DEFAULT` (predeterminado; comprime el servidor), `COMPRESSION_BROWSER` (comprime el navegador y envía un solo paquete) o `COMPRESSION_CHUNK` (reservado; hoy se envía como `COMPRESSION_DEFAULT`). |
| `RPA_SHELL_VERSION_UPDATE_METHOD` | Método con el que `Apptividad.Ozono.RPA.Updater` aplica una versión: `BATCH_SCRIPT` (predeterminado), `SHELL_STARTUP` o `STANDALONE_APPLIER`. Un valor ausente o no reconocido usa `BATCH_SCRIPT`. |
| `SCHEDULE_RESTART_BAT` | Reinicio programado. |
| `STOP_ACTIVITY_WHEN_TIMEOUT` | Control ante timeout. |
| `WAIT_SECONDS_TO_START_RPA_INSTANCE` | Espaciado al iniciar instancias. |
| `VALIDATE_SECONDS_TO_SHELL_RUN` | Ventana para determinar Shell activo. |
| `MAXIMO_RPA_ACTIVOS` | Máximo de RPA en ejecución; al alcanzarlo, el inicio de sesión desatendido termina con el código 12. |
| `SKIP_CLOSE_JAVASCRIPT_ALERT` | Omite el cierre automático de alertas y ventanas emergentes de JavaScript solo en las activities web de solo lectura, cuando `CLOSE_JAVASCRIPT_ALERT` está habilitado. Admite un valor por servicio (`[SERVICIO]_RPA_DEF`) que tiene prioridad sobre el general; `FALSE` de forma predeterminada. |
| `EDGE_DRIVER_PAGE_LOAD_STRATEGY` | Estrategia de carga de página de EdgeDriver: `Normal`, `Eager` o `None`. Vacío conserva el predeterminado de Selenium (`Normal`). |
| `EDGE_DRIVER_PAGE_LOAD_TIMEOUT_SECONDS` | Tiempo límite explícito de carga de página de EdgeDriver, en segundos; 0 conserva el predeterminado del driver. |
| `EDGE_DRIVER_SCRIPT_TIMEOUT_SECONDS` | Tiempo límite explícito de los scripts asincrónicos de EdgeDriver, en segundos; 0 conserva el predeterminado del driver. |
| `EDGE_ALERT_AUTO_CLOSE_SECONDS` | Segundos que permanece visible la alerta de una falla al abrir Edge; 0 omite la alerta (de 5 a 600; 60 de forma predeterminada). Versión 3.1.0.2. |

### Parámetros de recuperación, supervisión y sesión

Estos parámetros de `OZONO_RPA_CONFIG` usan varios valores de la misma fila. Están desactivados de forma predeterminada y el Shell los lee al iniciar sesión; un valor fuera de rango se reemplaza por el predeterminado y se registra. Están disponibles desde la versión 3.1.0.2.

**`SHELL_REBOOT_AFTER_CANCELLATION`.** Recupera una instancia KeepAlive que el sistema canceló por una causa recuperable.

| Valor | Función | Rango y valor predeterminado |
|---|---|---|
| A | Habilita la función. | `FALSE` |
| B | Espera antes de la primera recuperación, en segundos. | 5 a 600; 30 |
| C | Espera máxima entre recuperaciones, en segundos. | Desde B hasta 3600; 300 |
| D | Factor de incremento de la espera. | 1 a 4; 2 |
| E | Recuperaciones permitidas por servicio en la ventana de control. | 1 a 20; 4 |
| F | Duración de la ventana de control, en minutos. | 10 a 1440; 60 |
| G | Servicios habilitados (`IdService` separados por punto y coma). | Vacío: no recupera ninguno |

**`SHELL_SUPERVISOR_ACTIVITY`.** Vigila el avance de las instancias KeepAlive e inicia el supervisor externo del Shell.

| Valor | Función | Rango y valor predeterminado |
|---|---|---|
| A | Habilita la función. | `FALSE` |
| B | Servicios supervisados (`IdService` separados por punto y coma). | Vacío: no supervisa ninguno |
| C | Intervalo de supervisión, en segundos. | 30 a 600; 60 |
| D | Minutos sin avances para considerar detenida una instancia. Debe superar el tiempo de espera de los servicios externos. | 5 a 120; 15 |
| E | Período de gracia al iniciar una instancia o cuando el servicio queda sin instancias, en minutos. | 1 a 60; 5 |
| F | Espera para que termine la cancelación de una instancia detenida antes de crear otra, en segundos. | 10 a 600; 60 |
| G | Reinicios permitidos por servicio en la ventana de control. | 1 a 20; 3 |
| H | Duración de la ventana de control, en minutos. | 10 a 1440; 60 |

**`KEEP_ACTIVE_WINDOWS_SESSION`.** Mantiene activa una sesión de Windows conectada mientras no se usa.

| Valor | Función | Valor predeterminado |
|---|---|---|
| A | Habilita la función. | `FALSE` |
| B | Intervalo, en milisegundos (mínimo 10000). El tiempo entre dos movimientos puede llegar al doble de este valor, por lo que debe ser menor que la mitad del tiempo de inactividad de la política. | 60000 |
| C | Habilita el registro de diagnóstico. | `FALSE` |

### ExtendedProperties

Permiten que una instancia tome únicamente las solicitudes compatibles. Los filtros se declaran bajo `ExtendedProperties/RpaRequestFilters` como filas `ROW`. Cada fila define un `Path` (una expresión XPath completa sobre `XMLREQUEST`), un `Operator` y un `Value`. El procedimiento de selección traduce `EQUALS` a `IN` y `NOT_EQUALS` a `NOT IN`. Cuando el `Value` contiene una lista separada por comas, se evalúa como conjunto.

Sin filtros adicionales, el criterio predeterminado es el servicio (`RPAIdService`). Una configuración adicional puede restringir por usuario, cédula, modelo u otros valores presentes en `ProcessIdentifiers` o `RPAQueryParameters`.

```xml
<ExtendedProperties>
  <RpaRequestFilters>
    <ROW Path="(/CQCommandParameterList/RPAParameters/RPAConfiguration/RPAIdService/node())[1]"
         Operator="EQUALS" Value="SERVICIO_RPA" />
    <ROW Path="(/CQCommandParameterList/RPAParameters/RPAQueryParameters/row/@USERID)[1]"
         Operator="EQUALS" Value="usuario.analista" />
  </RpaRequestFilters>
</ExtendedProperties>
```

Estos filtros viajan en la columna `EXTENDEDPROPERTIES` de la tabla `RPA` (por instancia) y también se reciben como parámetro del procedimiento de selección. La combinación de los filtros propios y los de las demás instancias en ejecución determina qué solicitud toma cada instancia.
