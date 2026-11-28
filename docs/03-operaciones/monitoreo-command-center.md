---
title: "Monitoreo y RPA Command Center"
description: "Guía operativa: observabilidad, heartbeat, control remoto y el controlador RPAMonitorNEWController."
category: "Guía"
c4Level: "Operación"
position: 2
tags: [operaciones, monitoreo, command-center, heartbeat]
---

# Monitoreo y RPA Command Center

## Monitoreo, logs, heartbeat y Command Center

### Fuentes de observabilidad

| Fuente | Alcance |
|---|---|
| UI de RPADroid | Estado, tareas, keep-alive, navegadores, settings y logs. |
| `RPAShellGlobalLogs.txt` | Eventos generales del Shell. |
| `RPADroidLogs_<fecha>.txt` | Detalle operativo horario. |
| `RPATasksLogs.txt` | Eventos por tarea. |
| `[IDSERVICE]_ObjectRequest.txt` | Objeto/request de una instancia. |
| Logs de resultado | Archivo asociado a RequestId y XML result. |
| Log4Net | Servicios y componentes. |
| Watchman | Excepciones y configuración. |
| Correo | Alertas con contexto y diagnóstico. |
| Monitor Room | Heartbeat, estado, acciones e históricos. |
| `CloseIEAndRestartRPAShell <fecha>.log` | Bitácora diaria del BAT de reinicio, con el resultado de cada ejecución y el estado de la sesión de Windows. |
| `RPASupervisor.log` | Decisiones del supervisor externo (versión 3.1.0.2). |

### Heartbeat y control remoto

```mermaid
sequenceDiagram
    participant Shell as RPADroid Shell
    participant Service as RPAService
    participant DB as Monitor Room DB
    participant CC as Command Center

    loop Cada RPA_MONITOR_ROOM_HEARTBEAT_INTERVAL
        Shell->>Service: InsertRPAMonitorRoomRPAShell
        Service->>DB: Guardar heartbeat/diagnóstico
    end
    loop Cada RPA_MONITOR_ROOM_ACTION_POLL_SECONDS
        Shell->>Service: Obtener acciones pendientes
        Service-->>Shell: Reiniciar/cancelar/log/captura/mensaje
        Shell->>Service: Marcar acción COMPLETED o WARNING
    end
    CC->>Service: Consultar shells, última acción y cola
    Service-->>CC: Estado actual
```

**Mecanismo del latido.** El latido lo envía un hilo de fondo del Shell, `RPADroid.RPAMonitorRoomRequestTask`, mientras el UDC `RPA_MONITOR_ROOM_ENABLE` esté activo. Desde la versión 3.1.0.1, el hilo usa dos relojes independientes:

- **Latido**, cada `RPA_MONITOR_ROOM_HEARTBEAT_INTERVAL` segundos (10 de forma predeterminada; el Shell limita el valor entre 5 s y la mitad de `RPA_MONITOR_ROOM_HEARTBEAT_TIMEOUT`). A través de la fachada WCF `RPAHeartBeat`, escribe el estado de la instancia en `RPA` con `RPA_INSERT` (método `InsertRPAStatusByName`, valor `RUNNING`) y registra el latido del Shell en `RPA_MONITOR_ROOM_RPASHELL` con `RPA_MONITOR_ROOM_RPASHELL_INSERT` (método `HeartBeatDroid`).
- **Búsqueda de acciones**, cada `RPA_MONITOR_ROOM_ACTION_POLL_SECONDS` segundos (5 de forma predeterminada), contados desde el inicio de cada búsqueda y sin esperar al siguiente latido. El Shell sigue informando que está activo aunque tenga un mensaje abierto en pantalla.

Durante el procesamiento de una solicitud, `UpdateProgressRPATask` se ejecuta además en cada actividad del workflow: refresca el estado de la instancia y verifica la cancelación cooperativa de la tarea. `RPAHeartBeat` es solo la fachada de cliente WCF; no tiene temporizador propio. Al cerrarse, el Shell registra un solo estado `STOPPED`.

**Atención de las acciones.** Cada acción se ejecuta una sola vez. Si el servicio no confirma una acción ya ejecutada, el Shell repite solo la confirmación, sin repetir la acción. Al superar los intentos del UDC `RPA_MONITOR_ROOM_ACTION_RETRY` (3 de forma predeterminada), la acción deja de ejecutarse, termina en `WARNING` y el motivo queda en la columna `EXTENDEDPROPERTY`. La tabla `RPA_MONITOR_ROOM_ACTIONS` guarda, con el reloj del servidor de base de datos, la hora en que el Shell atendió cada acción (`ATTENDEDDATE`) y la hora en que terminó (`COMPLETEDDATE`). El Shell registra en su log una línea por cada acción atendida, con su resultado, y los identificadores de acción mayores que 2 147 483 647 se manejan como `long`.

Acciones: `PREPARE_AND_RUN`, `RESTART`, `RESTART_MACHINE`, `KILL_SESSION`, `KILL_ALL_SESSIONS`, `CLOSE_RPA_DROID_SHELL`, envío de logs/captura y mensajes al escritorio.

**Implementación del Command Center.** La interfaz web del Command Center corresponde al controlador `RPAMonitorNEWController` (proyecto `Apptividad.OzonoStation.Web.UI`, carpeta `Controllers`) y sus vistas en `Views\RPAMonitorNEW`. El controlador consume el servicio a través del proxy `Apptividad.Ozono.RPAServiceProxy.RPA` —por ejemplo, `GetRPAMonitorRoomRPAShellResponse` para listar los Shells activos— y ofrece a los operadores las acciones `PREPARE_AND_RUN`, `RESTART`, `KILL_SESSION`, `KILL_ALL_SESSIONS`, `SEND_BY_EMAIL_LOGS` y `SEND_BY_EMAIL_SCREENSHOT`. Cada acción se registra en la tabla `RPA_MONITOR_ROOM_ACTIONS`, mientras que la lista de Shells y de servicios permitidos por usuario se obtiene de `RPA_MONITOR_ROOM_RPASHELL`.

**Tabla de RPADroid Shell.** Desde la versión 3.1.0.1:

- La columna *Última Acción* muestra la última acción de cada Shell e instancia en las últimas horas y su estado: pendiente (`PENDING`), completada (`COMPLETED`) o caducada (`EXPIRED`). La obtiene la operación `GetRPAMonitorRoomActionsLast` con el procedimiento `RPA_MONITOR_ROOM_ACTIONS_GET_LAST`, que solo lee datos.
- La tabla consulta las instancias en ejecución una sola vez por página, en lugar de una vez por fila, e informa al paginador el total real de Shells.
- Un Shell se marca detenido cuando su último latido supera `RPA_MONITOR_ROOM_HEARTBEAT_TIMEOUT` más el margen del UDC `RPA_MONITOR_ROOM_ACTION_EXTRA_MARGIN`. La lista desplegable (`RPA_MONITOR_ROOM_RPASHELL_GET`) y la tabla paginada aplican el mismo margen. Con la configuración entregada (30 s de tiempo límite, 5 s de margen y latido cada 10 s), un Shell detenido se marca como tal en menos de 40 segundos.
- El servicio lee los parámetros `INTERVALO_ULTIMA_CONSULTA` y `VALIDATE_SECONDS_TO_SHELL_RUN` de la fila privada de la aplicación, con una caché de 60 segundos.
- Si el registro de una acción falla, el controlador informa el error a la pantalla en lugar de informar éxito.
- El listado de versiones del Shell ya no transfiere el contenido de los instaladores; la descarga individual de cada versión lo sigue entregando.
- El Shell informa en los datos del equipo (`PCDetails`) las versiones de Microsoft Edge y de MSEdgeDriver.

**Los dos controladores de monitoreo.** Coexisten dos controladores: `RPAMonitorController` (anterior) y `RPAMonitorNEWController` (actual). Ambos obtienen el estado de las **instancias** desde la tabla `RPA` mediante la operación `GetRPARunning` (procedimiento `RPA_RUNNING_LIST_GET`): el anterior presenta una lista plana de droids (`GetRPAMonitorDroid`) y el actual, un detalle por instancia (`GetRPARunningListByRpaShell`). La diferencia es que el controlador actual añade una vista superior agrupada por **Shell**, alimentada por el **latido** (`GetMonitorRoomShell` → `RPA_MONITOR_ROOM_RPASHELL_GET_PAGINATION` sobre `RPA_MONITOR_ROOM_RPASHELL`); ambas vistas se cruzan por la clave `UserName - UserPc - RpaVersion`. El estado de la instancia (`RPA`) y el latido del Shell (`RPA_MONITOR_ROOM_RPASHELL`) son ciclos distintos aunque compartan valores como `RUNNING`/`STOPPED`.

### Trazabilidad mínima recomendada

- Timestamp con milisegundos.
- Ambiente y compañía.
- MachineName y usuario RPA.
- RPA, IdService, TaskId, RequestId y RowId.
- Workflow, estado y Activity.
- Acción, resultado y duración.
- UserMessage sanitizado.
- TechnicalMessage y stack trace.
- Estado de navegador, sitio y cola.
