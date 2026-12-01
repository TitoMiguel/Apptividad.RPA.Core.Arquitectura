# Auditoría de la documentación del Core RPA

Informe de la actualización de la documentación oficial del Core RPA (`Apptividad.RPA.Core.Arquitectura`) con las funcionalidades de los proyectos MERCANTIL_Verificate, RPA_Command_Center, RPA_Versionador y DAVICR_Gestiones, y de la auditoría de los componentes y documentos involucrados.

| Campo | Contenido |
|---|---|
| Fecha de corte | 27-11-2026 |
| Repositorio documentado | `Apptividad.RPA.Core.Arquitectura` (rama de trabajo `github-pages`; el workflow publica el sitio con cada `push` a `master`) |
| Documento canónico | `Apptividad.Ozono\Apptividad.Ozono.RPA.UI\Apptividad.Ozono.RPA.Core.Arquitectura.md` y su copia `file/Apptividad.Ozono.RPA.Core.Arquitectura.md` |
| Código fuente contrastado | `Apptividad.Ozono`, rama `feature/Development/MERCANTIL-600`, que contiene todo `Development`; `Apptividad.CrediQuick\Apptividad.TimeToYes.RPAWorkFlows.Utils` |
| Base de datos contrastada | `Apptividad.DataBase\2_Ozono_RPA\Core` y `2_Ozono_RPA\Customer\DAVIVIENDA\Data`, rama `feature/Apptividad/javier.galdamez` |
| Estado | Actualización ejecutada y validada; las siete decisiones del usuario (P-01 a P-07) están aplicadas. Queda la confirmación de los cambios por parte del usuario (último apartado) |

## Dictamen

La documentación del sitio y el documento canónico describían el Core hasta la versión 3.0.3.x. No incluían ninguna de las 30 funcionalidades nuevas que aportan los cuatro proyectos fuente, ni los 10 workflows XAML core de `Apptividad.TimeToYes.RPAWorkFlows.Utils`. Además, cuatro afirmaciones vigentes habían quedado incorrectas: el mecanismo del latido, el ciclo de estados de las instancias, el número de operaciones WCF y la tarea programada de reinicio.

Las 30 funcionalidades y los 10 workflows quedaron integrados en las páginas existentes del sitio y en las secciones equivalentes del documento canónico y de su copia, sin crear páginas nuevas. Cada afirmación se contrastó con el código, los workflows XAML o los scripts de base de datos.

Las validaciones terminan sin errores: markdownlint en el sitio (0 errores) y en el documento canónico (0 errores, frente a 35 previos), enlaces internos (35 revisados, 0 rotos), construcción del sitio (correcta) y sintaxis de los diagramas Mermaid (40 válidos entre el sitio y el documento canónico).

## Objetivo y alcance

**Objetivo.** Incorporar a la documentación oficial las funcionalidades nuevas del Core RPA que provienen de los proyectos fuente, con su propósito, comportamiento, componentes, configuración y relación con la arquitectura, y auditar los componentes y documentos involucrados.

**Incluido.** Las páginas de `docs/`, el `README.md`, la configuración `docs/.vitepress/config.mjs`, el documento canónico y su copia en `file/`. Por decisión del usuario se incorporaron como fuentes RPA_Versionador y DAVICR_Gestiones (P-05) y se actualizó el documento canónico (P-01).

**Excluido.**

- Los UDC `DOWNLOAD_FILES*` del proyecto `BCR`, por indicación del usuario.
- Toda modificación de código fuente, workflows XAML, scripts de base de datos o configuración de clientes.

## Archivos y documentos revisados

| Ámbito | Archivos |
|---|---|
| Instrucciones aplicadas | `auditoria.md`, `co1.md`, `estilo-redaccion.md`, `informe-tecnico.md`, `nomenclatura-mnemonica.md`, `ozono.md`, `rpa-diagnostico.md`, `time-to-automate.md`, `tty-rpa.md` y `tv.md`, en `@claude\instrucciones` |
| Documentación oficial | Las 33 páginas de `docs/`, `docs/.vitepress/config.mjs`, `README.md`, `.markdownlint-cli2.jsonc`, `.lycheeignore`, `scripts/check-links.mjs`, `.github/workflows/rpa-arquitectura-pages.yml`, el documento canónico y su copia en `file/` |
| Fuente MERCANTIL_Verificate | `Reporte_Implementado.md`, `Reporte_Implementacion.md`, `Reporte_Tecnico.md` y `Reporte_Auditoria.md` |
| Fuente RPA_Command_Center | `Reporte_Implementado.md` y los respaldos SQL de `assistants\evidencias_sql` |
| Fuente RPA_Versionador | `Reporte_Tecnico.md` (secciones 1, 8.6, 8.7, 10 y 17) |
| Fuente DAVICR_Gestiones | `Reporte_Tecnico.md` (secciones 18.5, 22.1 a 22.5 y estado de los ajustes S-01 a S-09) |
| Código fuente (`Apptividad.Ozono`) | `ChangeLog.txt` del Shell; `Program.cs`, `RPADroid.cs`, `Models\LoginGlobalVariables.cs`, `Security\RPASecurityLogin.cs`, `Tasks\TaskManager.cs`, `Helpers\RPAActivityWatchdog.cs`, `Helpers\RPARecoveryCoordinator.cs` y `Helpers\RPAKeepActiveWindowsSession.cs` de `Apptividad.Ozono.RPA.UI`; `Program.cs` y `RPASupervisor.cs` de `Apptividad.Ozono.RPA.Supervisor`; `UpdateRPAShellVersion.cs` de `Apptividad.Ozono.RPA.Updater`; `RpaProcess.cs`, `BaseActivities\BaseWebActivity.cs`, `Utils\RPAInstanceWorker.cs`, `Utils\RPAHelperBrowserSelenium.cs`, `Utils\RPAHelperDOMElements.cs`, `Utils\RPAUtils.cs` y `Utils\RPAStrings.cs` de `Apptividad.Ozono.RPA`; las cinco activities web de solo lectura y `WaitUntilConditionActivity.cs`; `GetNextRPARequestActivity.cs`; `IRPAService.cs`; `RPAMonitorNEWController.cs` y `RPAMonitorNEWContentPartialView.cshtml`; los BAT y `TaskScheduler_RestartRPA.xml`; las pruebas `EdgeStartupRecoveryTest.cs` y `LoadUrlAndCertificateSelectionActivityTest.cs` |
| Workflows XAML core | Los 10 XAML de `Apptividad.CrediQuick\Apptividad.TimeToYes.RPAWorkFlows.Utils`, con detalle de `ValidateWebSite.xaml` y su historial de cambios |
| Base de datos | `Updates/2026/20261001_-_20261031_Sprint` (12 scripts), `Updates/2026/20261101_-_20261130_Sprint/010_UPDATE_SETTINGS_UDC_OZONO_RPA_CONFIG.sql`, `Data/010_INSERT_SETTINGS_UDCDETAIL_OZONO_RPA_CONFIG.sql`, los procedimientos `RPA_INSERT`, `RPA_MONITOR_ROOM_ACTIONS_GET_LAST` y `RPA_MONITOR_ROOM_RPASHELL_GET`, y los scripts `060_INSERT_SETTINGS_DAVI_WF_GESTIONES_RPA_DEF.sql` y `070_INSERT_SETTINGS_DAVI_WF_GESTIONES_ESTADOS_FINALES_RPA_DEF.sql` de DAVIVIENDA |

## Validación del insumo

El insumo es `Instrucciones para actualización de la documentación oficial de Apptividad RPA Core`. Sus inconsistencias se registran en este documento. Ninguna impidió ejecutar el trabajo.

| ID | Inconsistencia | Tratamiento |
|---|---|---|
| INS-01 | La sección 9 define `Auditoria.md` como informe de cierre de la actualización, y la segunda parte del insumo lo define como auditoría de componentes con siete categorías de hallazgos. Son dos propósitos para el mismo archivo. | Este documento cubre los dos: la primera parte informa la actualización y la sección «Hallazgos» aplica las siete categorías. |
| INS-02 | El insumo pide redactar con el comando TV1, que está diseñado para mensajes con tratamiento de «usted», apertura y cierre. La documentación oficial es una referencia técnica impersonal. | Se aplicaron los criterios de TV1 compatibles con una referencia (formalidad, claridad, sin redundancias) y se conservó el estilo impersonal de las páginas existentes, como exige la sección 4 del insumo. |
| INS-03 | El insumo pide revisar el «código fuente» de los proyectos fuente, pero esos proyectos solo contienen reportes y evidencias. El código está en `Apptividad.Ozono` y `Apptividad.CrediQuick`, y los scripts de base de datos en `Apptividad.DataBase`, que el insumo no menciona. Tampoco menciona RPA_Versionador ni DAVICR_Gestiones, que también aportan funcionalidades al Core. | Se usaron esos repositorios como fuente técnica; el usuario indicó el de base de datos, la ubicación de los XAML core y los dos proyectos fuente adicionales. |
| INS-04 | Las categorías de hallazgos se refieren a «documentación que no funcionen» o «que funcionen, pero no resuelvan la necesidad», una redacción que mezcla documentos y componentes. | Los hallazgos se clasificaron sobre los documentos y sobre los componentes documentados. |
| INS-05 | El insumo no menciona que el `README.md` declara como fuente canónica un documento del repositorio de código. | Se registró como hallazgo H-09; el usuario decidió actualizar ese documento y su copia (P-01, opción B). |

## Metodología y validaciones aplicadas

1. **Inventario de funcionalidades.** Se tomaron como referencia las secciones 3.1.0.1 y 3.1.0.2 del `ChangeLog.txt` del Shell, los resúmenes de los cuatro proyectos fuente y el historial de cambios de los XAML core.
2. **Contraste con el código, los workflows y la base de datos.** Cada funcionalidad se localizó en su clase, workflow, procedimiento o script, y se leyeron sus constantes, valores predeterminados, rangos y comentarios.
3. **Contraste entre ramas.** Se comparó `origin/Development` con la rama `feature/Development/MERCANTIL-600` para saber qué funcionalidades ya están integradas.
4. **Búsqueda de afirmaciones desactualizadas.** Se buscaron en el sitio y en el documento canónico las cifras, estados, nombres de UDC, BAT y tareas afectados por los cambios.
5. **Propagación al documento canónico.** Cada cambio del sitio se aplicó en la sección equivalente del documento canónico, ubicado por su texto original y su contexto (48 bloques). Después se convirtieron los enlaces propios del sitio en referencias a secciones y se numeraron los subtítulos nuevos según la convención del documento.
6. **Revisión adversarial de la redacción propia.** Se volvió a contrastar cada afirmación nueva con el código; se corrigieron las imprecisiones propias detectadas (H-16).
7. **Validaciones.** `npm run lint:md`, `npm run check:links`, `npm run docs:build`, markdownlint sobre el documento canónico y el análisis de cada diagrama Mermaid con la biblioteca del proyecto.
8. **Nomenclatura.** Se revisaron los nombres de carpetas, archivos y títulos según `nomenclatura-mnemonica.md`.

## Funcionalidades documentadas y su correspondencia con el código

Estado de integración: las funcionalidades de la versión 3.1.0.1 y las de RPA_Versionador y DAVICR_Gestiones están en `Development`. Las de la versión 3.1.0.2 están en la rama `feature/Development/MERCANTIL-600` y pendientes de integrarse en `Development` (Pull Request #297), salvo el motivo de cierre y `KEEP_ACTIVE_WINDOWS_SESSION`, que ya están integrados.

| Funcionalidad | Origen | Código o script que la sustenta | Documentación |
|---|---|---|---|
| Latido con intervalo propio (`RPA_MONITOR_ROOM_HEARTBEAT_INTERVAL`) | RPA_Command_Center (3.1.0.1) | `RPADroid.RPAMonitorRoomRequestTask`; `LoginGlobalVariables.HeartBeatInterval` | Monitoreo; Flujo end-to-end; Configuración UDC |
| Búsqueda de acciones independiente (`RPA_MONITOR_ROOM_ACTION_POLL_SECONDS`) | RPA_Command_Center (3.1.0.1) | `RPADroid.RPAMonitorRoomRequestTask` | Monitoreo; Configuración UDC |
| Intentos de una acción y estado `WARNING` (`RPA_MONITOR_ROOM_ACTION_RETRY`) | RPA_Command_Center (3.1.0.1) | `RPADroid.IsRpaMonitorRoomActionRetryLimitReached`; `RPA_MONITOR_ROOM_ACTIONS_UPDATESTATUS` | Monitoreo; Procedimientos; Configuración UDC; Runbook |
| Horas de atención y finalización (`ATTENDEDDATE`, `COMPLETEDDATE`) | RPA_Command_Center (3.1.0.1) | `020_dbo.RPA_MONITOR_ROOM_ACTIONS.Table.sql`; `RPA_MONITOR_ROOM_ACTIONS_GETBYSTATUS` | Monitoreo; Procedimientos |
| Columna *Última Acción* (`GetRPAMonitorRoomActionsLast`) | RPA_Command_Center (3.1.0.1) | `IRPAService.cs`; `RPA_MONITOR_ROOM_ACTIONS_GET_LAST` | Monitoreo; Operaciones WCF; Procedimientos; Contenedores |
| Margen de caducidad del latido (`RPA_MONITOR_ROOM_ACTION_EXTRA_MARGIN`) | RPA_Command_Center (3.1.0.1) | `RPA_MONITOR_ROOM_RPASHELL_GET` y `_GET_PAGINATION` | Monitoreo; Flujo end-to-end; Procedimientos; Configuración UDC |
| Estados finales sin reactivación | RPA_Command_Center (3.1.0.1) | `RPA_INSERT`, `RPA_RUNNING_LIST_GET`, `TRG_RPA` | Flujo end-to-end; Procedimientos |
| `BUSY` y `RUNNING` inmediatos y renovación del aviso | RPA_Command_Center (3.1.0.1) | `RPAUtils` (3.1.0.1); `RPAInstanceWorker` (3.1.0.2) | Flujo end-to-end; RPADroid Shell |
| Espera sin solicitudes (`RPA_EMPTY_QUEUE_WAIT_MILLISECONDS`) | RPA_Command_Center (3.1.0.1) | `GetNextRPARequestActivity` | Rendimiento; Configuración UDC |
| Tabla de Shells y listado de versiones con menos datos | RPA_Command_Center (3.1.0.1) | `RPA_SHELL_VERSION_GET_PAGINATION`; caché de `RpaProcess` (`RPA_CONFIG_UDC_CACHE_SECONDS`) | Monitoreo; Procedimientos |
| Error informado al registrar una acción, versiones de Edge en `PCDetails` y registro de cada acción | RPA_Command_Center (3.1.0.1) | `ChangeLog.txt`; `Reporte_Implementado.md` de RPA_Command_Center | Monitoreo |
| BAT de reinicio verificable y bitácora diaria | MERCANTIL_Verificate (3.1.0.2) | `@CloseIEAndRestartRPAShell.bat`; `TaskScheduler_RestartRPA.xml` | Despliegue; Runbook |
| Códigos de salida del Shell (10 a 14) | MERCANTIL_Verificate (3.1.0.2) | `Program.cs` | RPADroid Shell; Despliegue; Runbook |
| Fallas al abrir Edge: reintento, liberación, versiones y alerta | MERCANTIL_Verificate (3.1.0.2) | `RPAHelperBrowserSelenium`; `EdgeStartupRecoveryTest` | Automatización web; Errores; Configuración UDC |
| Certificado sin mensajes modales y búsqueda que siempre termina | MERCANTIL_Verificate (3.1.0.2) | `LoadUrlAndCertificateSelectionActivityTest` | Automatización web |
| Recuperación de instancias KeepAlive (`SHELL_REBOOT_AFTER_CANCELLATION`) | MERCANTIL_Verificate (3.1.0.2) | `TaskManager`; `RPARecoveryCoordinator` | RPADroid Shell; Errores; Configuración UDC |
| Vigilancia de actividad y supervisor externo (`SHELL_SUPERVISOR_ACTIVITY`) | MERCANTIL_Verificate (3.1.0.2) | `RPAActivityWatchdog`; `Apptividad.Ozono.RPA.Supervisor` | RPADroid Shell; Contenedores; Contexto; Errores; Configuración UDC |
| Estado de las instancias y cancelaciones (`RPAInstanceWorker`) | MERCANTIL_Verificate (3.1.0.2) | `RPAInstanceWorker` | RPADroid Shell; Flujo end-to-end |
| Detención, marca de mantenimiento y reanudación | MERCANTIL_Verificate (3.1.0.2) | `@CloseRPAShellAndIE.bat`, `@ResumeRPAShell.bat` | Despliegue; Runbook |
| Configuración de Internet Explorer separada | MERCANTIL_Verificate (3.1.0.2) | `@ConfigureInternetOptions.bat` | Despliegue |
| Tarea programada sin privilegios | MERCANTIL_Verificate (3.1.0.2) | `TaskScheduler_RestartRPA.xml` (`LeastPrivilege`, disparador de inicio de sesión) | Despliegue; Seguridad |
| Motivo de cierre y eventos de la sesión de Windows | MERCANTIL_Verificate (3.1.0.2) | `RPADroid.cs` (`CloseReason`, `SessionSwitch`) | RPADroid Shell |
| Sesión de Windows activa (`KEEP_ACTIVE_WINDOWS_SESSION`) | MERCANTIL_Verificate (3.1.0.2) | `RPAKeepActiveWindowsSession` | RPADroid Shell; Configuración UDC; Riesgos |
| Métodos de aplicación de una versión (`RPA_SHELL_VERSION_UPDATE_METHOD`) | RPA_Versionador | `UpdateRPAShellVersion.cs`; `RPAStrings.UPDATE_METHOD_*` | Despliegue; Configuración UDC |
| Métodos de publicación de una versión (`RPA_SHELL_VERSION_UPLOAD_METHOD`) | RPA_Versionador | `RPAMonitorNEWController.GetUploadMethodOrDefault`; `RPAMonitorNEWContentPartialView.cshtml` | Despliegue; Configuración UDC |
| Omisión del cierre de alertas en activities de solo lectura (`SKIP_CLOSE_JAVASCRIPT_ALERT`) | DAVICR_Gestiones | `BaseWebActivity.IsPopupCloseRequired` y cinco activities web; `RPASecurityLogin` | Automatización web; Configuración UDC |
| Estrategia y tiempos de carga de EdgeDriver (`EDGE_DRIVER_PAGE_LOAD_*`, `EDGE_DRIVER_SCRIPT_TIMEOUT_SECONDS`) | DAVICR_Gestiones | `RPAHelperBrowserSelenium.SetPageLoadStrategy` y `SetDriverTimeouts` | Automatización web; Configuración UDC |
| Intervalo de sondeo de `WaitWebBrowser` (`WebBrowser.WaitPollingMilliseconds`) | DAVICR_Gestiones | `RPAHelperDOMElements.GetWaitWebBrowserPollingMilliseconds` | Automatización web |
| Pausa entre ciclos de eventos (`WebBrowser.EventSessionMilliseconds`) | DAVICR_Gestiones | `RPAUtils.ApplicationDoEvents` | Automatización web |
| Validación del sitio con salida temprana y parámetros por RPA | DAVICR_Gestiones | `ValidateWebSite.xaml` (commits `c1d4500f`, `d554c804` y `f7b607bc`); `WaitUntilConditionActivity.InIsCompleteWhenNoMatchOPTIONAL`; scripts `060` y `070` de DAVIVIENDA | Automatización web; Configuración UDC |

## Cambios realizados por documento

| Documento | Cambios |
|---|---|
| `01-arquitectura/componentes/rpadroid-shell.md` | Responsabilidades nuevas; secciones de inicio de sesión desatendido y códigos de salida, estado de las instancias, recuperación automática, vigilancia y supervisor externo (con diagrama de secuencia), motivo de cierre y sesión de Windows activa. |
| `01-arquitectura/componentes/automatizacion-web.md` | Fallas al abrir Edge; carga de páginas y esperas; validación del sitio (`ValidateWebSite.xaml`); omisión del cierre de alertas en activities de solo lectura; validación del certificado sin mensajes modales. |
| `01-arquitectura/componentes/index.md` | Descripción del componente RPADroid Shell. |
| `01-arquitectura/contenedores.md` | Proyecto `Apptividad.Ozono.RPA.Supervisor`; 42 operaciones WCF; 10 operaciones de monitoreo; referencias a páginas en lugar de secciones inexistentes. |
| `01-arquitectura/contexto-sistema.md` | Tarea de reinicio y supervisor externo en el diagrama de contexto. |
| `01-arquitectura/flujo-end-to-end.md` | Intervalo del latido; `BUSY` inmediato; estados finales sin reactivación (diagrama corregido); caducidad con margen en las dos consultas. |
| `01-arquitectura/index.md` | Métricas (54 workflows XAML, 205 031 líneas XAML, 42 operaciones, 40 procedimientos); alcance. |
| `02-referencia/configuracion-udc.md` | UDC globales nuevos de monitoreo, cola, Edge, alertas y versiones; descripción de `RPA_MONITOR_ROOM_HEARTBEAT_TIMEOUT`; `MAXIMO_RPA_ACTIVOS`; parámetros de `[SERVICIO]_RPA_DEF` de la validación del sitio; sección de parámetros de recuperación, supervisión y sesión. |
| `02-referencia/workflows-xaml.md` | Los 10 workflows XAML core de `Apptividad.TimeToYes.RPAWorkFlows.Utils`. |
| `02-referencia/operaciones-wcf.md` | Operación `GetRPAMonitorRoomActionsLast`; total de 42. |
| `02-referencia/procedimientos-almacenados.md` | `RPA_MONITOR_ROOM_ACTIONS_GET_LAST`; propósito actualizado de siete procedimientos. |
| `03-operaciones/monitoreo-command-center.md` | Fuentes de observabilidad nuevas; diagrama con dos relojes; mecanismo del latido; atención de las acciones; tabla de RPADroid Shell. |
| `03-operaciones/errores-recuperacion.md` | Taxonomía actualizada; recuperación automática por capas. |
| `03-operaciones/despliegue-actualizacion.md` | Contenido del paquete; tarea `@RestartRPA`; versiones según el ChangeLog; métodos de aplicación y de publicación de versiones; sección de reinicio, detención y reanudación con los códigos del BAT. |
| `03-operaciones/runbook-soporte.md` | Cinco síntomas nuevos. |
| `03-operaciones/seguridad.md` | Tres controles nuevos. |
| `03-operaciones/riesgos-deuda-tecnica.md` | Tres riesgos nuevos. |
| `03-operaciones/rendimiento-escalabilidad.md` | Espera sin solicitudes e intervalos propios del latido y de las acciones. |
| `README.md` | Nombre del repositorio, estructura, disparadores reales del workflow, alcance real de la validación de CI y excepción de nomenclatura de los prefijos numéricos. |
| `docs/.vitepress/config.mjs` | Comentario de la URL base. |
| Documento canónico y copia de `file/` | Los mismos cambios en las secciones equivalentes; subtítulos nuevos numerados (10.6 a 10.11, 13.3, 13.4, 15.4, 20.4 y 22.4) y tres subtítulos renumerados (13.5, 13.6 y 15.5, con su referencia interna actualizada); fecha de revisión técnica; formato corregido (0 errores de markdownlint). La copia es idéntica al canónico, salvo los finales de línea. |
| Documento canónico y copia de `file/` (separación del control de la documentación) | Retiro del encabezado de la fecha de consolidación, la última revisión técnica y la base de la arquitectura; retiro de los límites de la evidencia, de la sección 2, de la subsección 28.2, de dos riesgos, dos mejoras y una oración de pruebas; nueve atribuciones de evidencia reescritas como hechos; sección 1 renombrada «Objetivo y alcance», sección 28 renombrada «Riesgos y deuda técnica» y secciones 3 a 28 renumeradas como 2 a 27. Todo lo retirado está en «Control de la documentación de arquitectura». |
| Sitio (separación del control de la documentación, P-07) | `01-arquitectura/index.md` sin «Límites de la evidencia» ni «Fuentes analizadas y nivel de evidencia»; `03-operaciones/riesgos-deuda-tecnica.md` sin «Hallazgos de consistencia», dos riesgos y dos mejoras; `02-referencia/trazabilidad-fuentes.md` eliminada y retirada de `config.mjs` y de `02-referencia/index.md`; cambios en otras 13 páginas, detallados en «Separación en el sitio (P-07, opción A)». El documento canónico y su copia reciben las ocho reformulaciones adicionales. |

## Hallazgos

Severidad según `informe-tecnico.md`. Estado: **Corregido** (resuelto con sustento verificable), **Decidido** (resuelto por decisión del usuario) u **Observación** (sin acción requerida).

| ID | Categoría | Severidad | Hallazgo | Evidencia | Acción | Estado |
|---|---|---|---|---|---|---|
| H-01 | Inconsistencia | Alto | La documentación no describía ninguna de las 30 funcionalidades nuevas de los cuatro proyectos fuente. | Búsqueda de sus UDC, clases y procedimientos en `docs/` y en el documento canónico: 0 coincidencias. | Documentarlas en las páginas y secciones existentes. | Corregido |
| H-02 | Inconsistencia | Medio | El latido se describía cada `HeartBeatTimeOut` segundos (mínimo 30 s) y con las acciones en el mismo ciclo. | `RPADroid.RPAMonitorRoomRequestTask` usa dos relojes: `HeartBeatInterval` (10 s) y `ActionPollSeconds` (5 s). | Corregir Monitoreo y Flujo end-to-end. | Corregido |
| H-03 | Inconsistencia | Medio | El ciclo de estados mostraba `STOPPED → RUNNING` y la caducidad del latido solo en la consulta paginada. | `RPA_INSERT` (cambio 07), `TRG_RPA` (cambio 03) y `RPA_MONITOR_ROOM_RPASHELL_GET` (cambios 04 y 05). | Corregir el diagrama y el texto. | Corregido |
| H-04 | Inconsistencia | Bajo | El contrato tenía 41 operaciones y `RpaProcess`, 39 procedimientos; faltaban `GetRPAMonitorRoomActionsLast` y `RPA_MONITOR_ROOM_ACTIONS_GET_LAST`. | `IRPAService.cs`: 42 `[OperationContract]`; `RpaProcess.cs` invoca el procedimiento nuevo. | Actualizar cifras y catálogos. | Corregido |
| H-05 | Inconsistencia | Bajo | Se afirmaba que no se puede asignar una versión al código y solo se mencionaban las versiones 3.0.3.8 y 3.0.3.6. | `ChangeLog.txt` registra las versiones hasta la 3.1.0.2. | Actualizar el texto de compatibilidad. | Corregido |
| H-06 | Inconsistencia | Bajo | Se describía como propuesta una tarea `RPA_RESTART` que no existe. | `TaskScheduler_RestartRPA.xml` define la tarea `@RestartRPA`. | Describir la tarea real. | Corregido |
| H-07 | Defecto | Bajo | Las referencias «ver sección 19» y «ver sección 22.2» del sitio apuntaban a la numeración del documento canónico, inexistente en el sitio. | `contenedores.md`. | Reemplazarlas por enlaces a las páginas del sitio; en el documento canónico se conservan como referencias a sus secciones. | Corregido |
| H-08 | Defecto | Bajo | El README indicaba un disparador por `RPA_Arquitectura/**` y una validación de enlaces externos con lychee en CI que el workflow no tiene; el comentario de `config.mjs` mostraba otra URL base. | `.github/workflows/rpa-arquitectura-pages.yml` solo filtra la rama `master` y no ejecuta lychee. | Ajustar el README y el comentario al comportamiento real. | Corregido |
| H-09 | Inconsistencia | Medio | El documento canónico y su copia no reflejaban el estado vigente del sitio. | Ninguno contenía las funcionalidades nuevas y ambos indicaban 41 operaciones. | P-01, opción B: actualizar los dos archivos. | Corregido |
| H-10 | Inconsistencia | Bajo | El script de noviembre entrega `RPA_MONITOR_ROOM_ACTION_EXTRA_MARGIN` en 40; el de octubre y `Data/010`, en 5. Con 40, un Shell detenido se marca en unos 70 s, no en menos de 40 s como indica el ChangeLog. Ningún cliente lo tiene en producción. | `Updates/.../20261101_-_20261130_Sprint/010_UPDATE_SETTINGS_UDC_OZONO_RPA_CONFIG.sql`. | P-02, opción A: entregar 5. El usuario ya cambió el valor en el script, sin confirmar todavía. | Decidido; aplicado por el usuario |
| H-11 | Inconsistencia | Bajo | En la rama `feature/Development/MERCANTIL-600`, el `ChangeLog.txt` resume las entradas de la versión 3.1.0.1 y omite nombres técnicos que están en `Development`. | `git diff origin/Development HEAD -- Apptividad.Ozono.RPA.UI/ChangeLog.txt`. | P-03, opción B: se acepta el resumen; la documentación oficial conserva el detalle. | Decidido |
| H-12 | Inconsistencia | Medio | La documentación describe funcionalidades de la versión 3.1.0.2 cuyo código aún no está integrado en `Development`. | Pull Request #297 abierto. | Cada funcionalidad indica su versión; si la revisión del Pull Request cambia el comportamiento, la documentación debe ajustarse. | Observación (riesgo residual) |
| H-13 | Inconsistencia | Bajo | Las carpetas `01-arquitectura`, `02-referencia` y `03-operaciones` y los ADR `0001` y `0002` usan prefijos numéricos de orden, que `nomenclatura-mnemonica.md` restringe. | Estructura de `docs/` y `config.mjs`. | P-04, opción A: se conservan y la excepción quedó registrada en las convenciones del README. | Corregido |
| H-14 | Inconsistencia | Medio | Seis UDC del Core de RPA_Versionador y DAVICR_Gestiones, y sus funcionalidades, no estaban documentados. | Script de noviembre; código de `Development`. | P-05, opción A: documentarlos contra el código. | Corregido |
| H-15 | Ineficacia | Informativo | `KEEP_ACTIVE_WINDOWS_SESSION` no evita que una política cierre una sesión desconectada, porque Windows rechaza la entrada simulada en ese estado. | Resumen de `RPAKeepActiveWindowsSession`. | Documentado como limitación en RPADroid Shell y Riesgos; la función está desactivada de forma predeterminada. | Observación |
| H-16 | Defecto | Bajo | La revisión adversarial detectó imprecisiones de la propia redacción: el aviso inmediato de `BUSY` se atribuía a `RPAInstanceWorker` desde la versión 3.1.0.1, cuando en esa versión está en `RPAUtils`; el supervisor externo se presentaba como ejecutor directo del BAT, cuando lo hace a través de la tarea programada; y la propagación copió al documento canónico enlaces que solo funcionan en el sitio. | `git grep RPA_STATUS_BUSY origin/Development` y `HEAD`; `RPASupervisor.TriggerRestart`; búsqueda de `](/0` en el documento canónico. | Corregir las páginas y convertir los ocho enlaces en referencias a secciones. | Corregido |
| H-17 | Complejidad excesiva | Informativo | La recuperación y la supervisión suman dos UDC con quince valores, dos niveles de vigilancia y un proceso externo. | `SHELL_REBOOT_AFTER_CANCELLATION` (A a G) y `SHELL_SUPERVISOR_ACTIVITY` (A a H). | La complejidad está acotada: ambas funciones vienen desactivadas, cada valor tiene un rango y un predeterminado, y la documentación los explica por capas. | Observación |
| H-18 | Inconsistencia | Medio | El inventario de workflows solo cubría los 44 XAML de los robots; omitía los 10 XAML core de `Apptividad.TimeToYes.RPAWorkFlows.Utils`, y `ConfigWebBrowserEdge`, `LoadUrlBase` y `ValidateWebSite` no aparecían en el inventario. | `workflows-xaml.md` frente a la carpeta `Apptividad.TimeToYes.RPAWorkFlows.Utils`. | Agregar las 10 filas con datos extraídos de cada XAML y actualizar las métricas. | Corregido |
| H-19 | Defecto | Bajo | El documento canónico tenía 35 errores de formato Markdown (líneas en blanco alrededor de títulos y bloques de código, salto de línea final y un subtítulo en negrita). | markdownlint con la configuración del repositorio. | Corregir el formato sin cambiar el contenido. | Corregido |
| H-20 | Inconsistencia | Informativo | El reporte de DAVICR_Gestiones atribuye la salida temprana (S-03) a la actividad de validación por expresión regular, pero el argumento `InIsCompleteWhenNoMatchOPTIONAL` pertenece a `WaitUntilConditionActivity`, y `ValidateWebSite.xaml` lo usa en sus dos pasos `WaitUntilCondition`. | `WaitUntilConditionActivity.cs` y `ValidateWebSite.xaml`. | La documentación sigue el código. | Observación |
| H-21 | Inconsistencia | Bajo | Al cambiar el valor a 5, la descripción del UDC en el script de noviembre pasó a decir que un valor ausente, vacío, no numérico o negativo «usa 5». Los dos procedimientos que leen el UDC usan 40 en ese caso, y `Data/010` y el script de octubre dicen «usa 40». El cambio tampoco agrega su línea al historial de cambios del script. | `Updates/2026/20261101_-_20261130_Sprint/010_UPDATE_SETTINGS_UDC_OZONO_RPA_CONFIG.sql` (sin confirmar); `RPA_MONITOR_ROOM_RPASHELL_GET` y `_GET_PAGINATION` (`@vEXTRA_MARGIN = 40`). | P-06, opción A: la descripción vuelve a decir «usa 40», igual que los procedimientos, `Data/010` y el script de octubre, y el historial del script agrega la línea 05 (27-11-2026). | Decidido; aplicado sin confirmar |
| H-22 | Inconsistencia | Medio | El documento canónico y su copia mezclaban la descripción técnica vigente con el control de la propia documentación: fechas de consolidación y revisión, base y límites de la evidencia, la sección 2 de fuentes y nivel de evidencia, hallazgos de consistencia, vacíos documentales y atribuciones como «(confirmada)» o «El changelog indica». Además, el riesgo «no hay csproj» contradecía la sección de inventario, que describe los `.csproj` del código fuente. | Secciones 1, 2, 25.2 y 28 y encabezado del documento canónico anterior. | Retirar ese contenido de los dos archivos, trasladarlo íntegro a la sección «Control de la documentación de arquitectura» de este informe y renumerar las secciones. | Corregido |
| H-23 | Inconsistencia | Medio | El sitio repetía el control de la documentación que se retiró del documento canónico, tenía una página propia sobre niveles de evidencia (`trazabilidad-fuentes.md`) y mantenía expresiones como «observados», «(confirmada)», «verificado contra el código» o «El changelog confirma». Ocho de esas expresiones seguían también en el documento canónico. | Páginas listadas en «Separación en el sitio (P-07, opción A)». | P-07, opción A: retirar ese contenido del sitio, eliminar la página, reformular las expresiones en el sitio y en el canónico, y trasladar todo a este informe. | Corregido |

En las categorías de inoperancia, impracticabilidad y elementos meramente decorativos no se identificaron hallazgos: los documentos actualizados se compilan y enlazan correctamente, y cada sección nueva describe un comportamiento comprobado en el código.

## Evidencias de validación

| Validación | Resultado |
|---|---|
| `npm run lint:md` | 33 archivos (32 páginas del sitio y `README.md`); 0 errores. markdownlint sobre `Auditoria.md`: 0 errores. |
| markdownlint del documento canónico | 0 errores (35 antes de la corrección de formato). |
| `npm run check:links` | 35 enlaces internos revisados; 0 rotos (uno menos que antes de eliminar `trazabilidad-fuentes.md`). |
| `npm run docs:build` | Construcción correcta. |
| Sintaxis Mermaid | 40 diagramas válidos y 0 con error (22 del sitio y 18 del documento canónico), analizados con `mermaid.parse` de la versión instalada en el proyecto. |
| Copia del documento canónico | Idéntica al original, salvo los finales de línea. |
| Afirmaciones desactualizadas | Ninguna mención restante de 41 operaciones, 39 procedimientos, latido con mínimo de 30 s, tarea `RPA_RESTART`, 44 workflows ni 190 740 líneas XAML. |
| Nombres canónicos | Se conservó «RPADroid Shell», el nombre que usa la documentación, en todas las secciones nuevas. |

## Validaciones que no pudieron ejecutarse

| Validación | Motivo | Cómo completarla |
|---|---|---|
| Revisión visual de los diagramas dibujados en el navegador | Microsoft Edge sin interfaz no produjo salida en el equipo de trabajo. | Abrir `npm run docs:dev` y revisar las páginas de RPADroid Shell, Contexto del sistema, Flujo end-to-end y Monitoreo. |
| Enlaces externos | El CI no ejecuta lychee y no se ejecutó de forma local. | Ejecutar lychee con `.lycheeignore`, si se decide incorporarlo. |
| Comportamiento de la versión 3.1.0.2 en el código integrado | El Pull Request #297 sigue abierto. | Revisar la documentación cuando se integre el Pull Request. |

## Nivel de certeza de la información

- **Comprobada en el código, los workflows o la base de datos:** todos los valores predeterminados, rangos, códigos de salida, nombres de clases, workflows, procedimientos, columnas, operaciones, parámetros y archivos que se incorporaron.
- **Documentada en las fuentes y contrastada con el ChangeLog:** el informe de error al registrar una acción, las versiones de Edge en `PCDetails` y el registro de cada acción en el log del Shell.
- **Inferencia justificada:** el uso de `@ConfigureInternetOptions.bat` solo donde algún RPA usa Internet Explorer, que se deduce de que solo configura Opciones de Internet.
- **Pendiente de validación:** el comportamiento de la versión 3.1.0.2 después de integrar el Pull Request #297.

## Control de la documentación de arquitectura

Esta sección reúne el control de versiones y el seguimiento de los cambios de la documentación oficial del Core RPA. Por decisión del usuario del 27-11-2026, el documento canónico y su copia de `file/` conservan solo la descripción técnica y funcional vigente; los registros de esta sección se retiraron de ellos y se trasladaron aquí sin cambiar su texto.

### Historial de versiones del documento canónico

Datos tomados de `git log` del documento en cada repositorio.

| Fecha | Repositorio | Commit | Cambio |
|---|---|---|---|
| 30-06-2026 | `Apptividad.Ozono` | `9aa7fdb23` | Consolidación del documento (ticket DESK-4495, versión 3.0.3.9 del Core RPA). |
| 14-09-2026 | `Apptividad.Ozono` | `da9b6f8cc` | Actualización de la documentación de arquitectura (revisión técnica del 14 de septiembre de 2026). |
| 15-09-2026 | `Apptividad.RPA.Core.Arquitectura` | `eab3ddb` | Sitio VitePress generado a partir del documento canónico y copia en `file/`. |
| 17-09-2026 | `Apptividad.Ozono` y `Apptividad.RPA.Core.Arquitectura` | `5fe3fc51a` y `47cdda9` | Ciclos de estados de las tablas `RPA`, `RPA_MONITOR_ROOM_RPASHELL`, `RPA_REQUEST` y `RPA_TO_PROCESS`. |
| 02-10-2026 | `Apptividad.Ozono` | `b779bef54` | Cambios del ticket FIX-193 (RPA Command Center). |
| 27-11-2026 | `Apptividad.RPA.Core.Arquitectura` | `952b78e` | Tipo de actualización del heartbeat hacia el RPA Command Center. |
| 27-11-2026 | Ambos | Sin confirmar | Actualización descrita en este informe (versiones 3.1.0.1 y 3.1.0.2, RPA_Versionador, DAVICR_Gestiones y XAML core) y separación del control de la documentación. |

### Metadatos retirados del encabezado

Texto que el encabezado del documento canónico tenía hasta el 27-11-2026:

```text
- **Fecha de consolidación:** 30 de junio de 2026
- **Última revisión técnica:** 27 de noviembre de 2026
- **Base de la arquitectura:** la capa de persistencia y la selección de trabajo corresponden al esquema (DDL) de las tablas y a los procedimientos almacenados. El flujo integral opera de extremo a extremo, como ilustra una solicitud de análisis atendida por el RPA `CIC_AUTORIZACIONES` con resultado exitoso.
```

La «Última revisión técnica» decía «14 de septiembre de 2026» antes de esta actualización.

### Base y nivel de evidencia de la consolidación

Contenido retirado de la sección 1 «Objetivo, alcance y límites», que pasó a llamarse «Objetivo y alcance»:

```text
Límites de la evidencia:
- La estructura de proyectos, el DDL de las tablas y el código de los procedimientos almacenados constituyen la base confirmada de esta arquitectura.
- Algunas versiones exactas de paquetes y ciertas opciones de compilación no se documentan en este archivo por no ser relevantes para la arquitectura.
- El proyecto de pruebas (`TestingActivities`) no forma parte del alcance revisado, por lo que la cobertura de pruebas no se verificó.
- Existen referencias históricas a Internet Explorer y a componentes Droid legados; el código vigente utiliza principalmente Edge/Selenium y RPADroid Shell.
- Las afirmaciones calificadas como **inferencia** se derivan del código y de la combinación de fuentes, no de un contrato formal completo.
```

#### Sección 2 «Fuentes analizadas y nivel de evidencia» (retirada completa)

| Nivel | Significado | Aplicación |
|---|---|---|
| **Confirmado por código** | Existe implementación observable en el código base. | Clases, métodos, argumentos, estados, llamadas, procedimientos y dependencias. |
| **Confirmado por documentación técnica** | Está descrito en la documentación técnica de la plataforma. | Requisitos, instalación, operación, convenciones y procesos. |
| **Inferencia técnica controlada** | Se deduce de nombres, llamadas y flujo. | Propósito de entidades no incluidas, hosting y clasificación arquitectónica. |

Resumen cuantitativo del código base:

| Métrica | Valor |
|---|---:|
| Archivos C# analizados | 180 |
| Líneas C# aproximadas | 50,143 |
| Workflows XAML analizados | 54 |
| Líneas XAML aproximadas | 205,031 |
| WebActivities encontradas | 31 |
| UtilsActivities encontradas | 37 |
| Operaciones del contrato WCF interno | 42 |
| Procedimientos almacenados invocados desde `RpaProcess` | 40 |

La estructura de las tablas `RPA_REQUEST`, `RPA_RESULT`, `RPA_TO_PROCESS`, `RPA_PROCESSING` y `RPA` corresponde al esquema (DDL) de la base de datos. La lógica de selección de trabajo se implementa en los procedimientos `RPA_TO_PROCESS_GET` y `RPA_TO_PROCESS_GET_ASYNC`.

### Hallazgos y limitaciones de la consolidación

#### Subsección 28.2 «Hallazgos de consistencia» (retirada completa)

- El código contiene 31 WebActivities y 37 UtilsActivities.
- `EnqueueProvisioningCaptchaActivity.cs` está en WebActivities, pero declara namespace UtilsActivities.
- Dos archivos poseen un espacio antes de `.cs`, afectando convenciones/tooling.
- Conviven nombres históricos de navegador e implementación Selenium Edge.
- El mecanismo de timeout de `BaseActivity.ExecuteActivityWithTask` debe revisarse porque llamadas de espera aparecen comentadas.

Elementos retirados de la subsección «Riesgos técnicos» (hoy 27.1) y de «Mejoras arquitectónicas recomendadas» (hoy 27.2), porque describen las fuentes que tuvo la consolidación y no el sistema:

```text
- **Paquetes sin metadatos de build:** no hay csproj, lockfiles ni SBOM.
- **Cobertura no verificable:** TestingActivities no incluidos.
- Arquitectura versionada junto al código y catálogo automático de assemblies/XAML.
- Incluir `.sln`, `.csproj`, versiones, SBOM y hashes.
```

Oración retirada de la subsección «Pruebas» (hoy 24.2):

```text
El proyecto de pruebas no fue incluido, por lo que no se verificó cobertura ni ejecución.
```

La afirmación «no hay csproj» describía los paquetes usados en la consolidación del 30-06-2026. El código fuente actual incluye los archivos `.csproj`, como indica la sección 4 del documento canónico (H-22).

### Atribuciones de evidencia retiradas del texto técnico

El documento canónico conserva cada hecho técnico, sin la fuente o el grado de confirmación con que se escribió.

| Ubicación actual | Texto anterior | Texto actual |
|---|---|---|
| 4 (inventario) | con límites claros por namespace, verificados directamente en los archivos `.csproj` del código fuente. | con límites claros por namespace, definidos en sus archivos `.csproj`. |
| 4 (bibliotecas especializadas) | Para las demás **no se evidencia participación** en los workflows de robots revisados; se consideran | Las demás no aparecen referenciadas en los workflows de los robots; se consideran |
| 5.3.2 | - **Valores persistidos observados:** | - **Valores persistidos:** |
| 5.3.2 | - **Caducidad automática (confirmada):** | - **Caducidad automática:** |
| 10.3 | Las transiciones anteriores están confirmadas contra la implementación (por ejemplo, `ConsultaCCSS_SM\Main.xaml`) y contra el documento de diseño de robots. | Las transiciones anteriores corresponden a la implementación de los robots con máquina de estados (por ejemplo, `ConsultaCCSS_SM\Main.xaml`). |
| 12.1 | Columna «Evidencia» | Columna «Componentes» |
| 12.2 | El changelog confirma actualización automática de EdgeDriver y una fuente alternativa administrada. | El RPADroid Shell actualiza EdgeDriver de forma automática y dispone de una fuente alternativa administrada. |
| 17.3 | El changelog indica validación de cifrado de `RPA_WEBCERTIFICATE_PIN`: texto plano genera alerta, cifrado permite inicio y ausencia se trata como opcional. | El RPADroid Shell valida el cifrado de `RPA_WEBCERTIFICATE_PIN`: el texto plano genera una alerta, el valor cifrado permite el inicio y la ausencia del valor se trata como opcional. |
| 19.3 | El changelog también contempla notificaciones de recuperación. | El RPADroid Shell también envía notificaciones de recuperación. |

### Reformulaciones adicionales del documento canónico (P-07)

Al aplicar la separación en el sitio se encontraron en el documento canónico otras ocho expresiones que atribuían el contenido a lo observado o verificado durante el análisis. Se reformularon en el canónico y en su copia, con el mismo texto que en el sitio.

| Archivo | Texto anterior | Texto actual |
|---|---|---|
| `Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md` | Principios arquitectónicos observados | Principios arquitectónicos |
| `Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md` | Los siguientes están presentes en la solución y fueron verificados en el código: | Los siguientes forman parte de la solución: |
| `Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md` | - **Valores de `STATUS_ROW` observados:** | - **Valores de `STATUS_ROW`:** |
| `Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md` | - **Valores observados:** `WAITING_TO_PROCESS` y `PROCESSING`. En una base se observaron filas `COMPLETE` retenidas en la cola (política de purga distinta) y, en otras, filas atascadas en `PROCESSING` sin instancia activa que las drene. Son anomalías operativas, no estados adicionales del ciclo. | - **Valores:** `WAITING_TO_PROCESS` y `PROCESSING`. Las filas `COMPLETE` retenidas en la cola por la política de purga de cada base y las filas atascadas en `PROCESSING` sin una instancia activa que las drene son anomalías operativas, no estados adicionales del ciclo. |
| `Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md` | \| Objeto \| Papel \| Datos observados \| | \| Objeto \| Papel \| Datos principales \| |
| `Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md` | Acciones observadas: `PREPARE_AND_RUN` | Acciones: `PREPARE_AND_RUN` |
| `Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md` | Controles observados | Controles de seguridad |
| `Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md` | Librerías de terceros observadas | Librerías de terceros |

### Separación en el sitio (P-07, opción A)

Decisión del usuario del 27-11-2026: el sitio aplica la misma separación que el documento canónico. Se conservan los ADR, cuyo apartado «Evidencia» forma parte del formato de registro de decisiones.

Bloques retirados del sitio cuyo texto es idéntico al retirado del documento canónico y que, por eso, no se repiten aquí (comprobado por comparación exacta):

- «Límites de la evidencia» y la sección «Fuentes analizadas y nivel de evidencia», con sus tablas, de `docs/01-arquitectura/index.md`; la sección «Objetivo, alcance y límites» pasa a llamarse «Objetivo y alcance».
- «Hallazgos de consistencia», los riesgos «Paquetes sin metadatos de build» y «Cobertura no verificable» y las mejoras «Arquitectura versionada junto al código…» e «Incluir `.sln`, `.csproj`…», de `docs/03-operaciones/riesgos-deuda-tecnica.md`.

Página `docs/02-referencia/trazabilidad-fuentes.md`, eliminada del sitio y retirada de la navegación de `docs/.vitepress/config.mjs` y del índice `docs/02-referencia/index.md`. Su texto completo era:

````markdown
---
title: "Trazabilidad de la evidencia"
description: "Referencia: cómo se relaciona cada afirmación de la documentación con su nivel de evidencia dentro del propio sistema."
category: "Referencia"
c4Level: "Code"
position: 8
tags: [referencia, trazabilidad, evidencia]
---

# Trazabilidad de la evidencia

Esta documentación es autocontenida: cada afirmación se sostiene en artefactos del propio sistema —código, procedimientos almacenados, esquema de base de datos (DDL) y registros de operación—, no en materiales externos de elaboración.

## Niveles de evidencia

Para leer la documentación con el nivel de certeza adecuado, las afirmaciones se clasifican en tres niveles.

| Nivel | Significado | Cómo verificarlo |
|---|---|---|
| **Confirmado por código** | Existe una implementación observable en el código base. | Clases, métodos, argumentos, contratos WCF, llamadas a procedimientos almacenados y dependencias entre proyectos. |
| **Confirmado por estructura de datos** | La estructura o el comportamiento se define en el esquema (DDL) o en el procedimiento almacenado. | Columnas y claves de las tablas; cuerpo de los procedimientos; registros reales de operación. |
| **Inferencia técnica controlada** | Se deduce de nombres, llamadas y flujo, sin una definición explícita única. | Se identifica como inferencia y se acompaña de la señal que la respalda. |

## Cómo se rastrea una afirmación

- **Componentes y responsabilidades:** se rastrean hasta el proyecto y la clase que los implementan.
- **Flujos e integraciones:** se rastrean hasta el método, el contrato WCF o el workflow que los realiza.
- **Persistencia y estados:** se rastrean hasta la tabla, el procedimiento almacenado o el trigger que los define, y hasta los valores presentes en operación.
- **Configuración dinámica:** se rastrea hasta el UDC correspondiente.

## Distinción de niveles de madurez

La documentación mantiene explícita la diferencia entre lo **documentado**, lo **diseñado**, lo **implementado** y lo **observado en operación**. Cuando una relación no puede demostrarse con estas fuentes, se identifica de forma explícita como no determinada, en lugar de presentarla como un hecho.
````

Cambios en las demás páginas del sitio:

| Archivo | Texto anterior | Texto actual |
|---|---|---|
| `docs/01-arquitectura/contexto-sistema.md` | Principios arquitectónicos observados | Principios arquitectónicos |
| `docs/01-arquitectura/contexto-sistema.md` | Librerías de terceros observadas | Librerías de terceros |
| `docs/01-arquitectura/contenedores.md` | Los siguientes están presentes en la solución y fueron verificados en el código: | Los siguientes forman parte de la solución: |
| `docs/01-arquitectura/flujo-end-to-end.md` | - **Valores de `STATUS_ROW` observados:** | - **Valores de `STATUS_ROW`:** |
| `docs/01-arquitectura/flujo-end-to-end.md` | - **Valores observados:** `WAITING_TO_PROCESS` y `PROCESSING`. En una base se observaron filas `COMPLETE` retenidas en la cola (política de purga distinta) y, en otras, filas atascadas en `PROCESSING` sin instancia activa que las drene. Son anomalías operativas, no estados adicionales del ciclo. | - **Valores:** `WAITING_TO_PROCESS` y `PROCESSING`. Las filas `COMPLETE` retenidas en la cola por la política de purga de cada base y las filas atascadas en `PROCESSING` sin una instancia activa que las drene son anomalías operativas, no estados adicionales del ciclo. |
| `docs/02-referencia/persistencia-cola.md` | \| Objeto \| Papel \| Datos observados \| | \| Objeto \| Papel \| Datos principales \| |
| `docs/03-operaciones/monitoreo-command-center.md` | Acciones observadas: `PREPARE_AND_RUN` | Acciones: `PREPARE_AND_RUN` |
| `docs/03-operaciones/seguridad.md` | Controles observados | Controles de seguridad |
| `docs/01-arquitectura/contenedores.md` | con límites claros por namespace, verificados directamente en los archivos `.csproj` del código fuente. | con límites claros por namespace, definidos en sus archivos `.csproj`. |
| `docs/01-arquitectura/contenedores.md` | Para las demás **no se evidencia participación** en los workflows de robots revisados; se consideran | Las demás no aparecen referenciadas en los workflows de los robots; se consideran |
| `docs/01-arquitectura/flujo-end-to-end.md` | - **Valores persistidos observados:** | - **Valores persistidos:** |
| `docs/01-arquitectura/flujo-end-to-end.md` | - **Caducidad automática (confirmada):** | - **Caducidad automática:** |
| `docs/01-arquitectura/componentes/workflows-estados.md` | Las transiciones anteriores están confirmadas contra la implementación (por ejemplo, `ConsultaCCSS_SM\Main.xaml`) y contra el documento de diseño de robots. | Las transiciones anteriores corresponden a la implementación de los robots con máquina de estados (por ejemplo, `ConsultaCCSS_SM\Main.xaml`). |
| `docs/01-arquitectura/componentes/automatizacion-web.md` | \| Modo \| Evidencia \| Estado \| | \| Modo \| Componentes \| Estado \| |
| `docs/01-arquitectura/componentes/automatizacion-web.md` | El changelog confirma actualización automática de EdgeDriver y una fuente alternativa administrada. | El RPADroid Shell actualiza EdgeDriver de forma automática y dispone de una fuente alternativa administrada. |
| `docs/01-arquitectura/componentes/automatizacion-web.md` | El changelog indica validación de cifrado de `RPA_WEBCERTIFICATE_PIN`: texto plano genera alerta, cifrado permite inicio y ausencia se trata como opcional. | El RPADroid Shell valida el cifrado de `RPA_WEBCERTIFICATE_PIN`: el texto plano genera una alerta, el valor cifrado permite el inicio y la ausencia del valor se trata como opcional. |
| `docs/03-operaciones/errores-recuperacion.md` | El changelog también contempla notificaciones de recuperación. | El RPADroid Shell también envía notificaciones de recuperación. |
| `docs/01-arquitectura/diagramas/index.md` | Transiciones confirmadas contra la implementación (`ConsultaCCSS_SM\Main.xaml`). | Transiciones de la implementación de los robots con máquina de estados (`ConsultaCCSS_SM\Main.xaml`). |
| `docs/01-arquitectura/diagramas/index.md` | Relación entre las tablas confirmadas por DDL. | Relación entre las tablas definidas en el DDL. |
| `docs/02-referencia/index.md` | — tablas confirmadas por DDL y algoritmo de selección. | — tablas definidas en el DDL y algoritmo de selección. |
| `docs/02-referencia/index.md` | - [Trazabilidad de la evidencia](/02-referencia/trazabilidad-fuentes) | (se retira) |
| `docs/02-referencia/persistencia-cola.md` | description: "Referencia: modelo de datos confirmado ( | description: "Referencia: modelo de datos ( |
| `docs/03-operaciones/seguridad.md` | description: "Explicación: controles observados, riesgos | description: "Explicación: controles, riesgos |
| `docs/03-operaciones/estandares-desarrollo.md` | El proyecto de pruebas no fue incluido, por lo que no se verificó cobertura ni ejecución. | (se retira) |
| `docs/index.md` | `Apptividad.Ozono.RPA.Core.Arquitectura.md`, verificado contra el código y la base de datos. | `Apptividad.Ozono.RPA.Core.Arquitectura.md`. |
| `docs/01-arquitectura/index.md` | description: "Visión general, objetivo, alcance y nivel de evidencia de la arquitectura | description: "Visión general, objetivo y alcance de la arquitectura |
| `docs/01-arquitectura/index.md` | ## Objetivo, alcance y límites | ## Objetivo y alcance |
| `docs/03-operaciones/riesgos-deuda-tecnica.md` | - **Paquetes sin metadatos de build:** no hay csproj, lockfiles ni SBOM. | (se retira) |
| `docs/03-operaciones/riesgos-deuda-tecnica.md` | - **Cobertura no verificable:** TestingActivities no incluidos. | (se retira) |
| `docs/03-operaciones/riesgos-deuda-tecnica.md` | - Arquitectura versionada junto al código y catálogo automático de assemblies/XAML. | (se retira) |
| `docs/03-operaciones/riesgos-deuda-tecnica.md` | - Incluir `.sln`, `.csproj`, versiones, SBOM y hashes. | (se retira) |
| `docs/03-operaciones/riesgos-deuda-tecnica.md` | riesgos técnicos, hallazgos de consistencia y mejoras | riesgos técnicos y mejoras |
| `docs/.vitepress/config.mjs` | { text: 'Catálogo de Activities', link: '/02-referencia/catalogo-activities' },           { text: 'Trazabilidad de la evidencia', link: '/02-referencia/trazabilidad-fuentes' } | { text: 'Catálogo de Activities', link: '/02-referencia/catalogo-activities' } |

### Renumeración de las secciones

Al retirar la sección 2, las secciones 3 a 28 pasaron a ser 2 a 27, con sus subsecciones, la tabla de contenido, las anclas y las referencias internas. La sección 28 pasó de «Riesgos, deuda técnica y vacíos documentales» a «Riesgos y deuda técnica», y su subsección 28.3 pasó a 27.2. Los anexos A a D no cambian. Las referencias a secciones del documento canónico que aparecen antes en este informe usan la numeración anterior: por ejemplo, 10.6 a 10.11 hoy son 9.6 a 9.11; 13.3 a 13.6, 12.3 a 12.6; 15.4 y 15.5, 14.4 y 14.5; 20.4, 19.4; y 22.4, 21.4.

## Estado final de los entregables

| Entregable | Estado |
|---|---|
| Documentación oficial del sitio actualizada con las funcionalidades de los cuatro proyectos fuente y los XAML core | Completo y validado |
| Documento canónico y su copia de `file/` | Completos, validados e idénticos |
| Correcciones de afirmaciones desactualizadas, referencias, README y formato | Completas y validadas |
| `Auditoria.md` | Completo |
| Decisiones P-01 a P-07 | Aplicadas |

## Auditoría del historial de versiones de los paquetes de RPADroid Shell

### Dictamen del historial de versiones

El historial de versiones de los paquetes de RPADroid Shell está integrado en las dos presentaciones oficiales: el anexo E del documento canónico y la página `docs/02-referencia/historial-versiones.md` del sitio. Contiene las 10 versiones publicadas entre el 2025-01-01 y el 2026-11-30 (de la 3.0.3.2 a la 3.1.0.2), sus 40 notas de cambio y los 16 registros de la hoja `Clientes`. Los datos coinciden con la fuente y las dos presentaciones tienen el mismo contenido. La auditoría encontró dos inconsistencias en la fuente y un defecto del generador, ya corregido; las inconsistencias de la fuente quedan en el plan de acción, porque la fuente no se modifica.

### Objetivo y alcance del historial de versiones

Incorporar, desde `RPADroid Shell Releases And Change Log.xlsx`, las versiones publicadas desde 2025 (hoja `Versiones`) y las versiones asociadas a cada cliente (hoja `Clientes`), sin inventar ni completar datos, en el Markdown oficial y en el sitio dinámico, con el mismo contenido en ambos.

### Fuente revisada

| Hoja | Contenido revisado | Uso |
|---|---|---|
| `Versiones` | 324 filas, 96 versiones de la 2.0.0.0 (2018-12-19) a la 3.1.0.2 (2026-11-27), 252 rangos de celdas combinadas. Columnas: versión, fecha, ruta, tipo, ámbito, descripción, UDC y guía de implementación | Fuente del historial; período desde 2025-01-01 |
| `Clientes` | 16 filas de 11 clientes; 6 rangos combinados (número y cliente) | Versiones por cliente |
| `Tipo Versión` | `NEW` y `BUG` con su descripción | Definición de los tipos de nota |
| `Lista Ámbito` | 21 ámbitos válidos | Contraste de los ámbitos de las notas |
| `SUGEF`, `VERIFICATE` | Hojas auxiliares fuera del alcance del pedido | No se usan |

Contraste adicional: `Apptividad.Ozono.RPA.UI\ChangeLog.txt` (las 10 versiones del período, con la misma cantidad de notas en 3.1.0.2, 3.1.0.1, 3.0.3.8 y 3.0.3.7) y `Properties\AssemblyInfo.cs` (versión 3.1.0.2).

### Implementación del historial de versiones

| Elemento | Ubicación | Cambio |
|---|---|---|
| Anexo E | `file/Apptividad.Ozono.RPA.Core.Arquitectura.md` y su copia `Apptividad.Ozono\Apptividad.Ozono.RPA.UI\Apptividad.Ozono.RPA.Core.Arquitectura.md` | Nuevo anexo «E. Historial de versiones de los paquetes de RPADroid Shell», con E.1 Resumen de versiones, E.2 Notas de cada versión, E.3 Versiones por cliente, E.4 Limitaciones de la fuente y E.5 Actualización; entrada en la tabla de contenido y enlace desde la sección 21.3 |
| Página del sitio | `docs/02-referencia/historial-versiones.md` | Página nueva en Referencia, con el mismo contenido generado |
| Navegación | `docs/.vitepress/config.mjs`, `docs/02-referencia/index.md`, `docs/03-operaciones/despliegue-actualizacion.md` | Entrada en el menú lateral y en el índice de Referencia; enlace desde Despliegue y actualización |
| Generador | `scripts/generar_historial_versiones.py` | Lee el Excel y escribe el mismo contenido entre los marcadores `historial-versiones:inicio` y `historial-versiones:fin` de las dos presentaciones; conserva CRLF o LF; valida la entrada antes de escribir |
| README | `README.md` | Describe el generador y la copia del documento canónico a `Apptividad.Ozono.RPA.UI` |

Decisiones de presentación: la columna «Ruta» no se publica, porque contiene rutas internas de la red de Apptividad y el documento canónico omite esas rutas por seguridad. Las tres descripciones combinadas entre `CIC_AUTORIZACIONES` y `CONSULTA_CIC_SUGEF` (3.0.3.9, 3.0.3.4 y 3.0.3.3) se presentan como una nota con ambos ámbitos, como en la fuente. Los saltos de línea de las descripciones se convierten en `<br>` y las viñetas `*` en `•`, sin cambiar el texto. La numeración E.1 a E.5 sigue la de los anexos existentes (D.1, D.2…) y solo aparece en el documento canónico.

### Hallazgos del historial de versiones

| ID | Prioridad | Categoría | Hallazgo | Estado |
|---|---|---|---|---|
| H-24 | Alta | Inconsistencia | La nota 3 de la versión 3.1.0.2, en el Excel y en `ChangeLog.txt`, dice que para reanudar el RPA «se habilita de nuevo la tarea». El paquete y la sección 21.4 del documento canónico reanudan con la marca de mantenimiento `RPA_EN_MANTENIMIENTO.txt` y `@ResumeRPAShell.bat`. Las notas tampoco mencionan `@TaskScheduler_RestartRPA_Install.bat` ni `@README.txt`, agregados al código fuente el 30-11-2026 y todavía no incluidos en un paquete | Comprobado; publicado tal como está en la fuente; plan de acción |
| H-25 | Alta | Inconsistencia | La hoja `Clientes` registra la 3.0.3.9 como «versión liberada» en todas sus filas, aunque la hoja `Versiones` registra la 3.1.0.1 y la 3.1.0.2 como posteriores. La fuente no permite saber si la hoja no se actualizó o si «liberada» significa otra cosa | Comprobado; publicado como limitación en E.4; plan de acción |
| H-26 | Alta | Defecto (corregido) | El generador, sin validaciones, escribió la sección con una fecha mal formada (`2025/01/01`, 4 versiones) y con un período sin versiones (`2027-01-01`, 0 versiones). Se detectó con las pruebas negativas y se restauró con la regeneración normal (hash idéntico al previo) | Corregido: valida la fecha, el archivo, las hojas y que haya versiones antes de escribir; las tres pruebas terminan con el código 1 sin modificar archivos |
| H-27 | Media | Defecto de datos | El cliente SBCR tiene dos números en la hoja `Clientes` (9 y 10), uno por servicio RPA; los demás clientes con varios servicios usan un solo número combinado | Comprobado; publicado como limitación en E.4; plan de acción |
| H-28 | Baja | Defecto de datos | La nota de `DOWNLOAD_FILES` de la versión 3.0.3.3 dice «RPA DOWNLOADS_FILES»; el ámbito y el IdService son `DOWNLOAD_FILES` | Comprobado; publicado corregido |
| H-29 | Media | Impracticabilidad | Las dos copias oficiales del documento canónico se igualan con una copia manual después de generar el historial. Si se omite, divergen | Observación; documentado en el README; plan de acción |
| H-30 | Baja | Observación | La hoja `Versiones` fecha la 3.1.0.2 el 2026-11-27, y un paquete 3.1.0.2 se instaló en QA el 20-11-2026. La fuente no indica si la fecha es la de publicación de la base o la del último paquete | Observación sin defecto demostrado; publicado tal como está en la fuente |

No se encontraron elementos meramente decorativos ni complejidad excesiva: el generador tiene una función por responsabilidad (lectura de cada hoja, formato y escritura), y las limitaciones de E.4 se calculan de los datos para que se actualicen con la fuente.

### Matriz de criterios de aceptación del historial de versiones

| Criterio (instrucción de la tarea) | Estado | Evidencia |
|---|---|---|
| La fuente es el Excel indicado | Cumplido | El generador lee solo ese archivo; E.5 lo declara como única fuente |
| Todas las versiones desde 2025 | Cumplido | Recorrido independiente de la hoja: 10 versiones con fecha desde 2025-01-01; las mismas 10 en el resumen, con sus fechas |
| Hojas `Versiones` y `Clientes` representadas | Cumplido | 40 de 40 descripciones con todas sus líneas; 13 de 13 filas de servicios con sus tres valores, y las 3 filas de clientes sin servicios |
| Relaciones versión y cliente reales; publicada frente a asociada | Cumplido | E.3 copia la hoja `Clientes` sin deducir versiones; la introducción distingue «versión publicada» de «versión asociada a un cliente» |
| Markdown y sitio consistentes | Cumplido | Bloques idénticos sin contar niveles ni numeración; copias del documento canónico con el mismo hash |
| Integración sin alterar otras secciones | Cumplido | `git diff`: solo la tabla de contenido, una oración de la sección 21.3, el anexo E, el menú, el índice de Referencia y una oración de Despliegue |
| Sin duplicar lo ya documentado | Cumplido | La sección 21.3 y Despliegue enlazan al historial en lugar de repetirlo |
| Sin contenido de auditoría en la documentación oficial | Cumplido | El anexo y la página solo contienen datos de la fuente y sus limitaciones; los hallazgos están en este documento |
| Mantenible desde el Excel | Cumplido | Regeneración idempotente (mismo hash); README con el procedimiento |
| Sitio dinámico presenta la sección | Cumplido | `npm run docs:build` correcto; HTML con 12 tablas, 10 anclas de versión y sus 10 enlaces, sin marcadores visibles |

### Evidencias de validación del historial de versiones

| Prueba | Resultado |
|---|---|
| `npm run lint:md` y markdownlint del documento canónico | 0 errores |
| `npm run check:links` | 37 enlaces internos, 0 rotos |
| `npm run docs:build` | Construcción completa en 43.8s |
| Positiva: regeneración con la fuente vigente | Contenido idéntico (mismo hash) |
| Positiva: período 2026 y vuelta al período 2025 | 4 versiones y 29 notas; luego, contenido idéntico al original |
| Negativa: fecha `2025/01/01` | Código 1, «no tiene el formato aaaa-mm-dd», sin cambios |
| Negativa: Excel inexistente | Código 1, «No existe el archivo», sin cambios |
| Negativa: período `2027-01-01` sin versiones | Código 1, «No hay versiones», sin cambios |
| Rutas internas en la documentación | Ninguna (`192.168` y `DroidsTEST` ausentes) |
| Finales de línea | CRLF conservado en los archivos modificados |

### Riesgos residuales del historial de versiones

- La calidad del historial depende del Excel: H-24, H-25, H-27 y H-28 se corrigen en la fuente y luego se regenera.
- Si se edita el anexo a mano, la siguiente generación reemplaza el cambio; E.5 advierte que la sección no se edita a mano.
- La revisión visual en el navegador no se hizo; la construcción y el HTML generado sí se comprobaron.

## Auditoría de la depuración documental, la copia automática y VitePress

### Dictamen de la depuración

La documentación oficial (documento canónico y sitio) ya no contiene texto sobre la procedencia, la generación, el formato, la organización metodológica, el mantenimiento ni la auditoría de la propia documentación. El anexo E presenta el historial de versiones sin la fuente, sin limitaciones y sin instrucciones de actualización. La copia del documento canónico hacia `Apptividad.Ozono` está automatizada y verificada por hash. El aviso de `debug` en VitePress tenía una causa comprobada y quedó corregido. La revisión visual de los diagramas en un navegador sigue pendiente.

### Archivos revisados

Todo el repositorio `Apptividad.RPA.Core.Arquitectura`: el documento canónico completo (anexos A a E), las 33 páginas de `docs/` (portada, índices, arquitectura, componentes, ADR, diagramas, referencia y operación), `docs/.vitepress/config.mjs`, `package.json`, `package-lock.json`, `README.md`, `scripts/` y el workflow de GitHub Pages. La revisión fue semántica: se leyó cada texto que se refiere a la documentación, su formato, sus fuentes o su organización, y se distinguió del contenido técnico que usa palabras similares (por ejemplo, Excel en `BaseExcelActivity` o «sitio» en la validación de sitios web).

### Criterio aplicado

| Contenido | Destino |
|---|---|
| Arquitectura, componentes, configuración, comportamiento, integración y operación del Core RPA | Se conserva en la documentación oficial |
| Procedencia, fuentes, formato, metodología de organización, mantenimiento, generación y sincronización de la documentación | `README.md` |
| Evidencias, calificativos de certeza, limitaciones de las fuentes, decisiones, correcciones y seguimiento | Este documento |

### Contenido retirado de la documentación oficial y su destino

| Ubicación | Contenido retirado | Destino |
|---|---|---|
| Anexo E y página Historial de versiones | Referencias al archivo Excel y a las hojas `Versiones`, `Clientes` y `Tipo Versión`; aviso sobre la columna «Ruta»; columna «N.º en la fuente» (ahora «N.º»); «Sin servicios registrados en la fuente» (ahora «Sin servicios RPA registrados») | README, «Generar el historial de versiones» |
| Anexo E y página | E.4 «Limitaciones de la fuente» | Este documento, «Limitaciones vigentes de la fuente» |
| Anexo E y página | E.5 «Actualización» (generación con el script) | README, «Generar el historial de versiones» |
| Anexo E y página | Marcadores `<!-- historial-versiones:inicio/fin -->` y fecha de generación en el período | Retirados: el generador reemplaza el anexo entre su título y la conclusión, y el período termina en la última versión publicada |
| Documento canónico, encabezado | «Formato: Markdown estándar con diagramas Mermaid» | README (ya lo indicaba) |
| Documento canónico, encabezado | «Tratamiento de seguridad: se omiten o generalizan…» | README, «Convenciones» |
| Documento canónico, nota de nomenclatura | «la documentación interna utiliza…» y «En este documento…» | Reformulada: define WWF y WF sin hablar de la documentación |
| Documento canónico 21.3 y Despliegue | «para la versión documentada 3.0.3.6» | Reformulada: «en las versiones 3.0.3.6 y 3.1.0.2» (`TargetFrameworkVersion` v4.8 comprobado en el RPA Droid Shell y el supervisor 3.1.0.2) |
| Documento canónico 23 y Contexto del sistema | «hosting inferido» | Calificativo retirado; nivel de certeza registrado aquí: el alojamiento en IIS/WAS se dedujo de los `.svc`, sin configuración de IIS a la vista |
| Documento canónico anexo B y Procedimientos almacenados | Columna «Propósito inferido» | Columna «Propósito»; el propósito de cada procedimiento se dedujo de su nombre y de su uso en el código |
| ADR-0002 | «(observada en la implementación)» y «Evidencia: transiciones confirmadas en `ConsultaCCSS_SM\Main.xaml` y en el documento de diseño de robots» | Este documento: la decisión se comprobó en `ConsultaCCSS_SM\Main.xaml` y en el documento de diseño de robots |
| Portada del sitio | Organización con el Modelo C4 y Diátaxis, «documentada con…», «Todos los diagramas en Markdown + Mermaid» y «El contenido proviene del documento canónico» | README (ya describe C4, Diátaxis, Mermaid y el documento canónico) |
| Catálogo de diagramas | Diagramas en Markdown + Mermaid «para que se mantengan junto al contenido» | README, «Convenciones» (ya lo indicaba) |
| Índices de Referencia y Operación | Categorías de Diátaxis | README |
| `config.mjs` | Descripción con la metodología, pie «Fuente canónica: …» y fecha de última modificación de cada página (`lastUpdated`) | README describe el documento canónico; la fecha de modificación es información de mantenimiento y se retira |

Se conservan, por ser contenido de arquitectura: los niveles C4 como vistas de la arquitectura (contexto, contenedores, componentes), el resumen ejecutivo, la conclusión y la referencia de la sección 21.3 al anexo E.

### Limitaciones vigentes de la fuente del historial

- En las versiones 3.0.3.9, 3.0.3.4 y 3.0.3.3, una misma descripción está combinada para `CIC_AUTORIZACIONES` y `CONSULTA_CIC_SUGEF`; se publica como una nota con ambos ámbitos.
- BACPAN, GRUPOTRT y SBPAN no tienen servicios ni versiones registrados.
- La nota de `DOWNLOAD_FILES` de la versión 3.0.3.3 dice «RPA DOWNLOADS_FILES» (H-28).

### Seguimiento de los hallazgos del historial

| ID | Estado al 01-12-2026 |
|---|---|
| H-24 | Cerrado por decisión del usuario: la nota de reanudación de la 3.1.0.2 se conserva sin cambios. Se comprobó que sigue intacta en el anexo E y en la página |
| H-25 | Resuelto en la fuente: la «versión liberada» de todos los servicios es la 3.1.0.2 |
| H-26 | Resuelto (01-12-2026); las validaciones del generador se volvieron a probar después del cambio del generador |
| H-27 | Resuelto en la fuente: SBCR tiene un solo número |
| H-28 | Resuelto en la fuente (01-12-2026): la nota de la 3.0.3.3 usa `DOWNLOAD_FILES`; regenerar el historial no produce cambios y las dos copias del documento canónico siguen idénticas |
| H-29 | Resuelto: `npm run sync:canonico` |
| H-30 | Observación sin cambios |

Cambios de la fuente al 01-12-2026: la hoja `Clientes` pasa de 16 a 17 registros (DAVICR agrega `DOWNLOAD_FILES`), BANESCOPAN usa la 3.1.0.2 y todas las versiones liberadas son la 3.1.0.2. La hoja `Versiones` no cambió en el período.

### Copia automática del documento canónico

| Requisito | Implementación | Prueba y resultado |
|---|---|---|
| Valida que exista el origen | `existsSync` y `isFile` | Origen inexistente: código 1, «no existe el archivo de origen» |
| Valida el destino | Carpeta de destino existente | Carpeta inexistente: código 1, «no existe la carpeta de destino» |
| Compara contenidos y evita escrituras innecesarias | SHA-256 de origen y destino | Iguales: «SIN CAMBIOS», fecha de modificación del destino sin cambios |
| Copia cuando hay diferencias | Copia byte a byte | Diferencias reales (depuración y línea de Runtime): «COPIADO» dos veces; hashes iguales |
| Conserva codificación y finales de línea | Sin conversión de texto | Copia nueva con CRLF e idéntica por hash |
| Verifica la copia | Hash del destino después de escribir | Igual al origen en todas las copias |
| Informa el resultado y falla con código distinto de cero | Mensajes «COPIADO», «SIN CAMBIOS» y «ERROR»; código 1 | Comprobado en los seis casos |
| Evita una escritura parcial | Archivo temporal en la carpeta de destino y renombre | Destino de solo lectura: código 1 (`EPERM`), destino intacto por hash y sin archivos temporales |
| No invierte el sentido | Origen fijo en `file/`; rechaza origen igual a destino | Origen igual a destino: código 1 |

Decisión técnica: el proceso es un comando local (`npm run sync:canonico`, Node.js sin dependencias nuevas), no un paso del workflow de GitHub Pages, porque el workflow no tiene acceso al repositorio `Apptividad.Ozono`.

### Diagnóstico y corrección del aviso de VitePress

| Comprobación | Resultado |
|---|---|
| Reproducción | Servidor de desarrollo con la caché de dependencias vacía y solicitudes a la portada, a Historial de versiones y a Diagramas: «Failed to resolve dependency: debug, present in 'optimizeDeps.include'» en la salida de error; las páginas responden 200. Es una advertencia de optimización, no un error que impida usar el servidor |
| Origen de la entrada | `vitepress-plugin-mermaid@2.0.17` (`withMermaid`) agrega a `vite.optimizeDeps.include`: `@braintree/sanitize-url`, `dayjs`, `debug`, `cytoscape-cose-bilkent` y `cytoscape` |
| ¿Se necesita `debug`? | No: `mermaid@11.17.2` no lo declara entre sus dependencias, ningún archivo de mermaid, cytoscape, cytoscape-cose-bilkent, dayjs ni @braintree lo importa, `npm ls debug` está vacío y `package-lock.json` no lo contiene |
| Causa | El complemento incluye una dependencia que mermaid 11 dejó de usar |
| Corrección | `config.mjs` retira solo `debug` de la lista que agrega el complemento y conserva las otras cuatro, con un comentario que explica la causa. No se instaló `debug` (sería una dependencia sin uso) ni se cambiaron versiones |
| Validación | `npm ci --dry-run` sin conflictos entre `package.json` y `package-lock.json` (solo el aviso de aprobación de scripts de `esbuild`); `npm ls` sin errores; servidor de desarrollo con la caché vacía: sin el aviso y con las páginas en 200; `npm run docs:build` correcto |
| Limitación | No se comprobó en un navegador que los diagramas Mermaid se dibujen; la carga del módulo de configuración de Mermaid respondió 200 |

### Validación integral

| Comprobación | Resultado |
|---|---|
| Residuos en la documentación oficial (hojas, Excel, limitaciones, E.4, E.5, marcadores, Diátaxis, «Fuente canónica», «documento canónico», «en la fuente», generador, sincronización, «inferido», «observada en», «versión documentada», «Markdown + Mermaid») | 0 apariciones en `docs/` y en el documento canónico |
| Nota H-24 | Presente sin cambios en el anexo E y en la página |
| Datos contra la fuente | 10 versiones con su fecha, 40 descripciones con todas sus líneas y 17 registros de clientes con número, cliente, servicio y versiones |
| Anexo E frente a la página | Mismo contenido, sin contar niveles de título ni numeración |
| Copias del documento canónico | Idénticas por SHA-256 |
| Generador | Tres pruebas negativas con código 1 y sin cambios; regeneración idéntica |
| `npm run lint:md` y markdownlint del documento canónico y de este documento | 0 errores |
| `npm run check:links` | 37 enlaces internos, 0 rotos |
| `npm run docs:build` | Correcto; página Historial de versiones con 12 tablas, 10 anclas y 10 enlaces, sin «Limitaciones» ni «Excel»; portada sin «Fuente canónica» |

## Pendientes por resolver y plan de acción

Los pendientes de confirmar el historial de versiones (commit `a5ff0aa`), el valor de `RPA_MONITOR_ROOM_ACTION_EXTRA_MARGIN` y los cambios del 28-11-2026 están resueltos. H-24, H-25, H-27, H-28 y H-29 están cerrados (ver «Seguimiento de los hallazgos del historial»). La depuración, la copia automática y la corrección de VitePress están confirmadas (commit `2cb3c70`), y el usuario comprobó el 01-12-2026 que los diagramas Mermaid y la página Historial de versiones se ven correctamente. Los commits los realiza una persona.

| Pendiente | Responsable | Acción | Condición de cierre |
|---|---|---|---|
| Confirmar la copia del documento canónico | Usuario y revisor humano | Confirmar `Apptividad.Ozono.RPA.UI\Apptividad.Ozono.RPA.Core.Arquitectura.md` (actualizada con `npm run sync:canonico`) mediante Pull Request con aprobación humana | Pull Request aprobado; hash igual al de `file/` |
| Documentación de la versión 3.1.0.2 tras integrar el Pull Request #297 | Responsable de la documentación del Core | Comparar el código integrado con las secciones marcadas como versión 3.1.0.2; el Pull Request #297 sigue abierto al 01-12-2026 | Las secciones coinciden con el código de `Development` |
