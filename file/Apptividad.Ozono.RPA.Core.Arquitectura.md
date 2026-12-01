<a id="inicio"></a>

# Arquitectura técnica integral del Core RPA de Apptividad

**Compendio profesional de arquitectura, ejecución, integración, configuración, operación, soporte y extensibilidad.**

- **Alcance:** Core RPA de Apptividad, integración TimeToYes, RPAService, RPADroid Shell, workflows XAML/Windows Workflow Foundation, Activities, persistencia, monitoreo y dependencias externas.

> **Nota de nomenclatura:** **WWF** y **WF** son siglas de *Windows Workflow Foundation*; Microsoft usa **WF**. Ambas se refieren a `System.Activities` y a los workflows declarados en XAML.

## Resumen ejecutivo

El Core RPA de Apptividad es una plataforma empresarial de automatización construida principalmente sobre **C# y .NET Framework 4.8**, con una arquitectura desacoplada basada en solicitudes persistentes, servicios **WCF**, ejecución local mediante una aplicación **Windows Forms** denominada **RPADroid Shell**, y lógica de robot declarada en **XAML** sobre **Windows Workflow Foundation**.

No es únicamente una colección de robots. Es un ecosistema integrado por:
- **TimeToYes (TTY)** como orquestador de modelos, sentencias, reglas y contexto de negocio.
- **RPAIntegrationCommand** como adaptador de la Sentencia 11 hacia el backend RPA.
- **RPAService** como frontera WCF para solicitudes, resultados, agentes, monitoreo, seguridad y versiones.
- **Base de datos de Ozono** como cola durable, repositorio de resultados, estado de agentes, histórico y Monitor Room.
- **RPADroid Shell** como host de ejecución en una máquina Windows cercana a los recursos del cliente.
- **Windows Workflow Foundation/XAML** como motor de orquestación interna de cada robot.
- **Activities Core** como biblioteca reutilizable de automatización web, escritorio, archivos, PDF, Excel, correo, captcha, UDC y persistencia.
- **Microsoft Edge, Edge WebDriver y Selenium** como mecanismo principal de automatización web actual.
- **Windows UI Automation** para certificados, diálogos nativos, Agente GAUDI y aplicaciones de escritorio.
- **UDC** como configuración dinámica por servicio, modelo, ambiente, categoría y perfil de usuario.
- **RPA Command Center/Monitor Room** como plano de observabilidad y control remoto.

El procesamiento es **asincrónico en el plano de ejecución**: la solicitud se registra en una cola y un agente disponible la toma. Sin embargo, `RegisterRPARequest` implementa una **espera síncrona con polling** para devolver el resultado al consumidor dentro del tiempo configurado. Esta dualidad explica gran parte del comportamiento de timeouts, saturación, concurrencia y capacidad.

## Tabla de contenido

- [1. Objetivo y alcance](#1-objetivo-y-alcance)
- [2. Glosario tecnológico y separación de responsabilidades](#2-glosario-tecnologico-y-separacion-de-responsabilidades)
- [3. Vista de contexto y arquitectura por capas](#3-vista-de-contexto-y-arquitectura-por-capas)
- [4. Inventario de la solución y componentes de código](#4-inventario-de-la-solucion-y-componentes-de-codigo)
- [5. Flujo end-to-end de una solicitud RPA](#5-flujo-end-to-end-de-una-solicitud-rpa)
- [6. Capa TimeToYes y RPAIntegrationCommand](#6-capa-timetoyes-y-rpaintegrationcommand)
- [7. Capa WCF: contratos, implementación, proxy y API](#7-capa-wcf-contratos-implementacion-proxy-y-api)
- [8. Persistencia, cola y procedimientos almacenados](#8-persistencia-cola-y-procedimientos-almacenados)
- [9. RPADroid Shell y gestor de tareas](#9-rpadroid-shell-y-gestor-de-tareas)
- [10. Windows Workflow Foundation, XAML y máquinas de estados](#10-windows-workflow-foundation-xaml-y-maquinas-de-estados)
- [11. Framework de Activities del Core](#11-framework-de-activities-del-core)
- [12. Automatización web y ciclo de vida del navegador](#12-automatizacion-web-y-ciclo-de-vida-del-navegador)
- [13. Modelo de datos y contexto de ejecución](#13-modelo-de-datos-y-contexto-de-ejecucion)
- [14. Configuración UDC](#14-configuracion-udc)
- [15. Attachments, documentos, PDF, Excel y archivos](#15-attachments-documentos-pdf-excel-y-archivos)
- [16. Captcha y aprovisionamiento](#16-captcha-y-aprovisionamiento)
- [17. Certificados, firma digital y Agente GAUDI](#17-certificados-firma-digital-y-agente-gaudi)
- [18. Monitoreo, logs, heartbeat y Command Center](#18-monitoreo-logs-heartbeat-y-command-center)
- [19. Errores, resiliencia, reintentos y recuperación](#19-errores-resiliencia-reintentos-y-recuperacion)
- [20. Seguridad](#20-seguridad)
- [21. Despliegue, instalación, actualización y compatibilidad](#21-despliegue-instalacion-actualizacion-y-compatibilidad)
- [22. Rendimiento, concurrencia, capacidad y escalabilidad](#22-rendimiento-concurrencia-capacidad-y-escalabilidad)
- [23. Sistemas de terceros y dependencias](#23-sistemas-de-terceros-y-dependencias)
- [24. Estándares de desarrollo, pruebas y liberación](#24-estandares-de-desarrollo-pruebas-y-liberacion)
- [25. Flujos de referencia incluidos en el paquete](#25-flujos-de-referencia-incluidos-en-el-paquete)
- [26. Runbook de soporte y diagnóstico](#26-runbook-de-soporte-y-diagnostico)
- [27. Riesgos y deuda técnica](#27-riesgos-y-deuda-tecnica)
- [A. Catálogo de operaciones WCF](#a-catalogo-de-operaciones-wcf)
- [B. Catálogo de procedimientos almacenados](#b-catalogo-de-procedimientos-almacenados)
- [C. Inventario de workflows XAML](#c-inventario-de-workflows-xaml)
- [D. Catálogo completo de Activities](#d-catalogo-completo-de-activities)
- [E. Historial de versiones de los paquetes de RPADroid Shell](#e-historial-de-versiones-de-los-paquetes-de-rpadroid-shell)

<a id="1-objetivo-y-alcance"></a>

## 1. Objetivo y alcance

El objetivo es explicar de forma integral cómo está construido y cómo opera el Core RPA de Apptividad, desde la invocación en un modelo TTY hasta la ejecución del robot, la interacción con aplicaciones externas, la persistencia del resultado y el monitoreo operativo.

El alcance incluye:
- Arquitectura lógica, física y de ejecución.
- Capas de software, proyectos, namespaces y responsabilidades.
- Diferencia entre lenguaje, runtime, framework, protocolos, formatos y librerías.
- Contratos WCF y flujo de servicios.
- Cola de solicitudes, persistencia y procedimientos almacenados.
- RPADroid Shell, administración de sesiones, tareas, heartbeat, comandos remotos, recuperación automática y supervisión.
- Workflows XAML, máquina de estados y Activities personalizadas.
- Configuración mediante UDC, seguridad, roles y perfiles de usuario.
- Automatización web con Edge/Selenium y automatización de escritorio con UI Automation.
- Archivos, attachments, PDF, Excel, correo, captcha, certificados y firma digital.
- Instalación, compatibilidad, soporte, observabilidad, rendimiento y riesgos.

<a id="2-glosario-tecnologico-y-separacion-de-responsabilidades"></a>

## 2. Glosario tecnológico y separación de responsabilidades

| Tecnología o concepto | Qué es | Papel en el Core | Qué no es |
|---|---|---|---|
| C# | Lenguaje de programación administrado. | Implementa servicios, Shell, Activities, utilidades, integración TTY y acceso a datos. | No es el runtime ni el motor de workflows. |
| .NET Framework 4.8 | Runtime y biblioteca de clases de Microsoft para Windows. | Ejecuta C#, WCF, WinForms, System.Activities, IO, networking y criptografía. | No es lo mismo que .NET moderno/.NET Core. |
| CLR 4.x | Máquina virtual administrada de .NET Framework. | Carga ensamblados, administra memoria, excepciones, hilos y tipos. | No contiene por sí sola la lógica RPA. |
| Windows Workflow Foundation (WF/WWF) | Framework de composición y ejecución de workflows. | Ejecuta Activities, argumentos, variables, secuencias, Try/Catch y máquinas de estados. | No es una aplicación independiente. |
| XAML | Formato XML declarativo. | Serializa workflows, Activities, argumentos, expresiones C# y diseño de estados. | No reemplaza el código C# de las Activities. |
| WCF | Windows Communication Foundation. | Expone contratos y operaciones del backend RPA mediante servicios `.svc` y proxies. | No es una API REST moderna, aunque puede ofrecer endpoints web. |
| Windows Forms | Framework de interfaz gráfica de escritorio. | Implementa RPADroid Shell, login, settings, tareas, logs y keep-alive. | No es el motor de automatización web. |
| Selenium WebDriver | API de automatización de navegadores. | Controla Edge Chromium, ventanas, DOM, JavaScript y navegación. | No controla por sí solo diálogos nativos. |
| Microsoft Edge WebDriver | Driver compatible con la versión mayor de Edge. | Intermedia entre Selenium y el navegador. | No pertenece a Apptividad. |
| Windows UI Automation | API de accesibilidad y automatización de controles nativos. | Opera certificados, carga de archivos, GAUDI y diálogos de escritorio. | No opera directamente el DOM web. |
| SQL Server y procedimientos almacenados | Motor y lógica de persistencia. | Implementan cola durable, requests, resultados, estados, históricos y monitoreo. | No ejecutan el workflow XAML. |
| UDC | Catálogo dinámico de parámetros de TimeToYes/Ozono. | Configura servicios y parámetros globales sin recompilar. | No es un archivo local tradicional. |
| XML/XPath/XSLT | Formatos y lenguajes de transformación/consulta. | Representan request, response, resultado, propiedades y validaciones. | No son una base de datos. |
| Regex | Expresiones regulares. | Localizan contenido, errores, nombres de archivos y condiciones. | No sustituyen selectores estables cuando estos existen. |

<a id="3-vista-de-contexto-y-arquitectura-por-capas"></a>

## 3. Vista de contexto y arquitectura por capas

### 3.1 Diagrama de contexto

```mermaid
flowchart LR
    User[Usuario o sistema consumidor] --> TTY[TimeToYes / Modelo de negocio]
    TTY --> CMD[RPAIntegrationCommand<br/>Sentencia 11]
    CMD --> WCF[RPAService WCF]
    WCF --> DB[(Base de datos Ozono<br/>cola, resultados y monitoreo)]
    Shell[RPADroid Shell<br/>máquina de ejecución] --> WCF
    Shell --> DB
    Shell --> WF[Runtime WWF / XAML]
    WF --> ACT[Activities Core]
    ACT --> Edge[Microsoft Edge + WebDriver]
    ACT --> Desktop[Windows UI Automation]
    ACT --> Files[Archivos / PDF / Excel / correo]
    ACT --> External[Aplicaciones y sitios de terceros]
    Monitor[RPA Command Center] --> WCF
    WCF --> Monitor
    TTY <-->|resultado y mensajes| WCF
```

El ecosistema tiene dos planos:

1. **Plano de control y datos:** TTY, RPAService, base de datos, seguridad y monitoreo.
2. **Plano de ejecución:** RPADroid Shell, runtime WWF, workflows, Activities, navegador y aplicaciones externas.

### 3.2 Arquitectura por capas

| Capa | Componentes | Responsabilidad | Acoplamiento |
|---|---|---|---|
| Canal/negocio | UI TTY, procesos SQL, SOAP-UI u otros consumidores | Iniciar análisis o consumir un servicio RPA. | CQCommand y XML. |
| Orquestación TTY | Modelos, operaciones, sentencias y contexto | Controlar el proceso de negocio y decidir cuándo invocar RPA. | Configuración de modelo. |
| Adaptación RPA | `RPAIntegrationCommand` | Construir request, validar disponibilidad, aplicar expiración, llamar al servicio y normalizar respuesta. | WCF + UDC + XML. |
| Servicios | `IRPAService`, `RPAService`, proxy y API | Exponer request, resultado, agentes, seguridad, monitoreo y versionado. | Contratos WCF. |
| Dominio/persistencia | `RpaProcess`, DataContext, SPs | Implementar cola, polling, resultados, históricos y transacciones. | LINQ-to-SQL/SP. |
| Host de ejecución | RPADroid Shell WinForms | Autenticar, iniciar agentes, recuperar solicitudes y ejecutar workflows. | WCF + reflexión + hilos. |
| Workflow | XAML + `System.Activities` | Modelar estados, secuencias, decisiones, recuperación y subprocesos. | Arguments/Activities. |
| Activities | BaseActivities, WebActivities, UtilsActivities | Proveer capacidades técnicas reutilizables. | C# y contratos WWF. |
| Adaptadores externos | Selenium, UI Automation, correo, FTP, PDF, Excel | Interactuar con sistemas y recursos externos. | Protocolos/librerías. |
| Observabilidad | Logs, correo, heartbeat, Monitor Room e históricos | Diagnóstico, alertas, control remoto y trazabilidad. | Eventos, tablas y archivos. |

### 3.3 Principios arquitectónicos

- **Desacoplamiento mediante cola durable:** TTY no controla directamente el navegador.
- **Configuración sobre código:** gran parte del comportamiento se obtiene desde UDC y perfil de usuario.
- **Reutilización por composición:** los robots combinan Activities y subworkflows.
- **Host local cercano al recurso:** el robot se ejecuta donde existen navegador, certificado, red y aplicaciones.
- **Trazabilidad por RequestId, IdService, RPA y TaskId.**
- **Recuperación explícita:** los workflows modernos contienen un estado `Recovery` y políticas de reintento.
- **Compatibilidad progresiva:** conviven soporte actual Edge/Selenium y componentes heredados IE/MSHTML.

<a id="4-inventario-de-la-solucion-y-componentes-de-codigo"></a>

### 3.4 Topología física y fronteras de confianza

```mermaid
flowchart TB
    subgraph APPT[Infraestructura de Apptividad o plataforma central]
        TTY[TimeToYes / servicios de negocio]
        WCF[RPAService WCF]
        DB[(SQL Server / cola / resultados)]
        MON[Command Center / Monitor Room]
        AUTH[Authentication, Security, Business y File Services]
    end

    subgraph CLIENT[Infraestructura del cliente]
        subgraph MACHINE[Máquina o servidor Windows de ejecución]
            SHELL[RPADroid Shell]
            WF[Runtime WWF + workflows XAML]
            ACT[Activities y librerías]
            EDGE[Microsoft Edge + EdgeDriver]
            UIA[Windows UI Automation]
            CERT[Certificado, lector y aplicaciones locales]
            FS[Carpetas, attachments y logs]
            TASK[Tarea @RestartRPA + BAT de reinicio]
            SUP[Supervisor externo]
        end
        EXTINT[Sitios y aplicaciones internas del cliente]
    end

    subgraph THIRD[Sistemas externos de terceros]
        REG[Portales regulatorios / gubernamentales]
        MAIL[Correo / SMTP / IMAP]
        CAP[Servicio captcha]
        FTP[FTP y repositorios]
    end

    TTY --> WCF
    WCF <--> DB
    MON <--> WCF
    AUTH <--> TTY
    SHELL <-->|WCF sobre red corporativa/VPN| WCF
    SHELL --> WF --> ACT
    TASK -->|inicia y comprueba| SHELL
    SHELL -->|inicia| SUP
    SUP -->|ejecuta si el Shell no responde| TASK
    ACT --> EDGE
    ACT --> UIA
    UIA --> CERT
    ACT --> FS
    EDGE --> EXTINT
    EDGE --> REG
    ACT --> MAIL
    ACT --> CAP
    ACT --> FTP
```

Las fronteras de confianza relevantes son:

- **Plataforma central ↔ máquina de ejecución:** autenticación, autorización, WCF, TLS/red corporativa y correlación del agente.
- **Máquina de ejecución ↔ sistema externo:** credenciales, certificado, sesión, navegador, VPN y políticas del tercero.
- **Workflow ↔ recursos locales:** permisos de carpetas, UI interactiva, procesos, certificados y secretos.
- **Command Center ↔ Shell:** acciones administrativas remotas que requieren auditoría y mínimo privilegio.

La ubicación de cada componente puede variar por cliente. La arquitectura funcional permanece: el backend central coordina y persiste; la máquina Windows ejecuta la interacción visual cerca del recurso automatizado.

## 4. Inventario de la solución y componentes de código

La solución está organizada en proyectos independientes con límites claros por namespace, definidos en sus archivos `.csproj`. La siguiente tabla resume los componentes que participan en el flujo principal.

| Módulo/proyecto | Tipo | Responsabilidad |
|---|---|---|
| `Apptividad.TimeToYes.Command.APPTIVIDAD` | Integración TTY | `RPAIntegrationCommand`, adaptador de la Sentencia 11. |
| `Apptividad.Ozono.RPAServiceContracts` | Contrato WCF | Interfaz `IRPAService` con las 42 operaciones del dominio RPA. |
| `Apptividad.Ozono.RPAImpl` | Implementación WCF | Clase `RPAService : IRPAService`; delega en `RpaProcess`. |
| `Apptividad.Ozono.RPAService` | Host `.svc` | Publica el servicio WCF; contiene `RPAService.svc`, `Web.config` y transformaciones por ambiente. |
| `Apptividad.Ozono.RPAServiceProxy` | Cliente WCF | Clase `RPA`; encapsula el proxy y aborta el canal ante excepciones. |
| `Apptividad.Ozono.RPA.Api` | Fachada WCF/Web | Expone un subconjunto de operaciones y pruebas (`echo`, `TestConfiguration`) en JSON. |
| `Apptividad.Ozono.RPA` | Core compartido | Procesos (`RpaProcess`), modelos, excepciones, BaseActivities y utilidades. |
| `Apptividad.Ozono.RPA.UI` | Aplicación WinForms | RPADroid Shell: login, tareas, settings, logs, heartbeat y ejecución. |
| `Apptividad.Ozono.RPA.Updater` | Ejecutable de consola | Aplica la actualización de versión del RPADroid Shell (ver sección 21.2). |
| `Apptividad.Ozono.RPA.Supervisor` | Ejecutable sin ventana | Supervisor externo del RPADroid Shell: ejecuta la tarea programada de reinicio cuando el Shell termina sin cierre ordenado o deja de actualizar su latido (UDC `SHELL_SUPERVISOR_ACTIVITY`, versión 3.1.0.2). |
| `Apptividad.Ozono.RPA.WebActivities` | Biblioteca WWF | Activities de navegador y DOM. Referenciada por los robots (uso intensivo). |
| `Apptividad.Ozono.RPA.UtilsActivities` | Biblioteca WWF | Activities de servicios, archivos, correo, PDF, UDC y captcha. Referenciada por los robots (uso intensivo). |
| `Apptividad.Ozono.RPA.DesktopActivities` | Biblioteca WWF | Activities de automatización de escritorio (UI Automation). Referenciada por los robots. |
| `Apptividad.Ozono.RPA.ExcelActivities` | Biblioteca WWF | Activities de lectura y generación de Excel. Referenciada por los robots. |
| `Apptividad.TimeToYes.RPAWorkFlows` | Workflows XAML | Robots y máquinas de estado por servicio. |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils` | Workflows XAML | Subworkflows compartidos: `Init`, `Recovery`, `SetStatus`, `InitWebBrowser`, `LoadUrlBase`, `ValidateMaxRetry`, `ValidateWebSite`, `ResolveCaptcha`. |
| `Apptividad.TimeToYes.RPA.TTYActivities` | Biblioteca WWF | Activities de retorno hacia TTY: `CreateAnalysisActivity`, `CreateAttachmentActivity`, `ExecuteSentenceActivity`. |
| `Apptividad.OzonoStation.Web.UI` (`RPAMonitorNEWController`) | Web MVC | Implementa el RPA Command Center (ver sección 18). |
| `Apptividad.Ozono.RPA.Resources` | Recursos | Mensajes localizados y textos del Core. |

**Bibliotecas de Activities especializadas.** La solución incluye además `SATServicesActivities`, `TerminalActivities`, `IBMDataManagerActivities`, `ArtificialIntelligenceActivities` y `Workflow.Activities`. De estas, solo `SATServicesActivities` aparece referenciada por algunos robots (flujos SAT). Las demás no aparecen referenciadas en los workflows de los robots; se consideran bibliotecas de capacidades específicas, no parte del flujo principal.

### 4.1 Dependencias internas relacionadas

El Core se apoya en un conjunto de proyectos y servicios internos. Los siguientes forman parte de la solución:

- `Apptividad.Ozono.DataContracts` (carpeta `RPA`): contratos que atraviesan las capas, entre ellos `RPAMessage`, `RPAInfoRequest`, `RPAInfoResponse`, `RPAWebModel`, `RPARequest`, `RPAResponse` y `RPARunningResponse`.
- `Apptividad.Ozono.DataModel`: `DataContext` (`OzonoProviderModelDataContext`) y clases generadas para los procedimientos almacenados.

Los siguientes se consumen a través de proxies o referencias y su implementación reside fuera del ámbito del Core:

- `Apptividad.Ozono.BusinessServiceProxy`: lectura y actualización de UDC.
- `AuthenticationServiceProxy` y `SecurityServiceProxy`: autenticación, SSO y autorización.
- `Apptividad.CrediQuick.*`: infraestructura de TimeToYes/CrediQuick, modelos, `CQCommand` y persistencia de análisis.
- `Apptividad.Ozono.FileService`: servicio de archivos usado indirectamente por paquetes y attachments.

<a id="5-flujo-end-to-end-de-una-solicitud-rpa"></a>

## 5. Flujo end-to-end de una solicitud RPA

### 5.1 Secuencia principal

```mermaid
sequenceDiagram
    autonumber
    participant U as Usuario/Sistema
    participant T as TimeToYes
    participant C as RPAIntegrationCommand
    participant S as RPAService
    participant D as Base de datos
    participant R as RPADroid Shell
    participant W as Workflow XAML
    participant X as Sistema externo

    U->>T: Inicia análisis o evento
    T->>C: Ejecuta Sentencia 11 con XMLRequest
    C->>C: Resuelve variables, UDC y ExtendedProperties
    C->>S: GetRPARunning / GetRPAStatusByIdServices
    C->>S: RegisterRPARequest
    S->>D: RPA_REQUEST_INSERT
    loop Polling del agente
        R->>S: GetRPAToProcess (RPA, UserId, ExtendedProperties)
        S->>D: RPA_TO_PROCESS_GET → RPA_TO_PROCESS_GET_ASYNC
    end
    S-->>R: Solicitud asignada + configuración
    R->>R: Crea Activity por reflexión
    R->>W: WorkflowInvoker.Invoke en hilo STA
    W->>X: Navegación, interacción y extracción
    X-->>W: Respuesta o error
    W->>S: InsertRPAResult / ClosingRPAProcessing
    S->>D: RPA_RESULT_INSERT + RPA_PROCESSING_CLOSING
    loop Polling de RegisterRPARequest
        S->>D: RPA_ISPROCESSING / RPA_RESULT_GET
    end
    S-->>C: RPAResponse
    C->>T: XMLResponse + mensajes + estado
    T-->>U: Continúa modelo y entrega resultado
```

Puntos clave:
- `RegisterRPARequest` prepara el XML operativo desde UDC, inserta la solicitud y llama a `WaitAndGetRPAResponse`.
- `WaitAndGetRPAResponse` consulta aproximadamente cada cinco segundos si la solicitud sigue procesándose.
- El agente obtiene trabajo por polling; TTY no realiza una llamada directa al navegador.
- La selección de trabajo entra por el procedimiento `RPA_TO_PROCESS_GET`, que delega el algoritmo de selección en `RPA_TO_PROCESS_GET_ASYNC` (ver sección 8.2).
- El workflow se ejecuta en un hilo **STA**, relevante para COM, WinForms, WebDriver y UI Automation.
- El resultado se persiste en `RPA_RESULT` antes de ser retornado a TTY. Del lado de TimeToYes, el resultado se consume mediante los sinónimos `RPA_RESULT` (que apunta a la vista `VW_RPA_RESULT` de la base Ozono) y `SYNONYM_OZONO_RPA_RESULT`, lo que permite correlacionar el resultado con la operación de análisis sin acoplar ambas bases directamente.

### 5.2 Estructura lógica del request

El XML que viaja en la columna `XMLREQUEST` usa como raíz `CQCommandParameterList` con un bloque `RPAParameters`. Los procedimientos de cola y selección leen valores concretos mediante XPath sobre esta estructura, por lo que su forma es estable y verificable.

```xml
<CQCommandParameterList>
  <RPAParameters>
    <RPAConfiguration>
      <RPAIdService>SERVICIO_RPA</RPAIdService>
    </RPAConfiguration>
    <ProcessIdentifiers>
      <row IDOPERATION="..." BATCHID="..." BATCHTYPE="..."
           CUSTOMERID="..." CREATEDDATE="..." USERID="usuario.analista"
           MODELID="..." />
    </ProcessIdentifiers>
    <RPAQueryParameters>
      <row ID="..." TYPEID="..." USERID="usuario.analista"
           TIMEOUT_SECONDS="..." BATCHTYPE="..." />
    </RPAQueryParameters>
    <ExtendedProperties>
      <RpaRequestFilters>
        <ROW Path="(/CQCommandParameterList/RPAParameters/RPAConfiguration/RPAIdService/node())[1]"
             Operator="EQUALS" Value="SERVICIO_RPA" />
      </RpaRequestFilters>
    </ExtendedProperties>
  </RPAParameters>
</CQCommandParameterList>
```

- **RPAConfiguration/RPAIdService:** identifica el servicio RPA requerido; es la clave que usa el filtro de seguridad por roles.
- **ProcessIdentifiers/row:** correlación de negocio (operación, lote, cliente, usuario y modelo) como atributos de la fila.
- **RPAQueryParameters/row:** datos funcionales que el robot necesita, incluidos `TIMEOUT_SECONDS` y el identificador de proceso.
- **ExtendedProperties/RpaRequestFilters:** reglas dinámicas para que una instancia tome únicamente las solicitudes compatibles (ver sección 14.5).

> **Nota sobre `USERID`.** El atributo `USERID` aparece tanto en `ProcessIdentifiers/row` como en `RPAQueryParameters/row`. Su valor debe corresponder al usuario analista real de la operación, porque el filtro de seguridad por roles del procedimiento de selección deriva de él los roles autorizados para el servicio. Una solicitud con un `USERID` cuyos roles no incluyan el servicio no será tomada por ninguna instancia, aun cuando existan instancias en ejecución.

### 5.3 Ciclos de estados por tabla

No existe un único ciclo de estados global. En el dominio RPA intervienen cuatro tablas con **ciclos independientes**, cada uno con su propia responsabilidad. Algunas comparten el nombre de un valor —por ejemplo `RUNNING` o `PROCESSING`— pero ese nombre **no significa lo mismo** en cada tabla ni pertenece al mismo ciclo. Esta sección documenta los cuatro ciclos por separado y cierra con las relaciones que sí están demostradas entre ellos.

Cada ciclo se sustenta en la estructura (DDL) de su tabla, en los procedimientos almacenados que la modifican desde `RpaProcess` y en los valores realmente presentes en operación.

#### 5.3.1 `RPA` — ciclo de la instancia (agente)

La tabla `RPA` registra cada instancia de robot por nombre (`RPA_NAME`). Su estado reside en la columna `STATUS`.

- **Valores persistidos:** `RUNNING` (instancia activa y disponible), `BUSY` (instancia activa procesando una solicitud), `CLOSED` (cerrada) y `STOPPED` (detenida). Los cuatro son valores vigentes y en uso.
- **Quién lo escribe:** el estado lo mantiene el Shell mediante `RPA_INSERT`, que opera como *upsert* (alta o actualización por nombre). Lo invoca `RPAHeartBeat.InsertRPAStatusByName` desde dos orígenes: el hilo de latido del Shell (`RPADroid.RPAMonitorRoomRequestTask`, cada `RPA_MONITOR_ROOM_HEARTBEAT_INTERVAL` segundos, 10 de forma predeterminada) y `UpdateProgressRPATask`, que se ejecuta en cada actividad del workflow. El procedimiento `RPA_STATUSBYNAME_UPDATE` existe en el código pero no tiene invocadores. Las consultas de disponibilidad usan `RPA_RUNNING_LIST_GET`.
- **`BUSY` — instancia ocupada (estado vigente y en uso):** desde la versión 3.1.0.1, la instancia escribe `BUSY` en `dbo.RPA` a través de `RPA_INSERT` en el momento en que toma una solicitud y `RUNNING` cuando la libera (clase `RPAUtils`; desde la versión 3.1.0.2, `RPAInstanceWorker`). Mientras la atiende, renueva el aviso cada `HeartBeatTimeOut / 2` segundos, y `UpdateProgressRPATask` (clase `RPAUtils`) lo refresca en cada actividad del workflow. Es un estado funcional del ciclo de la instancia: la verificación de disponibilidad previa al encolado considera disponibles tanto `RUNNING` como `BUSY` (UDC `RPA_STATUS_AVAILABLE`, por defecto `RUNNING,BUSY`), y el monitoreo por Shell lista las instancias en `RUNNING` o `BUSY`. Que un muestreo puntual capte `BUSY` depende de cuántas instancias estén procesando en ese instante.
- **Estado calculado (no persistido):** además del valor de `STATUS`, la capa de monitoreo deriva en memoria un estado de presentación (`STARTING`, `RUNNING`, `WARNING`, `CLOSED`) combinando `STATUS` con la antigüedad de `LAST_SEARCH_TO_PROCESS` frente al umbral del UDC `VALIDATE_SECONDS_TO_SHELL_RUN`. Estos valores **no se guardan** en la columna; son una lectura derivada para el Command Center. `WARNING` solo existe como valor calculado, mientras que `STARTING` es además el estado inicial que `RPA_INSERT` asigna en el primer alta (transitorio; pasa a `RUNNING` en el siguiente latido).

```mermaid
stateDiagram-v2
    [*] --> RUNNING: RPA_INSERT (upsert, vía heartbeat)
    RUNNING --> BUSY: toma una solicitud (UpdateProgressRPATask)
    BUSY --> RUNNING: termina la solicitud
    RUNNING --> STOPPED: el Shell reporta detención
    BUSY --> STOPPED: el Shell se detiene
    RUNNING --> CLOSED: inactividad mayor que VALIDATE_SECONDS_TO_SHELL_RUN
    CLOSED --> RUNNING: la misma instancia vuelve a buscar trabajo
    STOPPED --> [*]
    note right of RUNNING
      RUNNING / BUSY / CLOSED / STOPPED se
      persisten en RPA.STATUS. WARNING solo lo
      calcula el monitoreo a partir de
      LAST_SEARCH_TO_PROCESS; no se escribe en la columna.
    end note
```

El Shell escribe `RUNNING`/`BUSY` mientras late y `STOPPED` al cerrarse. El procedimiento `RPA_INSERT` es un *upsert* por nombre que, además de fijar `STATUS`, actualiza `LAST_SEARCH_TO_PROCESS = GETDATE()` (la marca de actividad o *keepalive*); en el primer alta de una instancia asigna `STATUS = 'STARTING'` por defecto. El mismo procedimiento realiza mantenimiento de estado: marca `CLOSED` las instancias cuyo último sondeo superó el umbral del UDC `VALIDATE_SECONDS_TO_SHELL_RUN` y `RUNNING` las recientes. Por tanto, `CLOSED` es tanto un valor persistido (por ese mantenimiento) como un valor que el monitoreo puede rederivar.
Desde la versión 3.1.0.1, `RPA_INSERT`, `RPA_RUNNING_LIST_GET` y el disparador `TRG_RPA` no reactivan los estados finales: `STOPPED` y `CLOSED` solo cambian cuando el Shell los actualiza de forma explícita, y el disparador tampoco reactiva `BUSY` al registrar una instancia nueva. La única excepción es una fila cerrada por inactividad, que vuelve a `RUNNING` cuando la misma instancia consulta de nuevo la cola. Cada instancia se registra con el nombre de la sesión del Shell, de modo que una sesión nueva crea sus propias filas.

#### 5.3.2 `RPA_MONITOR_ROOM_RPASHELL` — ciclo del latido (heartbeat) del Shell

Esta tabla registra el latido del RPADroid Shell. Cada latido inserta o actualiza una fila por `USERNAME` + `USERPC` mediante `RPA_MONITOR_ROOM_RPASHELL_INSERT`, con el usuario, el equipo, la IP, la versión, la lista de servicios y una columna `STATUS`. El Command Center la consulta con `RPA_MONITOR_ROOM_RPASHELL_GET` (por estado), `_GET_PAGINATION` y `_GET_HISTORICAL`.

- **Valores persistidos:** `RUNNING` (Shell vivo) y `STOPPED` (Shell detenido).
- **Naturaleza del ciclo:** es un registro por latido; el estado vigente de un Shell es el de su último latido. La sucesión de latidos refleja la vitalidad del proceso.
- **Caducidad automática:** las consultas del Command Center (`RPA_MONITOR_ROOM_RPASHELL_GET` y `RPA_MONITOR_ROOM_RPASHELL_GET_PAGINATION`) marcan `STOPPED` los Shells cuyo último latido superó el tiempo de espera del UDC `RPA_MONITOR_ROOM_HEARTBEAT_TIMEOUT` (por defecto 30 s) más el margen del UDC `RPA_MONITOR_ROOM_ACTION_EXTRA_MARGIN` (40 s si el UDC no existe). El estado `STOPPED` no requiere un latido explícito de detención: se deriva por caducidad del latido. Además, el cierre del Shell registra un solo `STOPPED`.
- **Advertencia de nomenclatura:** `RUNNING`/`STOPPED` coinciden en nombre con los de la tabla `RPA`, pero pertenecen a un ciclo distinto. Aquí describen la vitalidad del **proceso Shell**; en `RPA` describen el estado del **agente lógico**. No deben tratarse como el mismo estado.

```mermaid
stateDiagram-v2
    [*] --> RUNNING: RPA_MONITOR_ROOM_RPASHELL_INSERT (latido con Shell vivo)
    RUNNING --> STOPPED: latido caduca (HEARTBEAT_TIMEOUT + EXTRA_MARGIN) o cierre del Shell
    STOPPED --> RUNNING: nuevo latido con Shell vivo
```

#### 5.3.3 `RPA_REQUEST` — ciclo de la solicitud

`RPA_REQUEST` es el registro maestro e histórico de cada solicitud. Su estado combina la columna de texto `STATUS_ROW` con la bandera booleana `PROCESSING`.

- **Valores de `STATUS_ROW`:** `WAITING_TO_PROCESS` (registrada), `PROCESSING` (en atención), `COMPLETE` (cerrada) y `CANCELED FROM RPA COMMAND CENTER BY <usuario>` (cancelada manualmente desde el Command Center).
- **Transiciones y procedimientos:** `RPA_REQUEST_INSERT` crea la solicitud en `WAITING_TO_PROCESS`; la asignación la lleva a `PROCESSING`; `RPA_PROCESSING_CLOSING` la cierra en `COMPLETE`. `RPA_REQUEST_RELEASE` y `RPA_REQUEST_REACTIVATE` devuelven a la cola las solicitudes retenidas.
- **Desenlace separado del estado:** la solicitud se cierra como `COMPLETE` con independencia del resultado del robot. El éxito o el error se guardan en `RPA_RESULT` (`ISSUCCESSFUL`, `USERMESSAGE`, `TECHNICALMESSAGE`), no en `STATUS_ROW`.
- **`PROCESSING` como bandera operativa:** es independiente de `STATUS_ROW` y sirve como control de toma. En operación puede quedar desincronizada; por ello el estado funcional de la solicitud debe leerse de `STATUS_ROW`.

```mermaid
stateDiagram-v2
    [*] --> WAITING_TO_PROCESS: RPA_REQUEST_INSERT
    WAITING_TO_PROCESS --> PROCESSING: asignación (PROCESSING = 1)
    PROCESSING --> COMPLETE: RPA_PROCESSING_CLOSING
    PROCESSING --> WAITING_TO_PROCESS: RPA_REQUEST_RELEASE / RPA_REQUEST_REACTIVATE
    WAITING_TO_PROCESS --> CANCELED: cancelación desde Command Center
    PROCESSING --> CANCELED: cancelación desde Command Center
    COMPLETE --> [*]
    CANCELED --> [*]
    note right of COMPLETE
      El éxito o el error se registran en
      RPA_RESULT.ISSUCCESSFUL, no en STATUS_ROW.
    end note
```

#### 5.3.4 `RPA_TO_PROCESS` — ciclo de la cola de trabajo

`RPA_TO_PROCESS` es la cola de trabajo pendiente. Comparte columnas con `RPA_REQUEST` (`STATUS_ROW`, `PROCESSING`), pero cada fila representa un elemento **de cola**, no el histórico de la solicitud.

- **Alta en la cola:** el trigger `TRG_RPA_REQUEST` copia cada solicitud nueva con `PROCESSING = 0` y `STATUS_ROW = 'WAITING_TO_PROCESS'`.
- **Toma:** `RPA_TO_PROCESS_GET` selecciona la siguiente fila y la marca `PROCESSING = 1` / `STATUS_ROW = 'PROCESSING'`. Al cerrar, `RPA_PROCESSING_CLOSING` elimina la fila de la cola.
- **Valores:** `WAITING_TO_PROCESS` y `PROCESSING`. Las filas `COMPLETE` retenidas en la cola por la política de purga de cada base y las filas atascadas en `PROCESSING` sin una instancia activa que las drene son anomalías operativas, no estados adicionales del ciclo.

```mermaid
stateDiagram-v2
    [*] --> WAITING_TO_PROCESS: TRG_RPA_REQUEST (PROCESSING = 0)
    WAITING_TO_PROCESS --> PROCESSING: RPA_TO_PROCESS_GET (PROCESSING = 1)
    PROCESSING --> [*]: RPA_PROCESSING_CLOSING (elimina la fila)
```

#### 5.3.5 Relaciones demostradas entre los ciclos

Los cuatro ciclos son independientes, pero participan en la misma operación. Solo se documentan las relaciones respaldadas por el trigger, los procedimientos y los registros.

- **Solicitud ↔ cola.** Cada fila de `RPA_REQUEST` origina, vía el trigger `TRG_RPA_REQUEST`, una fila en `RPA_TO_PROCESS`. La toma (`RPA_TO_PROCESS_GET`) marca `STATUS_ROW = 'PROCESSING'` en **ambas** tablas; el cierre (`RPA_PROCESSING_CLOSING`) elimina la fila de la cola y deja la solicitud en `COMPLETE`. La cola es transitoria; la solicitud permanece como histórico.
- **Solicitud ↔ resultado.** Al finalizar, `RPA_RESULT_INSERT` guarda el desenlace en `RPA_RESULT`. El estado `COMPLETE` de la solicitud es independiente del éxito (`ISSUCCESSFUL`).
- **Instancia ↔ latido.** Una misma máquina Shell actualiza `RPA` (agente) y `RPA_MONITOR_ROOM_RPASHELL` (latido). Ambos pueden mostrar `RUNNING` a la vez, pero describen cosas distintas: el agente lógico y la vitalidad del proceso.
- **Instancia ↔ latido y disponibilidad.** La vitalidad de la instancia (`RPA.STATUS` y `LAST_SEARCH_TO_PROCESS`) la mantiene el mecanismo de latido: el hilo `RPADroid.RPAMonitorRoomRequestTask` y `UpdateProgressRPATask` invocan `RPA_INSERT` (upsert). Ese estado es el que consultan las verificaciones de disponibilidad previas al encolado (`GetRPARunning` → `RPA_RUNNING_LIST_GET`). La actualización de `LAST_SEARCH_TO_PROCESS` sucede dentro del procedimiento (inferencia).

<a id="6-capa-timetoyes-y-rpaintegrationcommand"></a>

## 6. Capa TimeToYes y RPAIntegrationCommand

### 6.1 Responsabilidad

`RPAIntegrationCommand` hereda de `CQCommandDataSource` y adapta el motor TTY al servicio RPA. No opera el navegador; prepara, valida y consume.

- Obtener XML request desde la sentencia o configuración predeterminada.
- Resolver variables del contexto y propiedades dinámicas.
- Leer UDC de definición, seguridad, timeout, respuesta y notificaciones.
- Validar `IdService` y `EXECUTE_RPA_SERVICE`.
- Consultar agentes activos y cantidad de requests pendientes.
- Registrar solicitud mediante `RegisterRPARequest`.
- Aplicar expiración y clonación de resultados previos.
- Normalizar `XMLRESPONSE`, `UserMessage`, `TechnicalMessage` y estado.
- Enviar alertas cuando no hay agentes o falla el servicio.
- Registrar trazas cuando `RPA_SERVICE_DEBUG_ENABLE` está activo.

### 6.2 Disponibilidad y timeout

TTY verifica disponibilidad antes de registrar el request. Un agente `RUNNING` puede estar ocupado y la existencia de una instancia no garantiza atención inmediata.

| Capa | Parámetro | Efecto |
|---|---|---|
| Sentencia/TTY | `TIMEOUT_SECONDS` | Tiempo lógico de la operación de modelo. |
| RPAService | `WaitingInterval` | Cantidad de ciclos de polling; cada ciclo utiliza aproximadamente cinco segundos. |
| RPADroid | `TimeOutTimeSeconds` | Tiempo máximo del workflow en el hilo. |
| Activity | `WAIT_ACTIVITY_TIMEOUT_SECONDS` | Tiempo base de operaciones individuales. |
| Sitio externo | reintentos/esperas UDC | Tiempo de navegación, captcha, sesión o diálogo. |

Los timeouts deben dimensionarse de afuera hacia adentro: consumidor > servicio > workflow > Activity. Una configuración incoherente puede hacer que TTY expire mientras el robot continúa procesando.

### 6.3 Expiración y clonación

El Core puede reutilizar resultados exitosos existentes mediante UDC `[SERVICIO]_RPA_RESULTVALIDATION` y políticas de expiración.

```mermaid
flowchart TD
    A[Nueva invocación] --> B[Buscar resultado candidato]
    B --> C{Dentro de vigencia?}
    C -- No --> F[Registrar nueva solicitud]
    C -- Sí --> D{Cumple XPath de validación?}
    D -- No --> F
    D -- Sí --> E[Clonar resultado y correlacionar]
    E --> G[Retornar sin ejecutar navegador]
    F --> H[Procesamiento normal]
```

<a id="7-capa-wcf-contratos-implementacion-proxy-y-api"></a>

## 7. Capa WCF: contratos, implementación, proxy y API

### 7.1 Componentes

| Componente | Rol | Detalle |
|---|---|---|
| `IRPAService` (proyecto `RPAServiceContracts`) | Contrato interno | Define 42 operaciones con `[OperationContract]` en `IRPAService.cs`. |
| `RPAImpl.RPAService` (proyecto `RPAImpl`) | Implementación | Clase `Apptividad.Ozono.RPAImpl.RPAService : IRPAService` con `[ServiceBehavior(ConcurrencyMode.Multiple, InstanceContextMode.PerCall, IncludeExceptionDetailInFaults = true)]`. Delega toda la lógica en `Apptividad.Ozono.RPA.RpaProcess`. |
| `RPAService.svc` (proyecto `RPAService`) | Host WCF | Proyecto de publicación que activa la clase `RPAImpl.RPAService`. Incluye `Web.config` con el binding `WSHttpBinding_IRPAService` y transformaciones por ambiente. |
| `RPAServiceProxy.RPA` | Wrapper cliente | Clase `RPA` en `RPAServiceProxy\RPA.cs`; crea el cliente, invoca la operación y ejecuta `Abort()` ante excepción. Contrato `RPAServiceReference.IRPAService`. |
| `Apptividad.Ozono.RPA.Api.RPA` | Fachada reducida | Expone eco, pruebas, registro de request, agentes y respuestas. |

### 7.2 Concurrencia y estado

El servicio es por llamada y admite concurrencia múltiple. El código advierte que no deben mantenerse variables globales de estado en el servicio. La fuente de verdad es la base de datos y los objetos de request/response.

- Las operaciones deben ser reentrantes o aislar su estado.
- Los clientes WCF deben cerrar o abortar correctamente el canal.
- Los bindings, AppPool/IIS y SQL deben dimensionarse para llamadas largas.
- `IncludeExceptionDetailInFaults = true` facilita diagnóstico, pero debe revisarse en producción.

### 7.3 Agrupación funcional de operaciones

| Grupo | Cantidad | Propósito |
|---|---:|---|
| Catálogo, seguridad y estado de agentes | 5 | Resolver roles, privilegios, entidades y estado nominal. |
| Ciclo de vida de solicitudes y resultados | 12 | Registrar, tomar, cerrar, consultar, liberar, reactivar, expirar y clonar. |
| Diagnóstico y configuración | 2 | Validar endpoint, logging, Watchman y correo. |
| Histórico, paginación y administración de cola | 8 | Consultar históricos, paginar, contar y liberar. |
| Monitoreo, heartbeat y control remoto | 10 | Consultar agentes, heartbeat y acciones del Command Center. |
| Versionado de RPADroid Shell | 5 | Registrar, validar, actualizar y listar paquetes/versiones. |

<a id="8-persistencia-cola-y-procedimientos-almacenados"></a>

### 7.4 Diferencia entre servicio WCF interno, proxy y fachada API

El término **API** no representa una tecnología única dentro de esta solución:

| Elemento | Interfaz técnica | Consumidores principales | Observación |
|---|---|---|---|
| `IRPAService` / `RPAService.svc` | Contrato WCF con operaciones SOAP según el binding configurado | TTY, RPADroid Shell, Command Center y servicios internos | Es la superficie completa del dominio RPA. |
| `RPAServiceProxy` | Cliente WCF generado y encapsulado | Código .NET interno | Gestiona creación del canal y `Abort()` cuando la llamada falla. |
| `Apptividad.Ozono.RPA.Api.IRPA` | Servicio WCF con `WebInvoke` JSON para `echo` y `TestConfiguration`, más operaciones de contrato | Integradores o consumidores que requieren una fachada reducida | No debe asumirse que toda la solución sea REST; solo ciertas operaciones declaran URI y formato JSON. |
| Procedimientos almacenados | Interfaz SQL interna | `RpaProcess` y procesos autorizados | Constituyen una API de persistencia, no una API HTTP. |

Por tanto, **WCF** es el framework de comunicación, **SOAP/HTTP o WebInvoke/JSON** son posibles formas de transporte/exposición, y el **proxy** es el cliente .NET que abstrae el canal. Los archivos de configuración (`RPAServiceProxy\app.config` y `RPAService\Web.config` con sus transformaciones por ambiente) definen el binding `WSHttpBinding_IRPAService`; los protocolos, la seguridad de transporte y los tamaños máximos concretos dependen del ambiente y deben confirmarse en el `*.config` correspondiente.

## 8. Persistencia, cola y procedimientos almacenados

### 8.1 Modelo lógico de datos

```mermaid
erDiagram
    RPA ||--o{ RPA_REQUEST : atiende
    RPA_REQUEST ||--o| RPA_TO_PROCESS : encola
    RPA_TO_PROCESS ||--o| RPA_PROCESSING : bloquea
    RPA_REQUEST ||--o| RPA_RESULT : produce

    RPA {
        bigint ID PK
        nvarchar RPA_NAME
        varchar STATUS
        datetime LAST_SEARCH_TO_PROCESS
        xml EXTENDEDPROPERTIES
    }
    RPA_REQUEST {
        bigint ROWID PK
        bigint REQUESTID PK
        datetime TIMESTAMP
        nvarchar USERID
        varchar STATUS_ROW
        nvarchar RPA
        int PRIORITY
        bit PROCESSING
        xml XMLREQUEST
        xml XMLRESPONSE
        xml EXTENDEDPROPERTY
        datetime UPDATEDDATE
    }
    RPA_TO_PROCESS {
        bigint ROWID PK
        bigint REQUESTID PK
        datetime TIMESTAMP
        varchar STATUS_ROW
        nvarchar USERID
        nvarchar RPA
        int PRIORITY
        bit PROCESSING
        xml XMLREQUEST
        xml EXTENDEDPROPERTY
        datetime UPDATEDDATE
    }
    RPA_PROCESSING {
        bigint ROWID PK
        bigint REQUESTID PK
        datetime TIMESTAMP
        nvarchar RPA
    }
    RPA_RESULT {
        bigint ROWID
        bigint REQUESTID
        nvarchar IDSERVICE
        nvarchar USERID
        nvarchar RPA
        datetime QUERYDATE
        datetime INITIALTIME
        datetime FINALTIME
        xml XMLREQUEST
        xml XMLRESPONSE
        xml XMLRESULT
        bit ISCLONED
        bit ISSUCCESSFUL
        nvarchar USERMESSAGE
        nvarchar TECHNICALMESSAGE
    }
```

La estructura anterior corresponde al esquema (DDL) de las tablas. Cada tabla cumple un rol distinto y complementario:

- **`RPA_REQUEST`** conserva el registro maestro de cada solicitud. Su clave es la pareja `ROWID` (identidad autoincremental) y `REQUESTID` (identificador de la operación de negocio).
- **`RPA_TO_PROCESS`** es la cola de trabajo pendiente. Comparte clave con `RPA_REQUEST` y es la tabla que consultan las instancias para tomar trabajo.
- **`RPA_PROCESSING`** es una tabla de control que evita que dos instancias tomen la misma solicitud. Se inserta al asignar y se elimina al cerrar el procesamiento.
- **`RPA_RESULT`** almacena el resultado final: `ISSUCCESSFUL`, `XMLRESULT`, `USERMESSAGE`, `TECHNICALMESSAGE` y las marcas de tiempo `INITIALTIME`/`FINALTIME`. `ISCLONED` indica si el resultado se reutilizó de una ejecución previa.
- **`RPA`** es el registro de instancias. Cada fila representa una instancia por nombre (`RPA_NAME`), su `STATUS` y sus `EXTENDEDPROPERTIES` de filtrado.

> **Nota.** La tabla `RPA_REQUEST` no contiene una columna `IDSERVICE`; el servicio requerido viaja dentro de `XMLREQUEST`, en `RPAConfiguration/RPAIdService`. Solo `RPA_RESULT` materializa `IDSERVICE` como columna.

### 8.2 Funciones de la cola

- **Registro:** `RPA_REQUEST_INSERT` inserta la solicitud únicamente en `RPA_REQUEST` con prioridad, estado inicial `WAITING_TO_PROCESS`, XML de configuración y propiedades extendidas. El trigger `TRG_RPA_REQUEST` (AFTER INSERT sobre `RPA_REQUEST`) copia automáticamente la fila a la cola `RPA_TO_PROCESS` con `PROCESSING = 0`.
- **Selección:** la instancia llama a `RPA_TO_PROCESS_GET`, que recibe el nombre de la instancia, el usuario y sus `ExtendedProperties`, y delega la selección en `RPA_TO_PROCESS_GET_ASYNC` (descrito abajo).
- **Asignación:** al seleccionar una fila, el procedimiento la marca `PROCESSING = 1` y `STATUS_ROW = 'PROCESSING'` en `RPA_TO_PROCESS` y `RPA_REQUEST`, e inserta la pareja `ROWID`/`REQUESTID` en `RPA_PROCESSING` para impedir una segunda toma.
- **Finalización:** `RPA_RESULT_INSERT` guarda el resultado y `RPA_PROCESSING_CLOSING` actualiza el request y elimina el registro de `RPA_TO_PROCESS` y `RPA_PROCESSING`.
- **Liberación/reactivación:** `RPA_REQUEST_RELEASE` y `RPA_REQUEST_REACTIVATE` devuelven solicitudes bloqueadas o las reabren; existe además un job `REACTIVATE_RPA_REQUEST`.
- **Limpieza:** Command Center cancela solicitudes antiguas y conserva histórico en `RPA_REQUEST_HISTORICAL`.
- **Consulta:** filtros, paginación, conteos por servicio e histórico.

**Algoritmo de selección (`RPA_TO_PROCESS_GET_ASYNC`).** El procedimiento aplica, en orden, los siguientes criterios sobre `RPA_TO_PROCESS`:

1. **Estado y ventana temporal.** Considera únicamente filas con `STATUS_ROW = 'WAITING_TO_PROCESS'` y `TIMESTAMP` dentro de una ventana reciente. Ambos valores provienen del UDC `OZONO_RPA_CONFIG` (`PARAMETROS_RPA_TO_PROCESS` y `PARAMETROS_RPA_TO_PROCESS_FILTER`).
2. **Orden de atención.** Ordena por `TIMESTAMP DESC, PRIORITY DESC, ID ASC, TYPEID ASC`. La prioridad de una solicitud que superó su `TIMEOUT_SECONDS` se reduce a `-1`.
3. **Horario de masivos.** El procedimiento `GET_TYPE_TO_PROCESS_NEXTID` define si en ese momento solo se atienden solicitudes individuales o también lotes (`BATCHTYPE`).
4. **Filtros de la instancia (`ExtendedProperties`).** Convierte los `RpaRequestFilters` recibidos en condiciones sobre `XMLREQUEST`, evaluando `Path`, `Operator` (`EQUALS` → `IN`, `NOT_EQUALS` → `NOT IN`) y `Value`. También excluye las solicitudes que corresponden a los filtros de **otras** instancias en ejecución, para no tomar trabajo dirigido a ellas.
5. **Seguridad por roles.** A partir del usuario (`GET_ROLES_BY_USERNAME`), obtiene sus roles y exige que el `RPAIdService` de la solicitud figure entre los servicios permitidos para esos roles en el UDC `OZONO_RPA_SECURITY_CONFIG` (`UDCVALUEA` = servicio, `UDCVALUEB` = roles autorizados). El comodín `*` habilita todos los servicios.
6. **Anti-duplicado y concurrencia.** Descarta filas ya presentes en `RPA_PROCESSING` y protege la sección crítica con `sp_getapplock`. El número de hilos concurrentes lo define el UDC `RPA_TO_PROCESS_THREAD` (valor por defecto 4).
7. **Registro de la instancia.** Como último paso llama a `RPA_INSERT` para registrar o actualizar la instancia solicitante en la tabla `RPA`.

### 8.3 Idempotencia y correlación

- `RequestId`: operación o consumo de negocio.
- `RowId`: identificador interno de la cola.
- `IdService`: tipo de robot requerido.
- `RPA`: instancia que tomó el trabajo.
- `TaskId`: tarea local dentro del Shell.
- `UserId`, `ModelId`, `BatchId`, `BatchType` y `CustomerId`: dimensiones de negocio.

Para evitar duplicados, el consumidor debe usar un `RequestId` estable y el Core debe validar requests existentes, clonación y estados antes de insertar o reactivar.

<a id="9-rpadroid-shell-y-gestor-de-tareas"></a>

## 9. RPADroid Shell y gestor de tareas

### 9.1 Naturaleza del componente

`Apptividad.Ozono.RPA.UI.exe` es una aplicación Windows Forms que hospeda el runtime RPA en la máquina de ejecución.

- Login y validación de credenciales/SSO.
- Carga de privilegios, servicios y configuración del perfil.
- Inicio y detención de instancias por `IdService`.
- Gestión de tareas normales y KeepAlive.
- Visualización de logs, navegadores, settings y estado.
- Recuperación de requests pendientes.
- Ejecución de workflows por reflexión.
- Heartbeat hacia Monitor Room.
- Recepción de acciones remotas del Command Center.
- Envío de logs, capturas y mensajes.
- Validación y actualización de versión del Shell.
- Códigos de salida por causa cuando inicia sin intervención.
- Recuperación automática de instancias y supervisión externa, habilitadas por UDC.
- Registro del motivo de cierre y de los eventos de la sesión de Windows.

### 9.2 Inicio de una instancia

```mermaid
flowchart TD
    A[Usuario inicia RPADroid Shell] --> B[Login y seguridad]
    B --> C[Cargar perfil, roles y servicios]
    C --> D[Construir ExtendedProperties]
    D --> E[Iniciar IdService]
    E --> F[Crear worker y TaskModel]
    F --> G[Buscar request compatible]
    G --> H{Hay request?}
    H -- No --> G
    H -- Sí --> I[Crear RPAMessage]
    I --> J[Crear Activity por AssemblyClassName]
    J --> K[WorkflowInvoker en hilo STA]
    K --> L[Actualizar UI, heartbeat y progreso]
    L --> M[Persistir resultado y cerrar tarea]
    M --> G
```

### 9.3 Reflexión y carga del workflow

`TaskManager` utiliza `ASSEMBLY_CLASS_NAME`:

1. Valida formato `Clase, Ensamblado`.
2. Usa `Activator.CreateInstance(assemblyName, typeName).Unwrap()`.
3. Confirma que el objeto sea `System.Activities.Activity`.
4. Busca la propiedad `rpaMessage` y le inyecta `InArgument<RPAMessage>`.
5. Invoca `WorkflowInvoker.Invoke` en un hilo STA.

Esto permite desplegar nuevos workflows sin modificar el Shell, siempre que el ensamblado exista y la UDC apunte a la clase correcta.

### 9.4 Modelo de tareas

| Tipo | Comportamiento | Uso |
|---|---|---|
| **Normal** | Toma un request, ejecuta, persiste y finaliza. | Consultas o transacciones independientes. |
| **KeepAlive** | Conserva navegador/sesión y atiende múltiples requests. | Autenticación costosa, certificado o sesión persistente. |
| **Acción Monitor Room** | Ejecuta una orden remota sobre Shell o tarea. | Reinicio, cancelación, logs, captura o mensaje. |

### 9.5 Hilos y cancelación

El Shell combina `BackgroundWorker`, `Thread`, `Task`, eventos de progreso y banderas de cancelación. El workflow se ejecuta en un hilo separado y el código puede usar abortado abrupto al exceder timeout.

- `Thread.Abort` puede dejar COM, archivos o sesiones inconsistentes.
- La mezcla de modelos de concurrencia aumenta la complejidad.
- WebDriver, COM y UI deben crearse y liberarse en contexto apropiado.
- Recovery debe cerrar navegador, liberar request y limpiar sesiones guardadas.

### 9.6 Inicio de sesión desatendido y códigos de salida

Cuando el Shell se inicia sin una persona frente al equipo, por ejemplo desde el BAT de reinicio, inicia sesión en los servicios de Apptividad sin mostrar mensajes que esperen una respuesta. Si no lo logra, termina con un código de salida que identifica la causa. Así, el BAT de reinicio puede informar el motivo sin revisar el log. Esta funcionalidad está disponible desde la versión 3.1.0.2.

| Código | Causa | Comportamiento |
|---:|---|---|
| 0 | La sesión terminó al cerrarse la ventana. | Terminación normal. |
| 10 | Los servicios rechazaron las credenciales o la configuración de la cuenta del RPA no es válida. | No reintenta, porque repetir una contraseña rechazada consume los intentos de la cuenta. |
| 11 | El servicio de autenticación o los servicios de la sesión no respondieron. | Reintenta y termina al agotar los intentos. |
| 12 | Se alcanzó el límite de RPA activos (UDC `MAXIMO_RPA_ACTIVOS`). | Reintenta, porque el límite puede liberarse, y termina al agotar los intentos. |
| 13 | La autenticación funcionó, pero no se pudo abrir la ventana del Shell. | No consume intentos de autenticación. |
| 14 | Error durante una sesión interactiva. | Es el único caso que muestra un aviso, porque hay una persona frente al equipo. |

El número de intentos lo define el parámetro `Ozono.RPALogin.MaxAttemptQuantity` del archivo `Apptividad.Ozono.RPA.UI.exe.config` (5 de forma predeterminada), con 30 segundos entre intentos. Cada intento fallido queda en el log con su causa y el código de salida (`ExitCode=`).

### 9.7 Estado de las instancias

Desde la versión 3.1.0.1, la instancia informa `BUSY` en el momento en que toma una solicitud y `RUNNING` cuando la libera. Mientras atiende una solicitud, renueva su aviso de actividad cada `HeartBeatTimeOut / 2` segundos (15 s con la configuración predeterminada), aunque un paso del workflow dure más.

En la versión 3.1.0.2, esta lógica pasa de `RPAUtils` a la clase `RPAInstanceWorker`, que centraliza el hilo y el canal de comunicación (`BackgroundWorkerChannel`) de cada instancia con la interfaz del Shell. `RPAInstanceWorker` también distingue si una cancelación la pidió el usuario o el sistema; por ejemplo, una falla al abrir el navegador es una cancelación del sistema. Al cerrar el Shell, cada instancia queda en `STOPPED`, y una instancia cancelada a los pocos segundos de iniciar se cierra sin volver a aparecer en ejecución. El ciclo de estados resultante se describe en la sección 5.

### 9.8 Recuperación automática de instancias KeepAlive

Cuando el sistema cancela una instancia KeepAlive por una causa recuperable, como una falla al abrir el navegador, el Shell puede volver a crearla sin intervención. La función se controla con el UDC `SHELL_REBOOT_AFTER_CANCELLATION` (desactivado de forma predeterminada) y está disponible desde la versión 3.1.0.2.

- Solo actúa sobre los servicios incluidos en la lista del UDC y nunca después de una cancelación pedida por el usuario.
- La espera antes de recuperar la instancia crece en cada intento: 30 s la primera vez, multiplicada por 2 en cada intento siguiente y con un máximo de 300 s.
- Cada servicio admite como máximo 4 recuperaciones en una ventana de 60 minutos.
- `RPARecoveryCoordinator` impide que coincidan dos recuperaciones del mismo servicio y no inicia recuperaciones mientras el Shell se está cerrando.

Los valores de cada parámetro están en la sección 14.

### 9.9 Vigilancia de actividad y supervisor externo

La vigilancia de actividad detecta instancias que dejan de avanzar y un Shell que deja de responder. Se controla con el UDC `SHELL_SUPERVISOR_ACTIVITY` (desactivado de forma predeterminada) y está disponible desde la versión 3.1.0.2. Funciona en dos niveles.

- **Vigilancia interna (`RPAActivityWatchdog`).** Un temporizador propio del Shell, independiente de la interfaz y de los workflows, revisa cada 60 s las instancias KeepAlive de los servicios configurados. Si una instancia pasa 15 minutos sin informar avances, la cancela y crea otra. Si un servicio se queda sin instancias más allá del período de gracia (5 minutos), crea una nueva. Cada servicio admite como máximo 3 reinicios en una ventana de 60 minutos.
- **Supervisor externo (`Apptividad.Ozono.RPA.Supervisor.exe`).** Es un proceso independiente, sin ventana, que el Shell inicia después de iniciar sesión. Observa el proceso del Shell y un archivo de latido que la vigilancia interna actualiza. Si el Shell termina sin un cierre ordenado, o si el latido deja de actualizarse durante el tiempo límite (como mínimo 300 s), el supervisor ejecuta la tarea programada de reinicio (`@RestartRPA`, configurable con el parámetro `Ozono.Supervisor.RestartTaskName`). Admite como máximo 3 reinicios por hora.

La vigilancia interna deja de actualizar el latido cuando la interfaz del Shell no responde o cuando una instancia detenida no termina después de cancelarla. De esa forma, el supervisor externo reinicia el Shell completo. Al cerrarse de forma ordenada, el Shell escribe una marca que le indica al supervisor que no debe reiniciarlo.

```mermaid
sequenceDiagram
    participant Shell as RPADroid Shell
    participant Vig as Vigilancia interna
    participant Sup as Supervisor externo
    participant Tarea as Tarea @RestartRPA

    Shell->>Sup: Iniciar con PID, archivo de latido y tarea
    loop Cada intervalo de vigilancia
        Vig->>Vig: Revisar avances de las instancias KeepAlive
        alt Instancia sin avance o servicio sin instancias
            Vig->>Shell: Cancelar y crear otra instancia
        end
        Vig->>Sup: Actualizar el archivo de latido
    end
    alt Shell termina sin cierre ordenado o el latido caduca
        Sup->>Tarea: Ejecutar la tarea de reinicio
        Tarea->>Shell: El BAT de reinicio vuelve a iniciar el Shell
    else Cierre ordenado del Shell
        Sup->>Sup: Terminar sin reiniciar
    end
```

**Cómo leerlo.** La vigilancia interna resuelve los problemas de una instancia sin detener el Shell. El supervisor externo actúa solo cuando el Shell completo deja de funcionar y delega el reinicio en la tarea programada, que ejecuta el BAT fuera del árbol de procesos del Shell.

Los archivos de latido (`RPASupervisor_<PID>.heartbeat`), de cierre ordenado (`RPASupervisor_<PID>.closed`) y el log del supervisor (`RPASupervisor.log`) se guardan en la carpeta `Ozono.RPACacheFolder` o, si no está configurada, en la carpeta del Shell. El supervisor termina con 0 cuando no pidió reinicio, 1 cuando ejecutó la tarea, 2 cuando recibió argumentos no válidos y 3 ante un error inesperado.

### 9.10 Motivo de cierre y eventos de la sesión de Windows

Cada vez que el Shell se cierra, registra en su log el motivo (`CloseReason`): cierre de la sesión o apagado de Windows (`WindowsShutDown`), uso del administrador de tareas (`TaskManagerClosing`), cierre desde la ventana (`UserClosing`) o cierre desde el propio Shell (`ApplicationExitCall`). También registra los cambios de la sesión de Windows: bloqueo, desbloqueo, desconexión y reconexión. Esta información permite saber por qué se detuvo el RPA sin revisar el equipo.

### 9.11 Sesión de Windows activa

El UDC `KEEP_ACTIVE_WINDOWS_SESSION` (desactivado de forma predeterminada) permite que el Shell mueva el puntero del mouse un píxel y lo regrese cuando la sesión lleva el tiempo configurado sin uso, sin hacer clic ni cambiar la ventana activa. Ayuda a que una política de inactividad no cierre una sesión **conectada**. Con la sesión desconectada o bloqueada, Windows rechaza el movimiento, el Shell lo registra y continúa; por lo tanto, no impide que una política cierre una sesión desconectada.

<a id="10-windows-workflow-foundation-xaml-y-maquinas-de-estados"></a>

## 10. Windows Workflow Foundation, XAML y máquinas de estados

### 10.1 Modelo de ejecución

Cada robot es una `Activity` raíz compilada desde XAML. Los XAML declaran:
- Argumentos `InArgument`, `OutArgument` e `InOutArgument`.
- Variables locales.
- Activities estándar: `Sequence`, `Assign`, `If`, `While`, `TryCatch`, `Throw`, `InvokeMethod` y `StateMachine`.
- Activities personalizadas del Core.
- Expresiones C# mediante `Microsoft.CSharp.Activities`.
- Referencias de ensamblado necesarias para compilación y diseño.

### 10.2 Convención de argumentos

| Dirección | Convención | Semántica |
|---|---|---|
| Entrada | `InNombre` | Consume un valor. |
| Salida | `OutNombre` | Produce un valor. |
| Entrada/salida | `InOutNombre` | Comparte y modifica un valor. |
| Opcional | sufijo `OPTIONAL` | Puede omitirse y requiere valor seguro. |

### 10.3 Patrón de máquina de estados

```mermaid
stateDiagram-v2
    [*] --> Init
    Init --> GetWork: Success
    Init --> Recovery: Error / FatalError
    GetWork --> Process: Success
    GetWork --> SetStatus: Error
    GetWork --> Recovery: FatalError
    Process --> SetStatus: Success / Error
    Process --> Recovery: FatalError
    SetStatus --> GetWork: Success / Error
    SetStatus --> Recovery: FatalError
    Recovery --> Init: Success
    Recovery --> FinalState: Can't Recover
    FinalState --> [*]
```

Las transiciones anteriores corresponden a la implementación de los robots con máquina de estados (por ejemplo, `ConsultaCCSS_SM\Main.xaml`). Cada transición lleva el nombre `Success`, `Error`, `FatalError` o `Can't Recover`. Conviene destacar tres reglas que suelen malinterpretarse:

- Un **error no fatal** en `GetWork` o `Process` no va a `Recovery`, sino a `SetStatus`. De esta forma el robot registra el desenlace de la transacción y vuelve a `GetWork` para continuar con la siguiente.
- Solo el **error fatal** (`FatalError`) escala a `Recovery`, que intenta recrear el contexto y, si lo logra (`Success`), regresa a `Init`.
- El estado final (`FinalState`) se alcanza únicamente desde `Recovery` cuando la recuperación no es posible (`Can't Recover`).

El sub-workflow `KeepAlive` opera dentro de `GetWork`: la instancia mantiene el navegador y la sesión mientras espera nuevas solicitudes, sin abandonar el estado. Algunos robots sencillos (por ejemplo, DOWNLOAD_FILES y EMAIL_ALERT) inician directamente en `GetWork`.

### 10.4 Responsabilidad de los estados

| Estado | Responsabilidad típica |
|---|---|
| Init | Cargar UDC, crear/reutilizar contexto, abrir navegador, autenticar y validar sitio. |
| GetWork | Keep-alive, consultar cola y cargar request en `RPAMessage`. |
| Process | Ejecutar negocio, extraer datos, cargar archivos y formar resultado. |
| SetStatus | Persistir resultado, cerrar request y decidir continuidad. |
| Recovery | Registrar excepción, limpiar/recrear contexto, reautenticar y reintentar. |
| FinalState | Liberar recursos y finalizar. |

<a id="11-framework-de-activities-del-core"></a>

## 11. Framework de Activities del Core

### 11.1 Jerarquía

```mermaid
classDiagram
    CodeActivity <|-- BaseActivity
    BaseActivity <|-- BaseWebActivity
    BaseActivity <|-- BaseDesktopActivity
    BaseActivity <|-- BaseExcelActivity
    BaseActivity <|-- BaseIBMDataManagerActivity
    BaseActivity <|-- BaseTerminalActivity
    BaseWebActivity <|-- WebActivities
    BaseActivity <|-- UtilsActivities

    class BaseActivity {
        +InOutArgument~RPAMessage~ InOutWFMessage
        +InArgument~int~ InPercentageProgress
        #Execute()
        #ExecuteActivity()
    }
    class BaseWebActivity {
        +InOutArgument~RPAWebModel~ InOutWebModel
        +InOutArgument~Dictionary~ InOutFieldValuesToValidateOPTIONAL
        +InArgument~string~ InPreJavaScriptExecutionCustomActivity
        +InArgument~string~ InPostJavaScriptExecutionCustomActivity
        +OutArgument~bool~ OutActualPageChanged
        #ExecuteCustomActivity()
    }
```

### 11.2 BaseActivity

- Obtiene y valida `RPAMessage`.
- Asigna `StepName` desde `DisplayName`.
- Registra inicio y fin.
- Configura timeout predeterminado.
- Valida y reporta progreso.
- Actualiza estado en Shell.
- Ejecuta lógica solo si `IsSuccessful` sigue verdadero.
- Mide tiempo por Activity en debug.
- Propaga error si el mensaje termina fallido.

La opción `IsStopActivityWhenTimeOut` intenta ejecutar la Activity en una tarea separada. En el código, llamadas de espera y propagación aparecen comentadas; el comportamiento debe verificarse con pruebas porque podría iniciar lógica asíncrona sin bloquear de forma correcta.

### 11.3 BaseWebActivity

- Contexto `RPAWebModel` con navegador y metadatos de sesión.
- Diccionario de validaciones opcionales.
- JavaScript previo y posterior.
- Foco opcional de ventana.
- Control de carga, forms/frames y cambio de página.
- Manejo diferenciado de excepciones COM.
- Creación, validación, reinicio y limpieza de Selenium Edge.
- Cierre de procesos `msedge` y `msedgedriver` cuando se fuerza limpieza.

### 11.4 Otras clases base

| Clase | Contexto | Capacidades |
|---|---|---|
| `BaseDesktopActivity` | `AutomationElement` | Búsqueda por Id/nombre/propiedades, click, lectura y escritura nativa. |
| `BaseExcelActivity` | `RPAExcelModel` | Workbook y cierre de instancia Excel. |
| `BaseIBMDataManagerActivity` | `RPAIBMDataModel` | Contexto de IBM Data Manager. |
| `BaseTerminalActivity` | `RPATerminalModel` | Contexto de terminal. |
| `BaseExternalWebActivity` | No implementado | Placeholder/compatibilidad. |

### 11.5 Patrón de una CustomActivity

```csharp
public sealed class ExampleActivity : BaseActivity
{
    public InArgument<string> InValue { get; set; }
    public OutArgument<bool> OutResult { get; set; }

    public ExampleActivity() : base() { }
    internal ExampleActivity(RPAMessage pMessage) : base(pMessage) { }

    protected override void ExecuteActivity(CodeActivityContext pContext)
    {
        RunContext(pContext.GetValue(InValue), out bool vResult);
        pContext.SetValue(OutResult, vResult);
    }

    internal void RunContext(string pValue, out bool pResult)
    {
        pResult = !string.IsNullOrWhiteSpace(pValue);
    }
}
```

El estándar separa la adaptación WWF (`ExecuteActivity`/`ExecuteCustomActivity`) de la lógica testeable (`RunContext`), con constructor público vacío y constructor `internal` para pruebas.

<a id="12-automatizacion-web-y-ciclo-de-vida-del-navegador"></a>

## 12. Automatización web y ciclo de vida del navegador

### 12.1 Modos de navegador

| Modo | Componentes | Estado |
|---|---|---|
| Selenium Edge | `OpenQA.Selenium`, `WebDriver`, helpers Selenium y EdgeDriver | Mecanismo principal actual. |
| IE/MSHTML/SHDocVw | `mshtml`, `Interop.SHDocVw`, helpers y BAT heredados | Compatibilidad histórica. |
| Navegador interno | `RPAHelperBrowserInternal` | Disponible según UDC/robot. |

### 12.2 Creación y limpieza de Edge

1. Construir `RPAWebModel` con tipo Selenium Edge.
2. Invocar helper de creación y capturar IDs de procesos.
3. Reintentar y distinguir errores de driver.
4. Al limpiar: `Quit`, `Dispose`, liberar COM y eliminar procesos residuales.

El RPADroid Shell actualiza EdgeDriver de forma automática y dispone de una fuente alternativa administrada. La versión mayor del driver debe coincidir con la versión mayor de Edge.

### 12.3 Fallas al abrir Edge

Desde la versión 3.1.0.2, una falla al abrir Edge no deja la instancia detenida en un mensaje. El helper `RPAHelperBrowserSelenium` la trata así:

1. **Reintento único ante una falla pasajera.** Solo se reintenta cuando el error puede ser momentáneo: el navegador se cerró durante el arranque («Chrome instance exited») o el controlador no logró crear la sesión («session not created»). La incompatibilidad de versiones entre Edge y EdgeDriver es permanente y no se reintenta, aunque también contenga «session not created».
2. **Liberación del controlador.** Si el intento falla, se cierran la sesión y el servicio de EdgeDriver, y con ellos el navegador que hubiera alcanzado a abrir, para no dejar procesos del controlador con el puerto o el perfil ocupados.
3. **Versiones en el error.** El mensaje incluye la versión de Edge, la de EdgeDriver y si Edge tiene una actualización descargada pendiente de aplicar. Edge señala esa actualización con el archivo `new_msedge.exe` junto a `msedge.exe`, el mismo criterio que usa el BAT de reinicio antes de iniciar el Shell.
4. **Alerta que se cierra sola.** La alerta del error no es modal y se cierra después de los segundos indicados en el UDC `EDGE_ALERT_AUTO_CLOSE_SECONDS`. Si el UDC no está disponible, se usa el parámetro `EdgeAlertAutoCloseSeconds` del archivo de configuración y, en último caso, 60 segundos. El valor 0 omite la alerta y solo registra el error; los valores válidos van de 5 a 600.

### 12.4 Carga de páginas y esperas

Tres UDC permiten ajustar cómo EdgeDriver espera la carga de una página: `EDGE_DRIVER_PAGE_LOAD_STRATEGY` (`Normal`, `Eager` o `None`), `EDGE_DRIVER_PAGE_LOAD_TIMEOUT_SECONDS` y `EDGE_DRIVER_SCRIPT_TIMEOUT_SECONDS`. Con sus valores predeterminados (vacío y 0), el driver conserva su comportamiento habitual. El helper `RPAHelperBrowserSelenium` los aplica al crear el navegador mediante `SetPageLoadStrategy` y `SetDriverTimeouts`.

Dos parámetros del archivo de configuración reducen el trabajo de las esperas sin cambiar su duración total:

- `WebBrowser.WaitPollingMilliseconds` (100 ms de forma predeterminada) es el intervalo con el que `WaitWebBrowser` revisa si la página está lista; el tiempo máximo sigue definido en segundos por la actividad.
- `WebBrowser.EventSessionMilliseconds` (15 ms de forma predeterminada) es la pausa que `RPAUtils.ApplicationDoEvents` intercala entre los ciclos de eventos de la interfaz, para que una espera no procese eventos sin pausa ni consuma procesador de forma continua.

**Validación del sitio (`ValidateWebSite.xaml`).** Este subworkflow compartido del Core comprueba, después de cada evento (por ejemplo, un clic o la carga de una URL), que el sitio no muestre un error conocido. Usa `WaitUntilConditionActivity` para buscar en el HTML la expresión regular `WEBSITE_SERVER_ERROR` durante los segundos de `WAITING_SECONDS`, neutraliza las alertas de JavaScript con el script `DISABLE_JAVASCRIPT_ALERT` y, ante un error, reintenta cargando `URL_BASE` las veces indicadas en el valor C de `WAITING_SECONDS`. El mensaje del sitio se informa con la frase `WEBSITE_MESSAGE`. Todos estos parámetros pertenecen al paquete UDC de cada RPA (`[SERVICIO]_RPA_DEF`). Con el parámetro opcional `COMPLETE_WHEN_NO_MATCH` del paquete UDC del RPA (`[SERVICIO]_RPA_DEF`) en `TRUE`, la validación termina en cuanto la primera lectura del HTML no contiene ninguna de esas expresiones, en lugar de esperar todo el tiempo configurado; sin el parámetro, o en `FALSE`, conserva el comportamiento habitual. El subworkflow ya no repite la validación con `ValidateRegexMatchWithHTMLActivity` después de cargar la URL, porque `WaitUntilConditionActivity` cubre esa comprobación.

### 12.5 Interacción con el DOM

- Identificación por Id, atributo, XPath, regex y HTML/iframe.
- Click con espera, click sin espera y click con validación.
- Lectura y escritura de valores.
- Selección de checkbox.
- Extracción de tablas, imágenes, HTML, XML y regex.
- JavaScript antes y después de la Activity.
- Control de alertas, popups, campos dinámicos y título. El cierre automático de alertas de JavaScript se controla con el UDC `CLOSE_JAVASCRIPT_ALERT`; con `SKIP_CLOSE_JAVASCRIPT_ALERT` habilitado, se omite en las cinco activities que solo leen el DOM (`ExtractDataActivity`, `GetElementValueActivity`, `ValidateElementActivity`, `ValidateRegexMatchWithHTMLActivity` y `WaitUntilConditionActivity`), porque por su implementación no pueden abrir alertas. Cada activity lo indica con la propiedad `IsPopupCloseRequired` de `BaseWebActivity`.
- Validación del documento y del sitio.

### 12.6 Cambios externos y robustez

Un cambio externo puede afectar identificadores, DOM, autenticación, sesión expirada, popups, formularios o reportes. La mitigación combina selectores configurables por UDC, regex tolerantes, errores conocidos, reintentos, recarga de URL y recuperación de sesión.

<a id="13-modelo-de-datos-y-contexto-de-ejecucion"></a>

## 13. Modelo de datos y contexto de ejecución

| Objeto | Papel | Datos principales |
|---|---|---|
| `RPAMessage` | Contexto mutable del workflow/tarea | RPAInfo, éxito, mensajes, step, debug, retries, timeout, keep-alive, cancelación, progreso y navegador. |
| `RPAInfoRequest` | DTO interno de solicitud | RowId, RequestId, IdService, prioridad, estado, XMLRequest, XMLResponse, XmlResult, ExtendedProperty, usuario y tiempos. |
| `RPAInfoResponse` | DTO de respuesta de cola | Correlación, estado, código y mensajes. |
| `RPARequest` | Contrato público de registro | IdService, RequestId, UserId, ProcessIdentifiers, QueryParameters, Priority y WaitingInterval. |
| `RPAResponse` | Respuesta pública | RowId, RequestId, IdService, XmlResult, IsSuccessful, Code, UserMessage y TechnicalMessage. |
| `RPAWebModel` | Contexto de navegador | Tipo, flag externo, WebDriver, procesos y estado. |
| `RPAContextModel` | Contenedor de contexto | TaskId, tipo y objeto para reutilización/limpieza. |
| `RPAUserShellInfo` | Identidad y diagnóstico | Usuario, certificado, custom credentials, ExtendedProperties, versión, equipo, IP, CPU, RAM, red, SO y ambiente. |

### 13.1 RPAMessage como bus de contexto

`RPAMessage` es un **context object** compartido. Las Activities lo reciben por `InOutArgument`, lo actualizan y permiten que el Shell observe progreso y errores sin acoplar cada Activity a la interfaz.

- No debe ser `null`.
- Mensajes funcionales y técnicos deben mantenerse separados.
- `IsSuccessful` controla la continuidad.
- Cancelación y working state deben ser consistentes.
- El XML result debe permanecer válido incluso ante error.
- Datos sensibles deben excluirse de logs.

<a id="14-configuracion-udc"></a>

## 14. Configuración UDC

### 14.1 Familias por servicio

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

### 14.2 Parámetros esenciales de `[SERVICIO]_RPA_DEF`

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

### 14.3 Parámetros globales relevantes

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

### 14.4 Parámetros de recuperación, supervisión y sesión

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

### 14.5 ExtendedProperties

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

<a id="15-attachments-documentos-pdf-excel-y-archivos"></a>

## 15. Attachments, documentos, PDF, Excel y archivos

### 15.1 Attachments

- Descarga y validación de attachments de TTY/Ozono.
- Filtros por tipo, modelo, fecha, extensión y tamaño.
- Conversión bytes/Base64.
- Creación de documentos desde imágenes.
- Compresión de PDF/imágenes.
- Reportes y archivos temporales.
- Carga por HTML input o diálogo nativo.
- Logs y capturas como attachments técnicos.

### 15.2 PDF

| Librería | Uso |
|---|---|
| iTextSharp | Crear, firmar, combinar, copiar páginas y manipular PDF. |
| PdfPig | Extraer y analizar texto/layout. |
| ExpertPdf.HtmlToPdf | Convertir HTML a PDF. |
| BouncyCastle | Certificados X.509 y criptografía para firma. |

`SplitPDFActivity` identifica páginas iniciales por regex, crea documentos de destino y copia páginas hasta la siguiente coincidencia. Si solo genera un archivo, lo elimina porque no hubo división útil.

### 15.3 Excel

Los XAML y el código referencian FlexCel y modelos Excel. Las Activities obtienen plantillas, agregan datos y administran workbooks. `BaseExcelActivity` contiene cierre explícito para prevenir procesos huérfanos.

### 15.4 Sistema de archivos y rutas

- `C:\Apptividad\Runtime\` — raíz operativa.
- `C:\Apptividad\Runtime\RPADroid\` — instalación fija del Shell.
- `C:\Apptividad\Runtime\RPACacheFolder\` — caché.
- `C:\Apptividad\Runtime\Captcha\` — imágenes captcha.
- `C:\Apptividad\Runtime\Images\` — imágenes técnicas.
- `C:\Apptividad\Runtime\RPAResultHTML\` — HTML de resultados/errores.
- `C:\ApptividadAttachments\` — attachments predeterminados.

Las rutas absolutas reducen portabilidad. La guía advierte que mover `C:\Apptividad\Runtime\RPADroid` puede romper carga de librerías y scripts.

<a id="16-captcha-y-aprovisionamiento"></a>

## 16. Captcha y aprovisionamiento

### 16.1 Modos

| Modo | Componentes | Comportamiento |
|---|---|---|
| Manual | `WaitUntilCaptchaResolvedActivity` | El usuario resuelve y confirma; puede existir timeout o cierre automático. |
| Automático directo | `ResolveCaptchaActivity`, Decaptcha | Captura metadata/imagen, consume servicio y escribe solución. |
| Aprovisionado | Enqueue/Get/Process/SetProvisioning | Encola captcha, un proceso lo resuelve y el robot consulta/actualiza estado. |

### 16.2 Parámetros y seguridad

- Compañía/owner y service key.
- Reintentos y mayúsculas.
- OperationId y RPA.
- URL y site key obtenidos del DOM.
- Imagen Base64 y propiedades extendidas.
- Feedback de solución correcta/incorrecta.

Service keys y credenciales deben enmascararse y nunca aparecer en logs de texto plano.

<a id="17-certificados-firma-digital-y-agente-gaudi"></a>

## 17. Certificados, firma digital y Agente GAUDI

### 17.1 Componentes externos

Agente GAUDI es una aplicación del Banco Central de Costa Rica utilizada por los procesos CIC para autenticar mediante firma digital. No pertenece a Apptividad.

- Tarjeta o dispositivo de firma digital.
- Lector y controladores.
- Certificado personal visible en la sesión Windows.
- Ventanas de Windows Security.
- PIN asociado al usuario/certificado.
- Sitio CIC/SUGEF que solicita autenticación.

### 17.2 Relación usuario-máquina-certificado

```mermaid
flowchart LR
    U[Usuario RPA] --> P[Perfil RPA]
    P --> C[Certificado + PIN cifrado]
    U --> M[Máquina Windows asignada]
    M --> R[Lector y tarjeta]
    R --> G[Agente GAUDI]
    G --> S[Sitio CIC/SUGEF]
```

La capacitación describe un patrón de una máquina por usuario y por certificado. Ejecutar el perfil en otra máquina con otra tarjeta puede impedir la autenticación.

### 17.3 Automatización y PIN

- `LoadUrlAndCertificateSelectionActivity` carga URL y automatiza selección de certificado. Desde la versión 3.1.0.2, valida los datos del certificado (nombre y PIN) sin abrir mensajes modales: si faltan, registra el error y la instancia no queda detenida esperando a una persona. La búsqueda de la ventana de selección con UI Automation se cancela ante cualquier salida de la actividad, de modo que la ventana no queda abierta.
- `AuthenticateDigitalSignatureActivity` opera GAUDI con UI Automation.
- `UpdateWebCertificatePINActivity` actualiza el PIN cuando está permitido.
- `SignFileActivity` firma PDF con certificado.
- Subworkflows GAUDI validan conexión, autenticación y estado.

El RPADroid Shell valida el cifrado de `RPA_WEBCERTIFICATE_PIN`: el texto plano genera una alerta, el valor cifrado permite el inicio y la ausencia del valor se trata como opcional.

<a id="18-monitoreo-logs-heartbeat-y-command-center"></a>

## 18. Monitoreo, logs, heartbeat y Command Center

### 18.1 Fuentes de observabilidad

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

### 18.2 Heartbeat y control remoto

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

### 18.3 Trazabilidad mínima recomendada

- Timestamp con milisegundos.
- Ambiente y compañía.
- MachineName y usuario RPA.
- RPA, IdService, TaskId, RequestId y RowId.
- Workflow, estado y Activity.
- Acción, resultado y duración.
- UserMessage sanitizado.
- TechnicalMessage y stack trace.
- Estado de navegador, sitio y cola.

<a id="19-errores-resiliencia-reintentos-y-recuperacion"></a>

## 19. Errores, resiliencia, reintentos y recuperación

### 19.1 Taxonomía

| Categoría | Ejemplos | Tratamiento |
|---|---|---|
| Configuración | UDC faltante, clase inválida, perfil sin rol | Fallar temprano y no tomar request. |
| Infraestructura | WCF, DNS, VPN, SQL o disco | Reintento limitado, alerta y diagnóstico. Al iniciar el Shell, un código de salida identifica la causa. |
| Navegador/driver | Driver incompatible, falla pasajera de arranque o proceso huérfano | Reintento único ante falla pasajera, liberación del controlador, alerta que se cierra sola y recreación de la instancia. |
| Sitio externo | HTTP, DOM, indisponibilidad o sesión | Validar, recargar, reautenticar o detener. |
| Certificado/GAUDI | Tarjeta, PIN o certificado | Pausa asistida, detener y alertar. |
| Captcha | Servicio, solución o site key | Reintentar, feedback o modo manual. |
| Datos/attachments | Archivo, tamaño, extensión o ruta | Validación previa y error funcional. |
| Workflow | Excepción, timeout o IsSuccessful=false | Recovery, persistir y liberar. |
| Concurrencia | Duplicado, sesión compartida o lock | Correlación, filtros y límites. |

### 19.2 Excepciones especializadas

El Core define excepciones específicas para timeout, certificados, worker cancelado, negocio, desktop/excel/web activities, EdgeDriver, mensajes nulos, configuración crítica, captcha, sesiones, Shell, navegador, sitio no disponible, usuario no autorizado y workflow. Esto permite recuperación dirigida y mensajes más precisos.

### 19.3 Patrón de Recovery

```mermaid
flowchart TD
    E[Excepción] --> L[Registrar contexto y stack]
    L --> C{Error recuperable?}
    C -- Sí --> R[Incrementar retry y limpiar estado parcial]
    R --> B{Contexto reutilizable?}
    B -- Sí --> S[Revalidar sesión/sitio]
    B -- No --> N[Cerrar y recrear navegador]
    S --> W[Volver a GetWork o Process]
    N --> I[Volver a Init]
    C -- No --> P[Persistir resultado de error]
    P --> Q[Liberar/cerrar request]
    Q --> F[FinalState]
```

`ValidateWorkingCorrectly` conserva la hora inicial de un error repetitivo y envía alerta cuando supera `MaxTimeRetryErrors`. El RPADroid Shell también envía notificaciones de recuperación.

### 19.4 Recuperación automática del RPADroid Shell

Desde la versión 3.1.0.2, el Core agrega una recuperación por capas, que actúa de la más local a la más amplia. Las capas de recuperación y supervisión están desactivadas de forma predeterminada y se habilitan por UDC.

| Capa | Qué resuelve | Mecanismo |
|---|---|---|
| Apertura del navegador | Una falla pasajera al abrir Edge. | Reintento único y liberación del controlador (sección 12). |
| Instancia KeepAlive | Una instancia cancelada por el sistema. | `SHELL_REBOOT_AFTER_CANCELLATION`: la recrea con esperas crecientes y un límite por hora. |
| Servicio | Una instancia que deja de avanzar o un servicio sin instancias. | `SHELL_SUPERVISOR_ACTIVITY`, vigilancia interna: cancela y crea otra instancia. |
| Shell | Un Shell que termina sin cierre ordenado o que deja de responder. | Supervisor externo: ejecuta la tarea programada de reinicio. |
| Equipo | Arranque diario o al iniciar sesión. | BAT de reinicio con comprobación del arranque (sección 21). |

Ninguna capa actúa ante una cancelación pedida por el usuario, y cada una tiene su propio límite para evitar reinicios sin fin. El detalle de cada mecanismo está en la sección 9.

<a id="20-seguridad"></a>

## 20. Seguridad

### 20.1 Controles de seguridad

- Autenticación de usuario Shell mediante servicios Apptividad.
- SSO/token en contexto de sesión.
- Autorización por roles para `ServiceReference`.
- UDC `OZONO_RPA_SECURITY_CONFIG`.
- Perfil por usuario con ExtendedProperties y certificado.
- Cifrado/validación del PIN.
- Ocultamiento de `USERNAME` y `PASSWORD` en logs de parámetros.
- Restricción de extensiones de paquetes.
- Validación de tamaño/extensión de attachments.
- Segregación de DLL por cliente.
- BAT de reinicio, detención y reanudación sin privilegios de administrador, y tarea programada sin privilegios más altos (`LeastPrivilege`).
- Inicio de sesión desatendido que no reintenta una contraseña rechazada, para no bloquear la cuenta del RPA.
- Inicio del Shell desde el BAT sin mostrar sus argumentos en la consola.

### 20.2 Riesgos y recomendaciones

- Mover credenciales/PIN a un almacén de secretos o cifrado ligado a máquina/usuario.
- Enmascarar PII y secretos en logs, correo y heartbeat.
- Desactivar detalle de excepción WCF fuera de entornos controlados.
- Firmar paquetes y verificar hash antes de instalar.
- Aplicar mínimo privilegio a usuario Windows, carpetas, certificados y servicios.
- Auditar acciones remotas con actor, motivo y resultado.
- Mantener SBOM e inventario de vulnerabilidades.

<a id="21-despliegue-instalacion-actualizacion-y-compatibilidad"></a>

## 21. Despliegue, instalación, actualización y compatibilidad

### 21.1 Publicación y estructura

La guía describe un pipeline Jenkins para compilar y publicar RPADroid. El paquete base contiene archivos comunes y puede incluir ensamblados específicos de clientes, que deben eliminarse antes de entregar a otro cliente.

```text
C:\Apptividad\Runtime\
├── RPADroid\
│   ├── Apptividad.Ozono.RPA.UI.exe
│   ├── Apptividad.Ozono.RPA.UI.exe.config
│   ├── *.dll
│   ├── workflows y recursos
│   ├── Apptividad.Ozono.RPA.Supervisor.exe
│   ├── @CloseIEAndRestartRPAShell.bat
│   ├── @CloseRPAShellAndIE.bat
│   ├── @ResumeRPAShell.bat
│   ├── @ConfigureInternetOptions.bat
│   ├── TaskScheduler_RestartRPA.xml
│   └── utilidades
├── Backups\
├── Logs\
├── RPACacheFolder\
├── Captcha\
├── Images\
└── RPAResultHTML\
```

### 21.2 Proceso de actualización

1. Detener Shell y navegadores mediante BAT.
2. Respaldar versión actual.
3. Descargar/descomprimir nuevo paquete.
4. Copiar binarios a ruta fija.
5. Restaurar o crear `.exe.config` del cliente.
6. Configurar BAT con IdService requeridos.
7. Validar versión, login, seguridad y ejecución.
8. Mantener rollback con backup.

El reinicio diario lo ejecuta la tarea programada `@RestartRPA` (ver la sección siguiente). También existen UDC de programación diaria/semanal.

**Componente `Apptividad.Ozono.RPA.Updater`.** La aplicación de la actualización la realiza un ejecutable de consola independiente (`Apptividad.Ozono.RPA.Updater.exe`). Su punto de entrada distingue dos modos: en el modo normal ejecuta `UpdateRPAShellVersion.Run`, que descarga y prepara la nueva versión; en el modo aplicador (`RPAShellVersionApplier`) se ejecuta desde una carpeta temporal con un argumento específico y aplica los archivos sobre la instalación en uso, guiándose por un manifiesto (`RPAShellVersionUpdateManifest`). En el modo aplicador no consulta servicios ni configuraciones externas, lo que permite reemplazar los binarios del Shell mientras este está detenido. El control de versiones se apoya en los procedimientos `RPA_SHELL_VERSION_*`.

**Métodos de aplicación.** El UDC `RPA_SHELL_VERSION_UPDATE_METHOD` define quién copia los archivos de la versión. Los tres métodos parten del mismo manifiesto, que registra el nombre, el tamaño y la suma de verificación de cada archivo: antes de copiar se comprueba el origen contra el manifiesto, se respalda lo que se va a sustituir, cada archivo copiado se verifica y, si algo falla, se restaura lo ya copiado.

| Valor | Quién copia los archivos | Consideración |
|---|---|---|
| `BATCH_SCRIPT` (predeterminado) | Un archivo de comandos que se ejecuta cuando el actualizador termina. | Es el comportamiento histórico; también se usa si el UDC falta o no se reconoce. |
| `SHELL_STARTUP` | El propio Shell, como primera instrucción de su arranque. | No puede reemplazar el ejecutable del Shell; ese archivo queda pendiente y la versión se marca como aplicada en parte. |
| `STANDALONE_APPLIER` | El mismo actualizador, copiado a una carpeta temporal y lanzado con el argumento de aplicación. | Puede reemplazar cualquier archivo, incluido el propio actualizador. |

**Publicación desde el RPA Command Center.** El UDC `RPA_SHELL_VERSION_UPLOAD_METHOD` define cómo la pantalla envía los archivos de una versión nueva. Con `COMPRESSION_DEFAULT` (predeterminado), los archivos viajan sin comprimir y el servidor los comprime, por lo que una versión grande puede superar el límite de tamaño de solicitud de ASP.NET (`maxRequestLength`). Con `COMPRESSION_BROWSER`, el navegador comprime los archivos y envía un solo paquete. `COMPRESSION_CHUNK` está reservado: la pantalla lo reconoce, pero hoy envía los archivos como `COMPRESSION_DEFAULT`.

### 21.3 Compatibilidad

| Componente | Requisito/estado |
|---|---|
| Sistema operativo | Windows 10 o superior; factibilidad documentada en Windows Server 2025. |
| Runtime | .NET Framework 4.8 / CLR 4.x en las versiones 3.0.3.6 y 3.1.0.2. |
| Navegador | Microsoft Edge Chromium de 64 bits. |
| Driver | Misma versión mayor que Edge. |
| Hardware base | 4 núcleos ~3.5 GHz, 8 GB RAM y SSD 120 GB por una instancia. |
| Red | Servicios Apptividad, sitio objetivo, driver, SMTP/IMAP y VPN cuando aplique. |
| Sesión | Sesión Windows interactiva para UI Automation, certificado y navegador. |

El `ChangeLog.txt` del Shell registra las versiones de RPADroid hasta la 3.1.0.2: la 3.1.0.1 incorpora las mejoras del RPA Command Center y la 3.1.0.2, la estabilidad del inicio, la recuperación automática y la supervisión. Las versiones 3.0.3.8 y 3.0.3.6 siguen identificadas en instalaciones existentes. Las versiones publicadas desde 2025, sus notas de cambio y las versiones asociadas a cada cliente están en el [anexo E](#e-historial-de-versiones-de-los-paquetes-de-rpadroid-shell).

### 21.4 Reinicio, detención y reanudación del RPADroid Shell

El paquete incluye cuatro archivos BAT y la definición de la tarea programada. Todos se ejecutan sin privilegios de administrador y leen sus carpetas del archivo `Apptividad.Ozono.RPA.UI.exe.config` del paquete, de modo que la misma copia sirve para cualquier cliente y ambiente.

| Archivo | Cuándo se usa | Qué hace |
|---|---|---|
| `@CloseIEAndRestartRPAShell.bat` | Cada día y al iniciar sesión, mediante la tarea programada; el supervisor externo también lo hace ejecutar a través de esa tarea. | Cierra el Shell y los navegadores, espera a que terminen, aplica una actualización pendiente de Edge, inicia el Shell sin mostrar sus argumentos y comprueba que el Shell y Edge queden en ejecución. Escribe una bitácora por día con el estado de la sesión de Windows. |
| `@CloseRPAShellAndIE.bat` | Antes de un mantenimiento o una actualización. | Crea la marca de mantenimiento `RPA_EN_MANTENIMIENTO.txt` en la carpeta `Ozono.RPACacheFolder`, deshabilita la tarea programada si la cuenta puede modificarla y cierra el Shell de forma ordenada. |
| `@ResumeRPAShell.bat` | Al terminar el mantenimiento. | Elimina la marca de mantenimiento, habilita la tarea programada y la ejecuta para volver a iniciar el Shell. |
| `@ConfigureInternetOptions.bat` | Una vez, al instalar, solo donde algún RPA usa Internet Explorer. | Aplica la configuración de Opciones de Internet de la cuenta (`HKCU`). |

Mientras exista la marca de mantenimiento, el BAT de reinicio termina sin cerrar ni iniciar nada, aunque lo ejecute la tarea programada o el supervisor externo. La marca, la reanudación y la separación de la configuración de Internet Explorer están disponibles desde la versión 3.1.0.2.

**Resultado del BAT de reinicio.** El BAT termina con un código que el Programador de tareas muestra como resultado de la última ejecución:

| Código | Significado |
|---:|---|
| 0 | El Shell y Edge quedaron en ejecución. |
| 1 | No se encontró el archivo BAT en la carpeta del paquete (lo informa `cmd.exe`). |
| 2 | Quedaron procesos sin cerrar y el Shell no se inició. |
| 3 | El Shell no arrancó o terminó en sus primeros 5 segundos. |
| 4 | Edge no quedó en ejecución en 180 segundos. |
| 5 | Credenciales rechazadas (código 10 del Shell). |
| 6 | Servicio de autenticación no disponible o límite de RPA activos (códigos 11 y 12 del Shell). |
| 7 | Falla al abrir la sesión del Shell (código 13 del Shell). |
| 8 | El Shell terminó con otro código antes de que Edge quedara estable. |
| 9 | RPA en mantenimiento: existe la marca de `@CloseRPAShellAndIE.bat`. |
| 10 | Otro reinicio tiene abierta la bitácora del día. |

**Tarea programada `@RestartRPA`.** `TaskScheduler_RestartRPA.xml` define una ejecución diaria y otra un minuto después de que la cuenta del RPA inicia sesión. La tarea se ejecuta solo con la sesión de la cuenta iniciada y sin privilegios más altos (`LeastPrivilege`), porque un Shell iniciado con privilegios elevados no se puede cerrar después desde la tarea. Debe registrarse desde la sesión de la cuenta del RPA, sin privilegios de administrador, para que la cuenta sea dueña de la tarea y el BAT de detención pueda deshabilitarla. Antes de importarla se agrega la cuenta en el elemento `UserId` de `Principal` y del disparador de inicio de sesión, y se ajusta la ruta si el paquete no está en `C:\Apptividad\Runtime\RPADroid`.

<a id="22-rendimiento-concurrencia-capacidad-y-escalabilidad"></a>

## 22. Rendimiento, concurrencia, capacidad y escalabilidad

### 22.1 Modelo de escalamiento

```mermaid
flowchart LR
    Q[(Cola por IdService)] --> A1[Agente 1]
    Q --> A2[Agente 2]
    Q --> A3[Agente 3]
    A1 --> S1[Sesión 1]
    A2 --> S2[Sesión 1]
    A3 --> S3[Sesión 1..N]
```

La capacidad crece agregando agentes, incrementando `MAX_SESSIONS` cuando el robot lo permite o particionando usuarios por ExtendedProperties.

- Certificados/sesiones disponibles.
- Restricciones del sitio por usuario, IP o concurrencia.
- CPU/RAM/disco por navegador.
- Ancho de banda y tamaño de archivos.
- Límites WCF/IIS/SQL.
- Seguridad y licenciamiento de terceros.

### 22.2 Polling, ancho de banda y métricas

Hay polling del Shell hacia la cola y polling de `RegisterRPARequest` hacia el resultado. Un intervalo corto aumenta carga WCF/SQL; uno largo aumenta latencia.
Desde la versión 3.1.0.1, cuando no hay solicitudes pendientes, `GetNextRPARequestActivity` espera los milisegundos del UDC `RPA_EMPTY_QUEUE_WAIT_MILLISECONDS` antes de volver a consultar la cola, lo que reduce el consumo de procesador del Shell en reposo. El heartbeat y la búsqueda de acciones del Command Center tienen intervalos propios (ver sección 18).

La documentación propone, como referencia, 10/15 Mbps para procesos estándar y 20/30 Mbps o más cuando se transfieren archivos, escalando con concurrencia. Debe validarse con métricas reales.

Métricas recomendadas:
- Requests recibidos/completados/error por IdService.
- Tiempo en cola, ejecución y total.
- Profundidad de cola y antigüedad del request más viejo.
- Disponibilidad y porcentaje BUSY.
- Reintentos por Activity/workflow.
- Errores por sitio, navegador, certificado, captcha y configuración.
- CPU/RAM/red por Shell y sesión.
- Tasa de clonación por expiración.
- Tamaño y tiempo de attachments.

<a id="23-sistemas-de-terceros-y-dependencias"></a>

## 23. Sistemas de terceros y dependencias

### 23.1 Aplicaciones y plataformas que no pertenecen a Apptividad

| Sistema | Propietario/tipo | Interacción | Impacto |
|---|---|---|---|
| Microsoft Windows | Microsoft | SO, sesiones, certificados, UI Automation y Task Scheduler. | Base obligatoria. |
| Microsoft Edge | Microsoft | Navegador Selenium. | Actualizaciones afectan driver/selectores. |
| Edge WebDriver | Microsoft | Puente WebDriver. | Debe alinearse con Edge. |
| SQL Server | Microsoft | Persistencia y SP. | Disponibilidad/rendimiento críticos. |
| IIS/WAS | Microsoft | Alojamiento de `.svc`. | Bindings, timeouts y AppPool. |
| Agente GAUDI | Banco Central de Costa Rica | Autenticación/firma digital. | Aplicación, tarjeta, lector y sesión. |
| CIC/SUGEF | SUGEF/entidades regulatorias | Autorizaciones y reportes. | Cambios externos pueden detener robots. |
| SVI Tribunal Electoral Panamá | Tribunal Electoral | Validación de identidad. | Certificados, acceso y restricciones. |
| ETAX | Sistema tributario externo | Consulta de contribuyente. | Captcha y cambios de DOM. |
| SMTP/IMAP/Gmail | Proveedor de correo | Alertas y lectura de buzones. | TLS, credenciales y límites. |
| FTP | Servidor externo/cliente | Transferencia de archivos. | Red, credenciales y seguridad. |
| Sitios internos de clientes | Cliente | Procesos propios. | Disponibilidad y cambios externos. |

### 23.2 Librerías de terceros

| Librería | Función |
|---|---|
| Selenium/WebDriver | Automatización Edge. |
| HtmlAgilityPack | Procesamiento HTML. |
| Newtonsoft.Json | JSON/JObject. |
| iTextSharp | PDF y firma. |
| UglyToad.PdfPig | Extracción/análisis PDF. |
| ExpertPdf.HtmlToPdf | HTML a PDF. |
| BouncyCastle | Certificados y criptografía. |
| FlexCel | Excel. |
| MailKit y S22.Imap | Correo/IMAP. |
| Telerik WinControls | Controles UI. |
| Microsoft.Win32.TaskScheduler | Tareas programadas. |
| DeathByCaptcha | Referencia heredada/alternativa de captcha. |

### 23.3 Servicios internos indirectos

- AuthenticationService y SecurityService.
- BusinessService para UDC.
- FileService para archivos y paquetes.
- Watchman y Logging.
- DecaptchaService.
- CrediQuick/TimeToYes BusinessProcessService.

<a id="24-estandares-de-desarrollo-pruebas-y-liberacion"></a>

## 24. Estándares de desarrollo, pruebas y liberación

### 24.1 Desarrollo

- Workflows desarrollados en Visual Studio dentro de la solución TimeToYes/Credit Quick.
- Reutilizar una base existente y no duplicar funcionalidad.
- Lógica de negocio de Activity en `RunContext`.
- Argumentos In/Out/InOut y sufijo OPTIONAL.
- Robots modernos con máquina de estados.
- `Main.xaml` centraliza transiciones y recuperación.
- Selectores y constantes variables en UDC.
- Respuesta XML y clonación documentadas.

### 24.2 Pruebas

El estándar define una clase `NombreActivityTest`, `[TestClass]`, herencia de `BaseTestingActivity`, métodos `[TestMethod]` y uso del constructor `internal`.

### 24.3 Liberación

- Code review.
- Compilación/publicación Jenkins.
- ZIP por versión.
- Eliminar ensamblados de otros clientes.
- Conservar config del cliente.
- Backup y rollback.
- Validar versión del Shell.
- Smoke test de login, conexión, driver, workflow y resultado.

<a id="25-flujos-de-referencia-incluidos-en-el-paquete"></a>

## 25. Flujos de referencia incluidos en el paquete

### 25.1 SUGEF_CIC

Ejemplo más completo del patrón moderno. Incluye entradas `SUGEF_CIC_AUTORIZAR` y `SUGEF_CIC_CONSULTAR`, un `Main` común y subworkflows para Init, GetWork, KeepAlive, Process, consultar padrón, incluir autorización, generar reporte, validar sesión expirada y operar GAUDI.

### 25.2 VERIFICATE_BUREAU

Automatiza el SVI del Tribunal Electoral de Panamá: abre sitio, gestiona certificado/autenticación, consulta identidad, extrae información y retorna resultado. Requiere certificados raíz, intermedio y personal, además de conectividad específica.

### 25.3 ETAX_CONSULTA_CONTRIBUYENTE

Usa máquina de estados, navegador persistente y captcha aprovisionado. `Process.xaml` combina UDC, carga de datos, click, validación, extracción y actualización del captcha.

### 25.4 EMAIL_ALERT

Consulta buzones, interpreta mensajes, ejecuta sentencias TTY, actualiza XML/UDC, envía notificaciones y persiste resultados.

### 25.5 DOWNLOAD_FILES

Busca documentos en directorios, clasifica por regex, separa PDF, crea attachments y análisis TTY, copia archivos y notifica por correo.

### 25.6 Workflows heredados

`CICAutorizacionWF`, `Consulta_CIC_SUGEF`, `Consulta_CIC_SUGEFLogin`, `Consulta_CIC_SUGEFKeepAlive` y `VerificateWF` representan generaciones previas o alternativas. Deben distinguirse del patrón State Machine actual.

<a id="26-runbook-de-soporte-y-diagnostico"></a>

## 26. Runbook de soporte y diagnóstico

### 26.1 Datos mínimos del incidente

- Cliente, ambiente y hora exacta.
- IdService.
- RequestId/OperationId y RowId.
- Usuario RPA y máquina.
- Estado del modelo TTY.
- Mensaje funcional y técnico.
- Captura del Shell y sitio.
- XML request/result sanitizado.
- Estado de Edge, driver, certificado/GAUDI y red.

### 26.2 Árbol de diagnóstico

```mermaid
flowchart TD
    A[Incidente reportado] --> B{TTY creó request?}
    B -- No --> B1[Sentencia 11, UDC, variables y seguridad]
    B -- Sí --> C{Request en cola?}
    C -- No --> C1[RPAService y RPA_REQUEST_INSERT]
    C -- Sí --> D{Agente disponible?}
    D -- No --> D1[Login, roles, IdService, heartbeat y filtros]
    D -- Sí --> E{Agente tomó request?}
    E -- No --> E1[GetRPAToProcess, ExtendedProperties y bloqueo]
    E -- Sí --> F{Workflow inició?}
    F -- No --> F1[AssemblyClassName, DLL, reflexión y TaskManager]
    F -- Sí --> G{Error en sitio/recurso?}
    G -- Sí --> G1[Edge, red, certificado, DOM, captcha o archivo]
    G -- No --> H{Resultado persistido?}
    H -- No --> H1[PersistActivity, WCF, SQL y cierre]
    H -- Sí --> I{TTY recibió respuesta?}
    I -- No --> I1[Polling, timeout, binding y GetRPAResult]
    I -- Sí --> J[Validar contenido y continuidad]
```

### 26.3 Checklist por capa

| Capa | Validaciones |
|---|---|
| TTY | Sentencia, XML, parámetros, timeout y seguridad. |
| RPAService | Endpoint, logs, RegisterRPARequest y WCF. |
| Base de datos | Request, estado, agente, resultado, antigüedad y duplicados. |
| Shell | Login, roles, IdService, heartbeat, task y versión. |
| Workflow | AssemblyClassName, estado, retry, Recovery y mensajes. |
| Navegador | Edge, driver, procesos, URL, sesión, DOM y popup. |
| Externo | Sitio, VPN, certificado, GAUDI, captcha, correo o FTP. |
| Resultado | XML, éxito, mensajes, attachments y consumo TTY. |

### 26.4 Síntomas frecuentes

| Síntoma | Causas probables | Primera acción |
|---|---|---|
| No hay RPAs disponibles | Shell cerrado, sin rol, IdService no iniciado o agentes ocupados. | Revisar heartbeat, tareas y cola. |
| Request pendiente | Filtro ExtendedProperties, agente detenido o error de servicio. | Comparar request con perfil. |
| Timeout TTY | Workflow lento, cola, sitio o timeout mal dimensionado. | Ver si sigue PROCESSING. |
| Edge no inicia | Driver incompatible, GPO, ruta o proceso huérfano. | Comparar versiones y logs. |
| Autenticación CIC falla | GAUDI, tarjeta, PIN, certificado o cambio externo. | Validar manualmente en la misma sesión. |
| Resultado vacío | Mapeo `_RPA_RESPONSE`, selector o extracción. | Revisar HTML y UDC. |
| Attachments faltantes | Tipo, extensión, tamaño, ruta o modelo. | Validar request y helper. |
| Correo no enviado | SMTP, TLS, credenciales, puerto o frecuencia. | Probar configuración. |
| El Shell no vuelve a iniciarse | Marca de mantenimiento presente (resultado 9 de la tarea) o tarea deshabilitada. | Ejecutar `@ResumeRPAShell.bat` si el mantenimiento terminó. |
| La tarea de reinicio termina con 5, 6 o 7 | Credenciales rechazadas, servicio de autenticación no disponible, límite de RPA activos o falla al abrir la sesión del Shell. | Revisar la línea `ExitCode=` del log del Shell. |
| El Command Center marca detenido un Shell activo | Heartbeat más lento que `RPA_MONITOR_ROOM_HEARTBEAT_TIMEOUT` más `RPA_MONITOR_ROOM_ACTION_EXTRA_MARGIN`. | Revisar los UDC del heartbeat y la red. |
| Una acción remota queda en `WARNING` | Se agotaron los intentos de `RPA_MONITOR_ROOM_ACTION_RETRY`. | Revisar el motivo en `EXTENDEDPROPERTY` de la acción. |
| El Shell se reinicia solo | Supervisor externo: el Shell terminó sin cierre ordenado o dejó de actualizar su latido. | Revisar `RPASupervisor.log` y el log del Shell. |

<a id="27-riesgos-y-deuda-tecnica"></a>

## 27. Riesgos y deuda técnica

### 27.1 Riesgos técnicos

- **Tecnologías maduras/legadas:** .NET Framework, WCF, WinForms y Thread.Abort.
- **Complejidad de concurrencia:** BackgroundWorker, Thread, Task, COM y UI.
- **Dependencia de UI externa:** DOM, idioma, resolución, ventanas y GPO.
- **Rutas absolutas:** menor portabilidad.
- **Configuración distribuida:** UDC, perfil, config, BAT, DB y sitio.
- **Polling síncrono prolongado:** consumo de threads/conexiones.
- **Detalle de excepciones:** posible exposición interna.
- **Compatibilidad heredada:** referencias IE/MSHTML pueden confundir.
- **Recuperación desactivada por defecto:** `SHELL_REBOOT_AFTER_CANCELLATION` y `SHELL_SUPERVISOR_ACTIVITY` deben habilitarse por servicio; sin ellos, una instancia detenida espera al reinicio diario.
- **Dependencia de la tarea programada:** el supervisor externo y la reanudación delegan el reinicio en `@RestartRPA`; si la tarea no existe o la cuenta no puede modificarla, el reinicio o la detención quedan incompletos.
- **Sesión de Windows:** el Shell necesita una sesión iniciada; `KEEP_ACTIVE_WINDOWS_SESSION` no evita que una política cierre una sesión desconectada.

### 27.2 Mejoras arquitectónicas recomendadas

- Centralizar secretos y eliminarlos de UDC/logs.
- Migrar gradualmente a APIs asincrónicas y evitar llamadas WCF bloqueadas durante todo el proceso.
- Formalizar cola con lease, visibilidad, retry y dead-letter.
- Reemplazar Thread.Abort por cancelación cooperativa.
- Unificar modelo de threading y aplicar async/await cuando sea seguro.
- Formalizar estados y transiciones en un contrato único.
- Health checks para WCF, SQL, EdgeDriver, sitios y certificados.
- Pruebas de contrato, integración y smoke tests por robot.
- Firma de código y validación de integridad de paquetes/driver.
- Métricas estructuradas y correlación distribuida.

<a id="a-catalogo-de-operaciones-wcf"></a>

## A. Catálogo de operaciones WCF

| Categoría | Operación | Retorno | Parámetros |
|---|---|---|---|
| Catálogo, seguridad y estado de agentes | `GetRPAByKey` | `RPAEntityResponse` | `RPAEntityRequest pRPAEntityRequest` |
| Catálogo, seguridad y estado de agentes | `GetRPAByRoles` | `List<RPAByRolesResponse>` | `RPAByRolesRequest pRPAByRolesRequest` |
| Catálogo, seguridad y estado de agentes | `GetUserRPAPrivileges` | `RPAUserPrivilegesResponse` | `RPARequest pRPARequest` |
| Catálogo, seguridad y estado de agentes | `RPAEntityInsert` | `MessageResponse` | `RPAEntityRequest pRPAEntityRequest` |
| Catálogo, seguridad y estado de agentes | `RPAStatusByNameUpdate` | `MessageResponse` | `RPAEntityRequest pRPAEntityRequest` |
| Ciclo de vida de solicitudes y resultados | `ClosingRPAProcessing` | `RPAInfoResponse` | `RPAInfoRequest pRPAInfoRequest` |
| Ciclo de vida de solicitudes y resultados | `GetRPAInfo` | `RPAInfoResponse` | `RPAInfoRequest pRPAInfoRequest` |
| Ciclo de vida de solicitudes y resultados | `GetRPAResponseByFilter` | `List<RPAResponse>` | `RPAByFilterRequest pRPAByFilterRequest` |
| Ciclo de vida de solicitudes y resultados | `GetRPAResultByFilter` | `List<RPAInfoResponse>` | `RPAByFilterRequest pRPAByFilterRequest` |
| Ciclo de vida de solicitudes y resultados | `GetRPAToProcess` | `RPAInfoResponse` | `RPAInfoRequest pRPAInfoRequest` |
| Ciclo de vida de solicitudes y resultados | `InsertRPAInfo` | `RPAInfoResponse` | `RPAInfoRequest pRPAInfoRequest` |
| Ciclo de vida de solicitudes y resultados | `InsertRPAResult` | `RPAInfoResponse` | `RPAInfoRequest pRPAInfoRequest` |
| Ciclo de vida de solicitudes y resultados | `RPAInfoValidateExpirationPolicy` | `RPAInfoResponse` | `RPAInfoRequest pRPAInfoRequest` |
| Ciclo de vida de solicitudes y resultados | `RPAResultClone` | `RPAInfoResponse` | `RPAInfoRequest pRPAInfoRequest` |
| Ciclo de vida de solicitudes y resultados | `ReactivateRPARequest` | `RPAInfoResponse` | `—` |
| Ciclo de vida de solicitudes y resultados | `RegisterRPARequest` | `RPAResponse` | `RPARequest pRPARequest` |
| Ciclo de vida de solicitudes y resultados | `ReleaseRPARequest` | `RPAInfoResponse` | `—` |
| Diagnóstico y configuración | `TestConfiguration` | `string` | `string pOption` |
| Diagnóstico y configuración | `echo` | `string` | `—` |
| Histórico, paginación y administración de cola | `GetRPAMonitorRoomActionsHistorical` | `RPAMonitorRoomActionsHistoricalResponse` | `RPAMonitorRoomActionsHistoricalRequest pRequest` |
| Histórico, paginación y administración de cola | `GetRPAMonitorRoomRPAShellHistorical` | `RPAMonitorRoomRPAShellHistoricalResponse` | `RPAMonitorRoomRPAShellHistoricalRequest pRequest` |
| Histórico, paginación y administración de cola | `GetRPAMonitorRoomRPAShellPagination` | `RPAMonitorRoomRPAShellPaginationResponse` | `RPAMonitorRoomRPAShellPaginationRequest pRequest` |
| Histórico, paginación y administración de cola | `GetRPARequestCountByServiceId` | `RPARequestCountByServiceIdResponse` | `RPARequestCountByServiceIdRequest pRequest` |
| Histórico, paginación y administración de cola | `GetRPARequestHistorical` | `RPARequestHistoricalResponse` | `RPARequestHistoricalRequest pRequest` |
| Histórico, paginación y administración de cola | `GetRPARequestPaginationByStatus` | `RPARequestPaginationByStatusResponse` | `RPARequestPaginationByStatusRequest pRequest` |
| Histórico, paginación y administración de cola | `GetRPARequestReleaseByServiceId` | `RPARequestReleaseByServiceIdResponse` | `RPARequestReleaseByServiceIdRequest pRequest` |
| Histórico, paginación y administración de cola | `GetRPARunningHistorical` | `RPARunningHistoricalResponse` | `RPARunningHistoricalRequest pRequest` |
| Monitoreo, heartbeat y control remoto | `GetRPAById` | `RPARunningResponse` | `RPAInfoRequest pRPAInfoRequest` |
| Monitoreo, heartbeat y control remoto | `GetRPAMonitorDetail` | `RPAMonitorResponse` | `RPAMonitorRequest pRPAMonitorRequest` |
| Monitoreo, heartbeat y control remoto | `GetRPAMonitorRoomActionsLast` | `RPAMonitorRoomActionsResponse` | `—` |
| Monitoreo, heartbeat y control remoto | `GetRPAMonitorRoomActionsResponse` | `RPAMonitorRoomActionsResponse` | `RPAMonitorRoomActionsRequest vRPAMonitorRoomActionsRequest` |
| Monitoreo, heartbeat y control remoto | `GetRPAMonitorRoomRPAShellResponse` | `RPAMonitorRoomRPAShellResponse` | `string Status` |
| Monitoreo, heartbeat y control remoto | `GetRPARunning` | `RPARunningResponse` | `—` |
| Monitoreo, heartbeat y control remoto | `GetRPAStatusByIdServices` | `RPAStatusByIdServicesResponse` | `RPAStatusByIdServicesRequest pRPAMonitorRequest` |
| Monitoreo, heartbeat y control remoto | `InsertRPAMonitorRoomActionsResponse` | `RPAMonitorRoomActionsResponse` | `RPAMonitorRoomActionsRequest vRPAMonitorRoomActionsRequest` |
| Monitoreo, heartbeat y control remoto | `InsertRPAMonitorRoomRPAShellResponse` | `MessageResponse` | `RPAMonitorRoomRPAShellRequest vRPAMonitorRoomRPAShellRequest` |
| Monitoreo, heartbeat y control remoto | `UpdateRPAMonitorRoomActionsResponse` | `MessageResponse` | `RPAMonitorRoomActionsRequest vRPAMonitorRoomActionsRequest` |
| Versionado de RPADroid Shell | `CheckRPAShellVersion` | `RPAShellVersionResponse` | `RPAShellVersionRequest pRequest` |
| Versionado de RPADroid Shell | `GetPaginationRPAShellVersion` | `RPAShellVersionResponse` | `RPAShellVersionRequest pRequest` |
| Versionado de RPADroid Shell | `GetRPAShellVersion` | `RPAShellVersionResponse` | `RPAShellVersionRequest pRequest` |
| Versionado de RPADroid Shell | `InsertRPAShellVersion` | `RPAShellVersionResponse` | `RPAShellVersionRequest pRequest` |
| Versionado de RPADroid Shell | `UpdateRPAShellVersion` | `RPAShellVersionResponse` | `RPAShellVersionRequest pRequest` |

<a id="b-catalogo-de-procedimientos-almacenados"></a>

## B. Catálogo de procedimientos almacenados

Los propósitos se infieren del nombre y del contexto de llamada; deben validarse contra el SQL oficial.

| Categoría | Procedimiento | Propósito |
|---|---|---|
| Monitoreo y Command Center | `GET_RPA_MONITOR_DATA` | Obtiene información agregada de monitor. |
| Catálogo y estado de agentes | `RPA_BYID_GET` | Obtiene un agente por identificador. |
| Catálogo y estado de agentes | `RPA_BYKEY_GET` | Obtiene entidad RPA por clave. |
| Histórico, consulta y métricas | `RPA_GET_HISTORICAL` | Consulta histórico de agentes. |
| Solicitudes y procesamiento | `RPA_INSERT` | Registra entidad/agente RPA. No reactiva los estados finales `CLOSED` y `STOPPED`; solo vuelve a `RUNNING` una fila cerrada por inactividad cuando la misma instancia consulta la cola. |
| Solicitudes y procesamiento | `RPA_ISPROCESSING` | Determina si un request continúa procesándose. |
| Monitoreo y Command Center | `RPA_MONITOR_ROOM_ACTIONS_GETBYSTATUS` | Obtiene acciones por estado; registra `ATTENDEDDATE` en la primera búsqueda y `COMPLETEDDATE` al caducar la acción. |
| Monitoreo y Command Center | `RPA_MONITOR_ROOM_ACTIONS_GET_LAST` | Obtiene, en modo de solo lectura, la última acción de cada usuario, equipo e `IdService` de las últimas horas, con su estado (`PENDING`, `COMPLETED` o `EXPIRED`). |
| Monitoreo y Command Center | `RPA_MONITOR_ROOM_ACTIONS_GET_HISTORICAL` | Consulta histórico de acciones. |
| Monitoreo y Command Center | `RPA_MONITOR_ROOM_ACTIONS_INSERT` | Registra acción remota y devuelve solo la fila insertada. |
| Monitoreo y Command Center | `RPA_MONITOR_ROOM_ACTIONS_UPDATESTATUS` | Actualiza estado de acción; registra `COMPLETEDDATE` al completarla o al terminarla con `WARNING`. |
| Monitoreo y Command Center | `RPA_MONITOR_ROOM_RPASHELL_GET` | Consulta heartbeats/Shells; marca `STOPPED` los Shells con heartbeat vencido según `RPA_MONITOR_ROOM_HEARTBEAT_TIMEOUT` y `RPA_MONITOR_ROOM_ACTION_EXTRA_MARGIN`. |
| Monitoreo y Command Center | `RPA_MONITOR_ROOM_RPASHELL_GET_HISTORICAL` | Consulta histórico de heartbeats. |
| Monitoreo y Command Center | `RPA_MONITOR_ROOM_RPASHELL_GET_PAGINATION` | Pagina Shells con el mismo criterio de caducidad que `RPA_MONITOR_ROOM_RPASHELL_GET`. |
| Monitoreo y Command Center | `RPA_MONITOR_ROOM_RPASHELL_INSERT` | Inserta heartbeat/diagnóstico. |
| Solicitudes y procesamiento | `RPA_PROCESSING_CLOSING` | Cierra procesamiento. |
| Histórico, consulta y métricas | `RPA_REQUEST_COUNT_BY_SERVICEID` | Cuenta requests por servicio/estado. |
| Solicitudes y procesamiento | `RPA_REQUEST_GET` | Obtiene request. |
| Histórico, consulta y métricas | `RPA_REQUEST_GET_HISTORICAL` | Consulta histórico de requests. |
| Solicitudes y procesamiento | `RPA_REQUEST_INSERT` | Inserta solicitud en cola. |
| Histórico, consulta y métricas | `RPA_REQUEST_PAGINATION_GET_BY_STATUS` | Pagina requests por estado. |
| Solicitudes y procesamiento | `RPA_REQUEST_REACTIVATE` | Reactiva solicitudes. |
| Solicitudes y procesamiento | `RPA_REQUEST_RELEASE` | Libera solicitudes. |
| Solicitudes y procesamiento | `RPA_REQUEST_RELEASE_BY_SERVICEID` | Libera solicitudes antiguas por servicio. |
| Solicitudes y procesamiento | `RPA_REQUEST_VALIDATE_EXPIRATION_POLICY` | Evalúa expiración/clonación. |
| Resultados | `RPA_RESULT_BYFILTER_GET` | Obtiene resultados por filtro. |
| Resultados | `RPA_RESULT_CLONE` | Clona resultado previo. |
| Resultados | `RPA_RESULT_GET` | Obtiene resultado. |
| Resultados | `RPA_RESULT_INSERT` | Inserta resultado. |
| Catálogo y estado de agentes | `RPA_RUNNING_LIST_GET` | Lista agentes activos sin reactivar los estados `CLOSED` y `STOPPED`. |
| Versionado | `RPA_SHELL_VERSION_CHECK` | Valida versión disponible/activa. |
| Versionado | `RPA_SHELL_VERSION_GET` | Obtiene detalle de versión. |
| Versionado | `RPA_SHELL_VERSION_GET_PAGINATION` | Pagina versiones sin devolver el contenido de los instaladores; el binario se descarga por `ROWID`. |
| Versionado | `RPA_SHELL_VERSION_INSERT` | Registra paquete/versión. |
| Versionado | `RPA_SHELL_VERSION_UPDATE` | Actualiza estado/metadatos de versión. |
| Catálogo y estado de agentes | `RPA_STATUSBYNAME_UPDATE` | Actualiza estado por nombre. |
| Catálogo y estado de agentes | `RPA_STATUS_BY_IDSERVICES` | Obtiene estados por IdService. |
| Solicitudes y procesamiento | `RPA_TO_PROCESS_GET` | Punto de entrada de la selección; delega en `RPA_TO_PROCESS_GET_ASYNC`. |
| Solicitudes y procesamiento | `RPA_TO_PROCESS_GET_ASYNC` | Implementa el algoritmo de selección: estado, ventana, filtros, roles, anti-duplicado y registro de instancia. |
| Monitoreo y Command Center | `RPA_VERIFY_MONITOR_CONFIGURATION` | Valida configuración de monitor. |
| Catálogo y estado de agentes | `RPA_WFS_BY_ROLES_GET` | Obtiene servicios permitidos por roles. |

<a id="c-inventario-de-workflows-xaml"></a>

## C. Inventario de workflows XAML

| Archivo | Clase XAML | Argumentos | Estados | Activities/subworkflows frecuentes | Líneas |
|---|---|---|---|---|---:|
| `Apptividad.TimeToYes.RPAWorkFlows/CICAutorizacionWF.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.CICAutorizacionWF` | `rpaMessage: InArgument(aodr:RPAMessage)` | — | `WaitUntilConditionActivity` (11), `ClickElementActivity` (10), `GetValueFromUDCActivity` (7), `SetValueToElementActivity` (5), `ExtractDataActivity` (5), `ValidateElementActivity` (3), `GetNextRPARequestActivity` (2), `UploadFileActivity` (2) | 5146 |
| `Apptividad.TimeToYes.RPAWorkFlows/Consulta_CIC_SUGEF.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Consulta_CIC_SUGEF` | `rpaMessage: InArgument(aodr:RPAMessage)` | — | `GetValueFromUDCActivity` (20), `WaitUntilConditionActivity` (8), `ClickElementActivity` (6), `ValidateRegexMatchWithHTMLActivity` (5), `SetValueToElementActivity` (4), `ExtractDataActivity` (4), `Consulta_CIC_SUGEFKeepAlive` (2), `GetNextRPARequestActivity` (2) | 5941 |
| `Apptividad.TimeToYes.RPAWorkFlows/Consulta_CIC_SUGEFKeepAlive.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Consulta_CIC_SUGEFKeepAlive` | `rpaMessage: InArgument(aodr:RPAMessage)`<br>`webModel: InArgument(aodr:RPAWebModel)`<br>`InOutValidateExpiredSessionCountRetry: InOutArgument(x:Int32)` | — | `GetValueFromUDCActivity` (9), `ValidateRegexMatchWithHTMLActivity` (4), `WaitUntilConditionActivity` (3), `ClickElementActivity` (3), `SetValueToUDCActivity` (2), `LoadUrlActivity` (1), `SetValueToElementActivity` (1), `GetAutomationElementByConditionsActivity` (1) | 2173 |
| `Apptividad.TimeToYes.RPAWorkFlows/Consulta_CIC_SUGEFLogin.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Consulta_CIC_SUGEFLogin` | `InOutRPAMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`OutLoginTime: OutArgument(s:DateTime)` | — | `GetValueFromUDCActivity` (3), `ValidateRegexMatchWithHTMLActivity` (2), `LoadUrlActivity` (1), `WaitUntilConditionActivity` (1), `LoadUrlAndCertificateSelectionActivity` (1), `ExtractDataActivity` (1), `PersistActivity` (1), `CloseWebForm` (1) | 1007 |
| `Apptividad.TimeToYes.RPAWorkFlows/DOWNLOAD_FILES.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.DOWNLOAD_FILES` | `rpaMessage: InArgument(aodr:RPAMessage)` | — | `Main` (1) | 4207 |
| `Apptividad.TimeToYes.RPAWorkFlows/DOWNLOAD_FILES_SM/GetWork.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.DOWNLOAD_FILES_SM.GetWork` | `InOutRPAConstants: InOutArgument(scg:Dictionary(x:String, x:String))`<br>`InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InIsPreviouslyCreatedAnalysis: InArgument(x:Boolean)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`OutDownloadFileInfoList: OutArgument(scg:List(local:DownloadFileInfo))`<br>`OutRegexByDocumentList: OutArgument(scg:Dictionary(x:String, x:String))` | — | `FileCopyToActivity` (3), `GetUDCDetailListActivity` (2), `CreateFolderByDateActivity` (2), `DelayActivity` (2), `GetConstantsFromUdc` (1), `GetFileFromDirectoryActivity` (1), `SendMailActivity` (1), `Recovery` (1) | 2920 |
| `Apptividad.TimeToYes.RPAWorkFlows/DOWNLOAD_FILES_SM/Helpers/GetConstantsFromUdc.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.DOWNLOAD_FILES_SM.Helpers.GetConstantsFromUdc` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutRPAConstants: InOutArgument(scg:Dictionary(x:String, x:String))`<br>`InIdService: InArgument(x:String)` | — | `GetUDCValueFromDetailListActivity` (10), `GetValueFromUDCActivity` (10), `GetUDCDetailListActivity` (1) | 827 |
| `Apptividad.TimeToYes.RPAWorkFlows/DOWNLOAD_FILES_SM/Main.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.DOWNLOAD_FILES_SM.Main` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)` | `GetWork`, `Recovery`, `FinalState`, `SetStatus`, `Process` | `GetWork` (1), `Recovery` (1), `SetStatus` (1), `Process` (1) | 5954 |
| `Apptividad.TimeToYes.RPAWorkFlows/DOWNLOAD_FILES_SM/Process.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.DOWNLOAD_FILES_SM.Process` | `InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InDownloadFileInfoList: InArgument(scg:List(local:DownloadFileInfo))`<br>`InRegexByDocumentList: InArgument(scg:Dictionary(x:String, x:String))`<br>`InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`OutIsCreatedAnalysis: OutArgument(x:Boolean)` | — | `FileCopyToActivity` (2), `SendMailActivity` (2), `SplitPDFActivity` (1), `CreateAttachmentActivity` (1), `CreateAnalysisActivity` (1), `InsertRPAInfoActivity` (1), `PersistActivity` (1), `Recovery` (1) | 2572 |
| `Apptividad.TimeToYes.RPAWorkFlows/EMAIL_ALERT.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.EMAIL_ALERT` | `rpaMessage: InArgument(aodr:RPAMessage)` | — | `Main` (1) | 4207 |
| `Apptividad.TimeToYes.RPAWorkFlows/EMAIL_ALERT_SM/GetWork.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.EMAIL_ALERT_SM.GetWork` | `InOutRPAConstants: InOutArgument(scg:Dictionary(x:String, x:String))`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`OutEmailAlertInfoList: OutArgument(scg:List(local:EmailAlertInfo))` | — | `GetConstantsFromUDC` (1), `GetUDCDetailListActivity` (1), `ReceiveMailActivity` (1), `Recovery` (1) | 1114 |
| `Apptividad.TimeToYes.RPAWorkFlows/EMAIL_ALERT_SM/Helpers/GetConstantsFromUDC_EA.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.EMAIL_ALERT_SM.Helpers.GetConstantsFromUDC` | `InIdService: InArgument(x:String)`<br>`InOutRPAConstants: InOutArgument(scg:Dictionary(x:String, x:String))`<br>`InOutRpaMessage: InOutArgument(aodr:RPAMessage)` | — | `GetValueFromUDCActivity` (13) | 527 |
| `Apptividad.TimeToYes.RPAWorkFlows/EMAIL_ALERT_SM/Helpers/GetLastDateTimeFromXml.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.EMAIL_ALERT_SM.Helpers.GetLastDateTimeFromXml` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InParametersToUdc: InArgument(scg:Dictionary(x:String, x:String))`<br>`InOutXmlDocument: InOutArgument(sx:XmlDocument)`<br>`InXmlPath: InArgument(x:String)`<br>`InTimerType: InArgument(x:String)`<br>`InTimerValue: InArgument(x:String)`<br>`OutLastDateTime: OutArgument(s:DateTime)`<br>`OutTimer: OutArgument(x:TimeSpan)` | — | `GetValueFromUDCActivity` (1), `GetValueFromXml` (1) | 258 |
| `Apptividad.TimeToYes.RPAWorkFlows/EMAIL_ALERT_SM/Helpers/GetValueFromXml.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.EMAIL_ALERT_SM.Helpers.GetValueFromXml` | `InXml: InArgument(x:String)`<br>`InOutXmlDocument: InOutArgument(sx:XmlDocument)`<br>`InXmlPath: InArgument(x:String)`<br>`OutValue: OutArgument(x:String)` | — | — | 228 |
| `Apptividad.TimeToYes.RPAWorkFlows/EMAIL_ALERT_SM/Helpers/UpdateXml.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.EMAIL_ALERT_SM.Helpers.UpdateXml` | `InXmlPath: InArgument(x:String)`<br>`InXmlDocument: InArgument(sx:XmlDocument)`<br>`InElementsToUpdateList: InArgument(scg:Dictionary(x:String, x:String))`<br>`InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InParametersToUdc: InArgument(scg:Dictionary(x:String, x:String))` | — | `SetValueToUDCActivity` (1) | 503 |
| `Apptividad.TimeToYes.RPAWorkFlows/EMAIL_ALERT_SM/Main.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.EMAIL_ALERT_SM.Main` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)` | `GetWork`, `Recovery`, `FinalState`, `SetStatus`, `Process` | `GetWork` (1), `Recovery` (1), `SetStatus` (1), `Process` (1) | 5859 |
| `Apptividad.TimeToYes.RPAWorkFlows/EMAIL_ALERT_SM/Process.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.EMAIL_ALERT_SM.Process` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`InEmailAlertInfo: InArgument(local:EmailAlertInfo)`<br>`InMailMessage: InArgument(snm:MailMessage)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))` | — | `GetLastDateTimeFromXml` (2), `UpdateXml` (2), `GetValueFromUDCActivity` (1), `ExecuteSentenceActivity` (1), `GetValueFromXml` (1), `SendMailActivity` (1), `InsertRPAInfoActivity` (1), `PersistActivity` (1) | 3570 |
| `Apptividad.TimeToYes.RPAWorkFlows/ETAX_CONSULTA_CONTRIBUYENTE.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.ETAX_CONSULTA_CONTRIBUYENTE` | `rpaMessage: InArgument(aodr:RPAMessage)` | — | `Main` (1) | 10650 |
| `Apptividad.TimeToYes.RPAWorkFlows/ETAX_CONSULTA_CONTRIBUYENTE_SM/GetWork.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.ETAX_CONSULTA_CONTRIBUYENTE_SM.GetWork` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InOutRPAConstants: InOutArgument(scg:Dictionary(x:String, x:String))`<br>`OutWorkflowErrorMessage: OutArgument(x:String)` | — | `GetConstantsFromUdc` (1), `KeepAlive` (1), `GetNextRPARequestActivity` (1), `Recovery` (1) | 3241 |
| `Apptividad.TimeToYes.RPAWorkFlows/ETAX_CONSULTA_CONTRIBUYENTE_SM/Helpers/GetConstantsFromUdc.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.ETAX_CONSULTA_CONTRIBUYENTE_SM.Helpers.GetConstantsFromUdc` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutRPAConstants: InOutArgument(scg:Dictionary(x:String, x:String))`<br>`InIdService: InArgument(x:String)` | — | `GetUDCValueFromDetailListActivity` (33), `GetUDCDetailListActivity` (1) | 1366 |
| `Apptividad.TimeToYes.RPAWorkFlows/ETAX_CONSULTA_CONTRIBUYENTE_SM/Helpers/GetRegexByFiled.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.ETAX_CONSULTA_CONTRIBUYENTE_SM.Helpers.GetRegexByFiled` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InFiled: InArgument(x:String)`<br>`InXmlValidationRegexList: InArgument(x:String)`<br>`OutRegex: OutArgument(x:String)` | — | — | 304 |
| `Apptividad.TimeToYes.RPAWorkFlows/ETAX_CONSULTA_CONTRIBUYENTE_SM/Helpers/RealizarConsultaYObtenerRespuesta.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.ETAX_CONSULTA_CONTRIBUYENTE_SM.Helpers.RealizarConsultaYObtenerRespuesta` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InIsResolveCaptcha: InArgument(x:Boolean)`<br>`InButtonId: InArgument(x:String)`<br>`InWorkflowSequence: InArgument(x:String)`<br>`OutWebSiteError: OutArgument(x:String)` | — | `ResolveCaptcha` (1), `ClickElementActivity` (1), `ValidateMaxRetry` (1), `ExtractDataActivity` (1) | 884 |
| `Apptividad.TimeToYes.RPAWorkFlows/ETAX_CONSULTA_CONTRIBUYENTE_SM/Init.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.ETAX_CONSULTA_CONTRIBUYENTE_SM.Init` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))` | — | `InitWebBrowser` (1) | 1373 |
| `Apptividad.TimeToYes.RPAWorkFlows/ETAX_CONSULTA_CONTRIBUYENTE_SM/KeepAlive.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.ETAX_CONSULTA_CONTRIBUYENTE_SM.KeepAlive` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InOutLastDateKeepAlive: InOutArgument(s:DateTime)` | — | `SetValueToUDCActivity` (2), `ValidatingAfterClick` (2), `LoadUrlActivity` (1), `ClickElementByRegexExpressionActivity` (1), `DelayActivity` (1), `ValidateMaxRetry` (1), `Recovery` (1), `Init` (1) | 2677 |
| `Apptividad.TimeToYes.RPAWorkFlows/ETAX_CONSULTA_CONTRIBUYENTE_SM/Main.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.ETAX_CONSULTA_CONTRIBUYENTE_SM.Main` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)` | `Init`, `Recovery`, `FinalState`, `GetWork`, `SetStatus`, `Process` | `GetConstantsFromUdc` (1), `Init` (1), `Recovery` (1), `GetWork` (1), `SetStatus` (1), `Process` (1) | 13679 |
| `Apptividad.TimeToYes.RPAWorkFlows/ETAX_CONSULTA_CONTRIBUYENTE_SM/Process.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.ETAX_CONSULTA_CONTRIBUYENTE_SM.Process` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InOutCaptchaExtendedProperties: InOutArgument(sxl:XElement)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)` | — | `SetValueToElementActivity` (12), `GetRegexByFiled` (11), `SetValueToUDCActivity` (4), `EnqueueProvisioningCaptchaActivity` (3), `ValidateMaxRetry` (3), `ClickElementActivity` (3), `GetElementValueActivity` (3), `LoadUrlActivity` (2) | 6436 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/GetWork.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.GetWork` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InOutLoginTime: InOutArgument(s:DateTime)`<br>`InOutRPAConstants: InOutArgument(scg:Dictionary(x:String, x:String))`<br>`OutWorkflowErrorMessage: OutArgument(x:String)` | — | `GetConstantsFromUdc` (1), `KeepAlive` (1), `GetNextRPARequestActivity` (1) | 6269 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Helpers/AgenteGAUDIAuthentication.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Helpers.AgenteGAUDIAuthentication` | `InIsValidateSignatureMatchCertificate: InArgument(x:Boolean)`<br>`InUDCDigitalSigner: InArgument(x:String)`<br>`InButtonParams: InArgument(scg:Dictionary(x:String, x:String))`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`OutIsSignerSuccessfully: OutArgument(x:Boolean)` | — | `ValidateMaxRetry` (4), `EvaluateRegex` (2), `ClickElementWithoutLoadingActivity` (1), `ClickElementByAttributeValueActivity` (1), `ValidatingAfterClick` (1), `ValidateRegexMatchWithHTMLActivity` (1), `AuthenticateDigitalSignatureActivity` (1), `WaitUntilConditionActivity` (1) | 2523 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Helpers/AgenteGAUDIValidateConnected.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Helpers.AgenteGAUDIValidateConnected` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InOutLastDateAgenteGAUDIValidateConnected: InArgument(s:DateTime)` | — | `ConnectDigitalSignatureIfNotAlreadyActivity` (2), `WaitUntilUserReadyActivity` (1) | 434 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Helpers/ConsultarPadron.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Helpers.ConsultarPadron` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InCustomerId: InArgument(x:String)`<br>`InPersonType: InArgument(x:String)`<br>`OutIsAuthorized: OutArgument(x:Boolean)`<br>`OutCustomerName: OutArgument(x:String)`<br>`OutMessageError: OutArgument(x:String)` | — | `ValidatingAfterClick` (3), `SetValueToElementActivity` (2), `ValidateElementActivity` (2), `LoadUrlActivity` (1), `ClickElementByRegexExpressionActivity` (1), `ClickElementActivity` (1) | 2052 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Helpers/EvaluateRegex.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Helpers.EvaluateRegex` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InRegex: InArgument(x:String)`<br>`InHTMLBaseElementIdentifierOPTIONAL: InArgument(x:String)`<br>`OutMatchResult: OutArgument(x:Boolean)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)` | — | — | 362 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Helpers/GenerarReporte.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Helpers.GenerarReporte` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InCustomerId: InArgument(x:String)`<br>`InPersonType: InArgument(x:String)`<br>`InIsAuthorized: InArgument(x:Boolean)`<br>`OutMessageSuccess: OutArgument(x:String)`<br>`OutMessageError: OutArgument(x:String)` | — | `ValidatingAfterClick` (3), `SetValueToElementActivity` (3), `ClickElementByRegexExpressionActivity` (2), `LoadUrlActivity` (1) | 2127 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Helpers/GetConstantsFromUdc.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Helpers.GetConstantsFromUdc` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutRPAConstants: InOutArgument(scg:Dictionary(x:String, x:String))`<br>`InIdService: InArgument(x:String)` | — | `GetUDCValueFromDetailListActivity` (122), `GetUDCDetailListActivity` (1) | 4598 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Helpers/IncluirAutorizacion.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Helpers.IncluirAutorizacion` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InCustomerName: InArgument(x:String)`<br>`InCustomerId: InArgument(x:String)`<br>`InCustomerIdType: InArgument(x:String)`<br>`InPersonType: InArgument(x:String)`<br>`InAttachmentPathFromRequest: InArgument(x:String)`<br>`InIsBatch: InArgument(x:Boolean)`<br>`InIsAuthorized: InArgument(x:Boolean)`<br>`InOutIsAuthorizationCompletedByRPA: InOutArgument(x:Boolean)`<br>`OutIsAuthorizedByRPA: OutArgument(x:Boolean)`<br>`OutMessageSuccess: OutArgument(x:String)`<br>`OutMessageError: OutArgument(x:String)` | — | `DelayActivity` (5), `ValidatingAfterClick` (4), `ClickElementByRegexExpressionActivity` (3), `SetValueToElementActivity` (3), `ValidateRequiredAttachmentsActivity` (2), `UploadFileActivity` (2), `CreateAttachmentActivity` (1), `LoadUrlActivity` (1) | 5659 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Helpers/Login.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Helpers.Login` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))` | — | `ValidatingAfterClick` (3), `LoadUrlActivity` (1), `AgenteGAUDIValidateConnected` (1), `ClickElementByAttributeValueActivity` (1), `ClickElementActivity` (1), `SetValueToElementByRegexExpressionActivity` (1), `AgenteGAUDIAuthentication` (1), `LoadUrlAndCertificateSelectionActivity` (1) | 4447 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Helpers/ValidatingExpiredSession.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Helpers.ValidatingExpiredSession` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`OutIsSessionExpired: OutArgument(x:Boolean)`<br>`OutIsSessionReactivated: OutArgument(x:Boolean)` | — | `ValidateRegexMatchWithHTMLActivity` (3), `ClickElementByRegexExpressionActivity` (2), `WaitUntilConditionActivity` (1), `Login` (1), `ValidateMaxRetry` (1) | 3521 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Init.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Init` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))` | — | `InitWebBrowser` (1), `Login` (1) | 1798 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/KeepAlive.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.KeepAlive` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InIsMakesAlternateFlow: InArgument(x:Boolean)`<br>`InOutLastDateKeepAlive: InOutArgument(s:DateTime)`<br>`InOutLastDateAgenteGAUDIValidateConnected: InOutArgument(s:DateTime)` | — | `ValidatingAfterClick` (3), `AgenteGAUDIValidateConnected` (2), `ValidateMaxRetry` (2), `ClickElementByRegexExpressionActivity` (1), `LoadUrlActivity` (1), `ConsultarPadron` (1), `ValidatingExpiredSession` (1), `DelayActivity` (1) | 8145 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Main.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Main` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)` | `Init`, `Recovery`, `FinalState`, `GetWork`, `SetStatus`, `Process` | `GetConstantsFromUdc` (1), `Init` (1), `Recovery` (1), `GetWork` (1), `SetStatus` (1), `Process` (1) | 17895 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/Process.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.Process` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`OutWorkflowErrorMessage: OutArgument(x:String)` | — | `ConsultarPadron` (2), `ValidatingExpiredSession` (2), `ValidateMaxRetry` (2), `IncluirAutorizacion` (1), `GenerarReporte` (1), `ExtractDataActivity` (1) | 16837 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/SUGEF_CIC_AUTORIZAR.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.SUGEF_CIC_AUTORIZAR` | `rpaMessage: InArgument(aodr:RPAMessage)` | — | `Main` (1) | 10650 |
| `Apptividad.TimeToYes.RPAWorkFlows/SUGEF_CIC/SUGEF_CIC_CONSULTAR.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.SUGEF_CIC.SUGEF_CIC_CONSULTAR` | `rpaMessage: InArgument(aodr:RPAMessage)` | — | `Main` (1) | 10650 |
| `Apptividad.TimeToYes.RPAWorkFlows/VerificateKeepAlive.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.VerificateKeepAlive` | `rpaMessage: InArgument(aodr:RPAMessage)`<br>`webModel: InArgument(aodr:RPAWebModel)` | — | `ClickElementActivity` (3), `LoadUrlActivity` (2), `SetValueToElementActivity` (2), `WaitUntilConditionActivity` (1) | 419 |
| `Apptividad.TimeToYes.RPAWorkFlows/VerificateWF.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.VerificateWF` | `rpaMessage: InArgument(aodr:RPAMessage)` | — | `GetValueFromUDCActivity` (30), `ValidateRegexMatchWithHTMLActivity` (8), `ClickElementActivity` (7), `WaitUntilConditionActivity` (5), `ExtractDataActivity` (4), `SetValueToElementActivity` (4), `LoadUrlActivity` (3), `PersistActivity` (2) | 4731 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/ConfigWebBrowserEdge.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.ConfigWebBrowserEdge` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InIsAllowDownloads: InArgument(x:String)`<br>`InUrlWebSite: InArgument(x:String)`<br>`InDownloadsPath: InArgument(x:String)`<br>`InIsBlockPopUp: InArgument(x:String)` | — | `ClickElementWithoutLoadingActivity` (4), `SetValueToElementActivity` (4), `LoadUrlActivity` (3), `GetAutomationElementByConditionsActivity` (2), `ClickElementByAttributeValueActivity` (1), `SetElementValueActivity` (1), `ClickElementActivity` (1) | 754 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/Init.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.Init` | `InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`InTypeWebModelOPTIONAL: InArgument(x:String)`<br>`InEnableEdgeConfigOPTIONAL: InArgument(x:String)`<br>`InIsAllowDownloadsOPTIONAL: InArgument(x:String)`<br>`InUrlWebSiteOPTIONAL: InArgument(x:String)`<br>`InDownloadsPathOPTIONAL: InArgument(x:String)`<br>`InIsBlockPopUpOPTIONAL: InArgument(x:String)`<br>`InPostJavaScriptExecutionOPTIONAL: InArgument(x:String)` | — | `InitWebBrowser` (1), `LoadUrlBase` (1) | 3170 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/InitWebBrowser.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.InitWebBrowser` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`InTypeWebModelOPTIONAL: InArgument(x:String)`<br>`InEnableEdgeConfigOPTIONAL: InArgument(x:String)`<br>`InIsAllowDownloadsOPTIONAL: InArgument(x:String)`<br>`InUrlWebSiteOPTIONAL: InArgument(x:String)`<br>`InDownloadsPathOPTIONAL: InArgument(x:String)`<br>`InIsBlockPopUpOPTIONAL: InArgument(x:String)` | — | `Recovery` (2), `GetValueFromUDCActivity` (1), `InitializeWebForm` (1), `ValidateMaxRetry` (1), `ConfigWebBrowserEdge` (1) | 1746 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/LoadUrlBase.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.LoadUrlBase` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InRegexToValidateExpiredSessionOPTIONAL: InArgument(x:String)`<br>`InPostJavaScriptExecutionOPTIONAL: InArgument(x:String)` | — | `LoadUrlActivity` (2), `ValidateRegexMatchWithHTMLActivity` (1), `ValidateWebSite` (1), `ValidateMaxRetry` (1), `Recovery` (1) | 1953 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/Recovery.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.Recovery` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InException: InArgument(s:Exception)`<br>`InHandleAdditionalExceptions: InArgument(x:String)`<br>`InSourceOPTIONAL: InArgument(x:String)` | — | `DelayActivity` (12) | 822 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/ResolveCaptcha.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.ResolveCaptcha` | `InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InOutRpaMessage: InArgument(aodr:RPAMessage)`<br>`InOutWebModel: InArgument(aodr:RPAWebModel)` | — | `ValidateRegexMatchWithHTMLActivity` (2), `SetValueToUDCActivity` (2), `WaitUntilConditionActivity` (1), `ResolveCaptchaActivity` (1), `WaitUntilCaptchaResolvedActivity` (1) | 514 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/SetStatus.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.SetStatus` | `InIsDoInsertRPAInfo: InArgument(x:Boolean)`<br>`InIsGoBackToHome: InArgument(x:Boolean)`<br>`InIsValidateBeforeInsertRPAInfo: InArgument(x:Boolean)`<br>`InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InOutWorkflowErrorMessage: InOutArgument(x:String)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InRegexToValidateExpiredSessionOPTIONAL: InArgument(x:String)` | — | `PersistActivity` (2), `InsertRPAInfoActivity` (2), `LoadUrlBase` (1) | 2273 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/ValidateMaxRetry.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.ValidateMaxRetry` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InMaxRetryNumber: InArgument(x:Int32)`<br>`InOutRetryCounter: InOutArgument(x:Int32)`<br>`OutContinueTrying: OutArgument(x:Boolean)` | — | — | 226 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/ValidateWebSite.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.ValidateWebSite` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`OutWorkflowErrorMessage: OutArgument(x:String)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InBaseElementIdOPTIONAL: InArgument(x:String)`<br>`InRegexToValidateOPTIONAL: InArgument(x:String)`<br>`InUrlRetryOPTIONAL: InArgument(x:String)`<br>`InRegexToValidateExpiredSessionOPTIONAL: InArgument(x:String)` | — | `WaitUntilConditionActivity` (2), `ValidateRegexMatchWithHTMLActivity` (2), `LoadUrlActivity` (2), `ValidateMaxRetry` (1), `Recovery` (1) | 1597 |
| `Apptividad.TimeToYes.RPAWorkFlows.Utils/ValidatingAfterClick.xaml` | `Apptividad.TimeToYes.RPAWorkFlows.Utils.ValidatingAfterClick` | `InOutRpaMessage: InOutArgument(aodr:RPAMessage)`<br>`InOutWebModel: InOutArgument(aodr:RPAWebModel)`<br>`InRPAConstants: InArgument(scg:Dictionary(x:String, x:String))`<br>`InConfigValidateRegexOPTIONAL: InArgument(scg:Dictionary(x:String, x:String))`<br>`InRegexToValidateSuccess: InArgument(x:String)`<br>`InRegexToValidateError: InArgument(x:String)`<br>`InRegexToWaitListOPTIONAL: InArgument(scg:List(x:String))`<br>`OutIsContinueAfterWait: OutArgument(x:Boolean)`<br>`OutRegexMatchResultSuccess: OutArgument(x:String)`<br>`OutRegexMatchResultError: OutArgument(x:String)` | — | `ValidateRegexMatchWithHTMLActivity` (2), `WaitUntilConditionActivity` (1), `ValidateMaxRetry` (1) | 1236 |

<a id="d-catalogo-completo-de-activities"></a>

## D. Catálogo completo de Activities

Los argumentos son los declarados directamente por cada clase. Además heredan argumentos y comportamiento de su BaseActivity.

### D.1 WebActivities

#### AuthenticateDigitalSignatureActivity

- **Archivo:** `AuthenticateDigitalSignatureActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 695 líneas
- **Propósito:** Autenticarse en firma digital. Utilizado en el RPA de CICOC_REPORTE_CREDITICIO (clientes: MONIFAICR, UNICOMERCR), para firmar la declaración jurada en la aplicación de escritorio de “Agente GAUDI” del BCCR.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `OutArgument` | `bool` | `OutIsSuccessDigitalSignature` |
  | `OutArgument` | `string` | `OutErrorMessage` |

#### ClickElementActivity

- **Archivo:** `ClickElementActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 94 líneas
- **Propósito:** Hacer click a un elemento HTML por identificador y esperar que recargue la página.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InElementIdentifier` |
  | `InArgument` | `Boolean?` | `InNewWindowsAvailableOPTIONAL` |

#### ClickElementByAttributeValueActivity

- **Archivo:** `ClickElementByAttributeValueActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 97 líneas
- **Propósito:** Hacer click a un elemento HTML por nombre atributo y valor de atributo.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InAttributeIdentifier` |
  | `InArgument` | `string` | `InValueIdentifier` |
  | `InArgument` | `string` | `InTagIdentifier` |
  | `InArgument` | `Boolean?` | `InWithoutLoadingOPTIONAL` |

#### ClickElementByRegexExpressionActivity

- **Archivo:** `ClickElementByRegexExpressionActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 106 líneas
- **Propósito:** Hace click al primer elemento que coincida con la expresión regular establecida en el argumento de InElementRegexExpression.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InElementRegexExpression` |
  | `InArgument` | `string` | `InTagElementOPTIONAL` |
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |
  | `InArgument` | `Boolean?` | `InWithoutLoadingOPTIONAL` |

#### ClickElementWithoutLoadingActivity

- **Archivo:** `ClickElementWithoutLoadingActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 70 líneas
- **Propósito:** Hacer click a un elemento HTML por identificador y no esperar que recargue la página.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InElementIdentifier` |

#### ClickValidatingElementsActivity

- **Archivo:** `ClickValidatingElementsActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 183 líneas
- **Propósito:** Hacer click a un elemento HTML por identificador y para los casos donde la página no recarga, pero si se actualiza algún elemento.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InElementIdentifier` |
  | `InArgument` | `string` | `InExistingElementsComparisonOperatorOPTIONAL` |
  | `InArgument` | `int?` | `InWaitSecondsToCloseOPTIONAL` |

#### CloseWebForm

- **Archivo:** `CloseWebForm.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 91 líneas
- **Propósito:** Cerrar navegador web, de la referencia del contexto que contiene la propiedad WebModel de BaseWebActivity.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `Boolean?` | `InIsRecycleWebModelOPTIONAL` |

#### ConvertHtmlToPdfActivity

- **Archivo:** `ConvertHtmlToPdfActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 261 líneas
- **Propósito:** Crear un archivo PDF a partir de un elemento HTML.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InHtmlOPTIONAL` |
  | `OutArgument` | `string` | `OutFilePath` |

#### DownloadFileActivity

- **Archivo:** `DownloadFileActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 590 líneas
- **Propósito:** Descargar un archivo, haciendo click a un elemento HTML.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `OutArgument` | `string` | `OutDownloadedFilePathOPTIONAL` |
  | `OutArgument` | `string` | `OutDownloadedFileExtensionOPTIONAL` |

#### EnqueueProvisioningCaptchaActivity

- **Archivo:** `EnqueueProvisioningCaptchaActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 175 líneas
- **Propósito:** Construye las propiedades extendidas de un captcha desde el DOM y registra una solicitud de aprovisionamiento en el servicio Decaptcha para resolución desacoplada.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |
  | `OutArgument` | `bool` | `OutIsSuccessful` |
  | `OutArgument` | `string` | `OutMessageResult` |
  | `InOutArgument` | `XElement` | `InOutCaptchaExtendedPropertiesOPTIONAL` |

#### ExtractDataActivity

- **Archivo:** `ExtractDataActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 379 líneas
- **Propósito:** Extraer del navegador web, los datos (que se hayan configurado) del resultado del sitio web. Todos los datos extraídos se almacenan en la propiedad WFMessage.RPAInfo.XmlResult.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InPersistTypes` |
  | `InArgument` | `string` | `InElementIdentifierOPTIONAL` |
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |
  | `InArgument` | `Boolean?` | `InUseRegexToExtractTablesOPTIONAL` |

#### GenerateReportActivity

- **Archivo:** `GenerateReportActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 514 líneas
- **Propósito:** Genera un reporte (según configuración en UDC), se almacena en un archivo y se sube a una página web, haciendo click en un elemento HTML.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InCustomerName` |

#### GetElementValueActivity

- **Archivo:** `GetElementValueActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 131 líneas
- **Propósito:** Obtener el contenido de un elemento HTML.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InIdentifierType` |
  | `InArgument` | `string` | `InElementIdentifier` |
  | `OutArgument` | `string` | `OutElementValue` |
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |

#### GetPopUpUrlActivity

- **Archivo:** `GetPopUpUrlActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 201 líneas
- **Propósito:** Obtener la dirección URL de una ventana emergente. El activity hace click en un elemento HTML que invoca una ventana emergente, para obtener la dirección la URL de la ventana emergente.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InActionType` |
  | `InArgument` | `string` | `InValue` |
  | `OutArgument` | `string` | `OutURL` |
  | `InArgument` | `string` | `InElementIdentifier` |
  | `InArgument` | `int?` | `InWaitSecondsToCloseOPTIONAL` |

#### InitializeWebForm

- **Archivo:** `InitializeWebForm.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 173 líneas
- **Propósito:** Inicializa una nueva instancia de navegador web (según configuración de UDC).
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `Boolean` | `InTryToGetRecycledWebModel` |
  | `InArgument` | `Boolean` | `InIsExternalWebModel` |
  | `InArgument` | `string` | `InTypeWebModelOPTIONAL` |
  | `OutArgument` | `Boolean` | `OutIsRecycleWebModel` |

#### LoadUrlActivity

- **Archivo:** `LoadUrlActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 148 líneas
- **Propósito:** Cargar una dirección URL en el navegador web.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InURL` |
  | `InArgument` | `bool?` | `InClearCache` |
  | `InArgument` | `bool` | `InGetUrlFromActivity` |
  | `InArgument` | `bool?` | `InScriptErrorsSuppressedOPTIONAL` |
  | `InArgument` | `bool?` | `InWaitUntilPageLoadedOPTIONAL` |
  | `InArgument` | `string` | `InIsOnlyRefreshOPTIONAL` |

#### LoadUrlAndCertificateSelectionActivity

- **Archivo:** `LoadUrlAndCertificateSelectionActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 921 líneas
- **Propósito:** Cargar una dirección URL en el navegador web y autenticarse en el certificado (ventana de Windows Security) de una firma digital.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InURL` |
  | `InArgument` | `bool?` | `InScriptErrorsSuppressedOPTIONAL` |
  | `InArgument` | `string` | `InUserCertificateNameValue` |
  | `InArgument` | `string` | `InUserCertificatePINValueOPTIONAL` |
  | `InArgument` | `string` | `InUserCertificateDeviceValueOPTIONAL` |
  | `InArgument` | `Boolean?` | `InIsEnabledSelectDeviceOPTIONAL` |
  | `InArgument` | `Boolean?` | `InIsMustSetPinOPTIONAL` |
  | `InArgument` | `string` | `InSuccessPageRegexOPTIONAL` |
  | `InArgument` | `string` | `InSuccessPageIdentifierOPTIONAL` |
  | `InArgument` | `int?` | `InTimeOutSecondsOPTIONAL` |
  | `OutArgument` | `Boolean` | `OutSuccessSelection` |
  | `OutArgument` | `Boolean` | `OutIncorrectPin` |

#### MergeAndUpLoadFileActivity

- **Archivo:** `MergeAndUpLoadFileActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 446 líneas
- **Propósito:** Genera un reporte (según configuración de UDC), a partir de los archivos adjuntos en TTY de un análisis, se almacena en un archivo y se sube a una página web, haciendo click en un elemento HTML. Utilizado en los RPAs de CIC_AUTORIZACIONES (clientes: DAVICR, SBCR, BCR, BACCR) y CICOC_REPORTE_CREDITICIO (clientes: MONIFAICR, UNICOMERCR).
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `OutArgument` | `string` | `OutErrorMessage` |
  | `InArgument` | `string` | `InCustomerName` |

#### ResolveCaptchaActivity

- **Archivo:** `ResolveCaptchaActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 819 líneas
- **Propósito:** Resolver captchas de seguridad.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InImgCaptchaIdentifier` |
  | `InArgument` | `string` | `InTbCptchaIdentifier` |
  | `InArgument` | `string` | `InGetHTMLElementTypeOPTIONAL` |
  | `InArgument` | `string` | `InGetHTMLElementTagNameOPTIONAL` |
  | `InArgument` | `string` | `InGetHTMLElementAtributeNameOPTIONAL` |
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |
  | `InArgument` | `Boolean?` | `InGetImgCaptchaByCacheOPTIONAL` |
  | `InArgument` | `Boolean?` | `InUseCQCommandOPTIONAL` |
  | `OutArgument` | `int` | `OutCaptcha_Id` |
  | `OutArgument` | `String` | `OutInCaptcha_TaskId_ServiceKey` |
  | `OutArgument` | `String` | `OutInCaptcha_ServiceSolved` |
  | `InArgument` | `string` | `InCaptchaTypeIdentifierOPTIONAL` |
  | `InArgument` | `int?` | `InWaitSecondsToCloseOPTIONAL` |

#### RestartExternalBrowserActivity

- **Archivo:** `RestartExternalBrowserActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 40 líneas
- **Propósito:** Reiniciar el navegador web de la referencia del contexto en la propiedad de WebModel.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `OutArgument` | `Boolean` | `InSuccessAction` |

#### SelectCheckboxActivity

- **Archivo:** `SelectCheckboxActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 86 líneas
- **Propósito:** Seleccionar o marcar una caja de verificación de un elemento HTML por identificador.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InElementIdentifier` |
  | `InArgument` | `Boolean?` | `InIsCheckedOPTIONAL` |

#### SelectCheckboxByRegexActivity

- **Archivo:** `SelectCheckboxByRegexActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 98 líneas
- **Propósito:** Seleccionar o marcar una caja de verificación de un elemento HTML al primer elemento que coincida con la expresión regular establecida en el argumento de InElementRegexExpression.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InElementRegexExpression` |
  | `InArgument` | `string` | `InTagElementOPTIONAL` |
  | `InArgument` | `Boolean?` | `InIsCheckedOPTIONAL` |
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |

#### SetValueToElementActivity

- **Archivo:** `SetValueToElementActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 136 líneas
- **Propósito:** Establecer un valor a un elemento HTML por identificador.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InValue` |
  | `InArgument` | `Boolean` | `InIsEncrypted` |
  | `InArgument` | `string` | `InElementIdentifier` |

#### SetValueToElementByRegexExpressionActivity

- **Archivo:** `SetValueToElementByRegexExpressionActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 161 líneas
- **Propósito:** Establecer un valor al primer elemento HTML que coincida con la expresión regular establecida en el argumento de InElementRegexExpression.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InValue` |
  | `InArgument` | `string` | `InElementRegexExpression` |
  | `InArgument` | `string` | `InTagElementOPTIONAL` |
  | `InArgument` | `Boolean?` | `InIsEncryptedOPTIONAL` |
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |

#### SignFileActivity

- **Archivo:** `SignFileActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 521 líneas
- **Propósito:** Firmar un documento, usando un certificado de firma digital.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `Boolean?` | `InIsAddTimeStamp` |

#### UpLoadIdActivity

- **Archivo:** `UpLoadIdActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 374 líneas
- **Propósito:** A partir de los archivos adjuntos en TTY de una cédula (con imágenes de frente y de atrás de la cédula), se genera un documento y se sube a una página web, haciendo click en un elemento HTML. Utilizado en los RPAs de CIC_AUTORIZACIONES (clientes: DAVICR, SBCR, BCR, BACCR) y CICOC_REPORTE_CREDITICIO (clientes: MONIFAICR, UNICOMERCR).
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InCustomerName` |

#### UploadFileActivity

- **Archivo:** `UploadFileActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 237 líneas
- **Propósito:** Subir un archivo adjunto a una página web, haciendo click en un elemento HTM.
- **Argumentos declarados:**
  - No se detectaron propiedades de argumento declaradas directamente; utiliza contexto heredado o configuración.

#### ValidateElementActivity

- **Archivo:** `ValidateElementActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 184 líneas
- **Propósito:** Evalúa si existe un elemento HTML.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `Boolean?` | `InUseRegexToExtractTables` |
  | `OutArgument` | `bool` | `OutResult` |
  | `OutArgument` | `string` | `OutValueResult` |

#### ValidateRegexMatchWithHTMLActivity

- **Archivo:** `ValidateRegexMatchWithHTMLActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 198 líneas
- **Propósito:** Evaluar una expresión regular en el HTML de una página web.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `String` | `InExpressionToValidate` |
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |
  | `InArgument` | `bool?` | `InWaitToLoadPageOPTIONAL` |
  | `InArgument` | `bool?` | `InRemoveHTMLTagsToResultOPTIONAL` |
  | `InArgument` | `bool?` | `InMultiMatchOPTIONAL` |
  | `InArgument` | `bool?` | `InGetValueFromGroup` |
  | `OutArgument` | `String` | `OutExpressionMatchedResult` |
  | `OutArgument` | `Boolean` | `OutIsExpressionMatched` |

#### WaitUntilCaptchaResolvedActivity

- **Archivo:** `WaitUntilCaptchaResolvedActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 340 líneas
- **Propósito:** Esperar hasta que el usuario resuelva manualmente el captcha.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InCaptchaIdentifier` |
  | `InArgument` | `int?` | `InWaitSecondsToCloseOPTIONAL` |
  | `InArgument` | `string` | `InMessageToWaitReadyOPTIONAL` |
  | `InArgument` | `string` | `InMessageToTimeOutOPTIONAL` |
  | `InArgument` | `string` | `InRegexToCloseOPTIONAL` |
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |
  | `InArgument` | `int?` | `InXPositionOPTIONAL` |
  | `InArgument` | `int?` | `InYPositionOPTIONAL` |

#### WaitUntilConditionActivity

- **Archivo:** `WaitUntilConditionActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.WebActivities`
- **Clase base:** `BaseWebActivity`
- **Tamaño aproximado:** 149 líneas
- **Propósito:** Esperar hasta que se cumpla una condición. Con `InIsCompleteWhenNoMatchOPTIONAL` en `true`, el resultado se considera exitoso cuando ninguna de las expresiones configuradas aparece en el HTML.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InHTMLBaseElementIdentifierOPTIONAL` |
  | `InArgument` | `int?` | `InWaitSecondsToCloseOPTIONAL` |
  | `InArgument` | `bool?` | `InThrowTimeOutExceptionOPTIONAL` |
  | `InArgument` | `bool?` | `InIsCompleteWhenNoMatchOPTIONAL` |
  | `OutArgument` | `bool` | `OutConditionFound` |

### D.2 UtilsActivities

#### AppendAUXILIARBillExcelActivity

- **Archivo:** `AppendAUXILIARBillExcelActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 314 líneas
- **Propósito:** Agrega datos de facturación auxiliar a un libro de Excel conforme a la estructura esperada por los procesos fiscales integrados.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InBillPath` |
  | `InArgument` | `string` | `InExcelFilePath` |
  | `InArgument` | `string` | `InExcelSheetName` |
  | `InArgument` | `string` | `InReceptorCompany` |
  | `InArgument` | `int` | `InAppendRow` |
  | `InArgument` | `string` | `InTypeFile` |
  | `InArgument` | `string` | `InDelimiterOptional` |
  | `OutArgument` | `bool` | `OutIsSuccessful` |
  | `OutArgument` | `string` | `OutTechnicalMessage` |
  | `OutArgument` | `string` | `OutUserMessage` |

#### AppendSATBillExcelActivity

- **Archivo:** `AppendSATBillExcelActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 269 líneas
- **Propósito:** Agrega datos de una factura SAT a un libro de Excel y devuelve el resultado del procesamiento.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InBillPath` |
  | `InArgument` | `string` | `InExcelFilePath` |
  | `InArgument` | `string` | `InExcelSheetName` |
  | `InArgument` | `int` | `InAppendRow` |
  | `InArgument` | `string` | `InRFCReceptorFilter` |
  | `OutArgument` | `bool` | `OutIsSuccessful` |
  | `OutArgument` | `string` | `OutTechnicalMessage` |
  | `OutArgument` | `string` | `OutUserMessage` |

#### CallPostWebServiceMethodActivity

- **Archivo:** `CallPostWebServiceMethodActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 90 líneas
- **Propósito:** Devolver el resultado al consumir un servicio web.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InUrl` |
  | `InArgument` | `Object` | `InObjectParameter` |
  | `OutArgument` | `bool` | `OutIsSuccessful` |
  | `OutArgument` | `string` | `OutTechnicalMessage` |
  | `OutArgument` | `string` | `OutUserMessage` |
  | `OutArgument` | `string` | `OutStringJsonResult` |

#### ConvertFileFromBase64Activity

- **Archivo:** `ConvertFileFromBase64Activity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 101 líneas
- **Propósito:** Crear un archivo a partir de una cadena de caracteres en formato de Base64.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InUrlFileOPTIONAL` |
  | `InOutArgument` | `string` | `InOutBase64File` |
  | `InArgument` | `string` | `InPathToSave` |
  | `OutArgument` | `bool` | `OutResult` |

#### ConvertStringHTMLTablesToDataTablesActivity

- **Archivo:** `ConvertStringHTMLTablesToDataTablesActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 107 líneas
- **Propósito:** Devuelve un objeto de tipo DataTable a partir del HTML de una tabla.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InHTML` |
  | `InArgument` | `string` | `InXPathRootToSearchOPTIONAL` |

#### CreateFolderByDateActivity

- **Archivo:** `CreateFolderByDateActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 52 líneas
- **Propósito:** Cree una estructura de carpetas para un directorio a partir de una fecha.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `DateTime` | `InDate` |
  | `InArgument` | `string` | `InInitPath` |
  | `OutArgument` | `string` | `OutResultPath` |

#### DelayActivity

- **Archivo:** `DelayActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivities.BaseActivity`
- **Tamaño aproximado:** 23 líneas
- **Propósito:** Introduce una espera controlada integrada con el contexto del workflow, logging y validación de cancelación.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `double?` | `InWaitMillisecondsOPTIONAL` |

#### DownloadFileByWebRequestActivity

- **Archivo:** `DownloadFileByWebRequestActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 98 líneas
- **Propósito:** Descargar un archivo a partir de una dirección URL..
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InFileURL` |
  | `InArgument` | `string` | `InPathToSave` |
  | `InArgument` | `bool` | `InGetByteArrayResult` |
  | `OutArgument` | `bool` | `OutResult` |
  | `OutArgument` | `string` | `OutBase64File` |
  | `OutArgument` | `byte[]` | `OutByteArrayFile` |

#### DownloadWebPageActivity

- **Archivo:** `DownloadWebPageActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivities.BaseActivity`
- **Tamaño aproximado:** 32 líneas
- **Propósito:** Obtener el HTML de una página web a partir de una dirección URL.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InURL` |
  | `OutArgument` | `string` | `OutStringHTML` |

#### FileCopyToActivity

- **Archivo:** `FileCopyToActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 174 líneas
- **Propósito:** Copia archivos desde una ruta de origen hacia un destino, con validaciones, reemplazo opcional y trazabilidad.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InSourceDirectoryPath` |
  | `InArgument` | `string` | `InSourceFileNameOPTIONAL` |
  | `InArgument` | `string` | `InDestinationDirectoryPath` |
  | `InArgument` | `string` | `InDestinationFileNameOPTIONAL` |
  | `InArgument` | `bool?` | `InIsOverwriteOPTIONAL` |
  | `InArgument` | `bool?` | `InIsDeleteSourceFileOPTIONAL` |
  | `OutArgument` | `string` | `OutDestinationFilePath` |

#### FindContentInReceivedMailActivity

- **Archivo:** `FindContentInReceivedMailActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 134 líneas
- **Propósito:** Buscar correo electrónico por subject y devolver lista de valores que coincidan con lista de expresiones regulares..
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InTargetSubject` |
  | `InArgument` | `string` | `InEmailAccount` |
  | `InArgument` | `int` | `InPort` |
  | `InArgument` | `string` | `InPassword` |
  | `InArgument` | `bool` | `InSSL` |
  | `InArgument` | `string` | `InEmailServer` |
  | `InArgument` | `string` | `InReferenceTextInBodyOPTIONAL` |
  | `InArgument` | `bool` | `InMarkAsReadAfterExtraction` |

#### GetAndSaveExcelFileActivity

- **Archivo:** `GetAndSaveExcelFileActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 79 líneas
- **Propósito:** Descargar plantilla de archivo de Excel desde TTY.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InFileId` |
  | `InArgument` | `string` | `InApplicationId` |
  | `InArgument` | `bool` | `InIsPublic` |
  | `InArgument` | `string` | `InPathAndFileNameToSave` |
  | `OutArgument` | `bool` | `OutIsSuccessful` |
  | `OutArgument` | `string` | `OutTechnicalMessage` |
  | `OutArgument` | `string` | `OutUserMessage` |

#### GetContentFileActivity

- **Archivo:** `GetContentFileActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 58 líneas
- **Propósito:** Obtener el contenido de un archivo con formato de texto plano (txt, html, json, xml, etc). Se debe de usar solo un argumento a la vez: InFilePathOPTIONAL o InFileDataOPTIONAL o InFileBase64OPTIONAL.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InFilePathOPTIONAL` |
  | `InArgument` | `byte[]` | `InFileDataOPTIONAL` |
  | `InArgument` | `string` | `InFileBase64OPTIONAL` |
  | `OutArgument` | `string` | `OutFileContent` |

#### GetEnqueueProvisioningActivity

- **Archivo:** `GetEnqueueProvisioningActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 113 líneas
- **Propósito:** Obtener aprovisionamiento en cola de captchas. Consume el servicio de GetEnqueueProvisioningList para obtener los registros en estado Provisioning.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `int?` | `InMaxRowsRequest` |
  | `InArgument` | `int?` | `InMaxTimeRequest` |
  | `InArgument` | `string` | `InIdSolved` |
  | `OutArgument` | `bool` | `OutHasException` |
  | `OutArgument` | `Exception` | `OutException` |

#### GetFileFromDirectoryActivity

- **Archivo:** `GetFileFromDirectoryActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 205 líneas
- **Propósito:** Buscar un archivo en el directorio de una carpeta.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InDirectoryPath` |
  | `InArgument` | `string` | `InFileSearchPattern` |
  | `InArgument` | `string` | `InFileRegexFormat` |
  | `InArgument` | `int?` | `InWaitSecondsToSearchOPTIONAL` |
  | `InArgument` | `string` | `InIgnoredFilePathOPTIONAL` |
  | `InArgument` | `bool?` | `InIsGetFileContentOPTIONAL` |
  | `OutArgument` | `byte[]` | `OutFileData` |
  | `OutArgument` | `string` | `OutFileBase64` |
  | `OutArgument` | `string` | `OutFileContent` |
  | `OutArgument` | `string` | `OutFilePath` |

#### GetFileSizeByWebRequestActivity

- **Archivo:** `GetFileSizeByWebRequestActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 44 líneas
- **Propósito:** Devuelve el tamaño de un archivo.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InFileURL` |
  | `OutArgument` | `long` | `OutFileSize` |
  | `OutArgument` | `string` | `OutContentDispositionHeader` |

#### GetNextRPARequestActivity

- **Archivo:** `GetNextRPARequestActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 478 líneas
- **Propósito:** Buscar la nueva solicitud de RPA pendiente de ser atendida. Toda la información de la solicitud de RPA se almacena en la propiedad WFMessage.RPAInfo.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InExtendedProperty` |
  | `OutArgument` | `Boolean` | `OutGotNewRequest` |

#### GetPDFContentActivity

- **Archivo:** `GetPDFContentActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 390 líneas
- **Propósito:** Obtener el contenido de un archivo PDF.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InPdfFilePath` |
  | `OutArgument` | `string` | `OutPdfContent` |

#### GetUDCDetailListActivity

- **Archivo:** `GetUDCDetailListActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 114 líneas
- **Propósito:** Devuelve la lista de UDCID de un UDCCODE.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `OutArgument` | `SettingsUdcDetailList` | `OutUDCDetailList` |

#### GetUDCValueFromDetailListActivity

- **Archivo:** `GetUDCValueFromDetailListActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 81 líneas
- **Propósito:** Obtiene un valor específico desde una lista de detalles UDC previamente cargada, evitando una consulta adicional al backend.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InDefaultValueOPTIONAL` |
  | `InArgument` | `SettingsUdcDetailList` | `InUDCDetailList` |
  | `OutArgument` | `string` | `OutResult` |

#### GetValueFromUDCActivity

- **Archivo:** `GetValueFromUDCActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 128 líneas
- **Propósito:** Devuelve el valor de un UDCID.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `OutArgument` | `string` | `OutResult` |
  | `InArgument` | `string` | `InDefaultValueOPTIONAL` |

#### InsertRPAInfoActivity

- **Archivo:** `InsertRPAInfoActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 167 líneas
- **Propósito:** Agregar un nuevo registro a la tabla RPA_REQUEST en la base de datos de Ozono.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `bool?` | `InProcessingOPTIONAL` |
  | `InArgument` | `int?` | `InPriorityOPTIONAL` |
  | `InArgument` | `long?` | `InRequestIdOPTIONAL` |
  | `InArgument` | `string` | `InExtendedPropertyOPTIONAL` |
  | `InArgument` | `string` | `InStatusRowOPTIONAL` |
  | `InArgument` | `string` | `InXmlRequestOPTIONAL` |
  | `InArgument` | `string` | `InXmlResponseOPTIONAL` |
  | `OutArgument` | `RPAMessage` | `OutWFMessageResponse` |

#### JObjectListToDataTableActivity

- **Archivo:** `JObjectListToDataTableActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 59 líneas
- **Propósito:** Convierte una lista de elementos de tipo JObject a un DataTable.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `OutArgument` | `DataTable` | `OutDataTableResult` |

#### PersistActivity

- **Archivo:** `PersistActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 27 líneas
- **Propósito:** El resultado de un RPA se almacena en un nuevo registro en la tabla RPA_RESULT, en la base de datos de Ozono y se actualizan los registros del RPA de las tablas RPA_REQUEST y RPA_TO_PROCESS.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `bool?` | `InIsSuccessfulOPTIONAL` |

#### ProcessProvisioningCaptchaActivity

- **Archivo:** `ProcessProvisioningCaptchaActivity .cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 158 líneas
- **Propósito:** Procesa una solicitud de captcha aprovisionada y recupera su solución y estado desde el servicio Decaptcha.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InCompanyAssigned` |
  | `InArgument` | `string` | `InServiceKeyAssigned` |
  | `InArgument` | `string` | `InOperationidAssigned` |
  | `InArgument` | `string` | `InDroidIdAssigned` |
  | `InArgument` | `string` | `InCaptchaImageBase64` |
  | `InArgument` | `System.Xml.Linq.XElement` | `InExtendedProperty` |
  | `InOutArgument` | `Apptividad.Ozono.DataContracts.Decaptcha.DecaptchaServiceResponse` | `OutDecapchaServiceResponse` |
  | `InOutArgument` | `Apptividad.Ozono.DataContracts.Decaptcha.DecaptchaServiceResult` | `OutDecaptchaServiceResult` |
  | `OutArgument` | `bool` | `OutHasException` |
  | `OutArgument` | `System.Exception` | `OutException` |
  | `OutArgument` | `string` | `OutProvisioningCaptchaMessageResult` |

#### ReceiveMailActivity

- **Archivo:** `ReceiveMailActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 179 líneas
- **Propósito:** Obtener lista de mensajes de correo de una cuenta de correo.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InUserName` |
  | `InArgument` | `string` | `InUserPassword` |
  | `InArgument` | `string` | `InImapClientHost` |
  | `InArgument` | `int` | `InPort` |
  | `InArgument` | `bool?` | `InEnableSslOPTIONAL` |
  | `InArgument` | `string` | `InCriteriaBySearchMail` |

#### RegexMatchFromStringActivity

- **Archivo:** `RegexMatchFromStringActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 92 líneas
- **Propósito:** Evaluar una expresión regular a una cadena de caracteres.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InStringToEvaluate` |
  | `InArgument` | `string` | `InExpressionToValidate` |
  | `InArgument` | `bool` | `InMultiMatchResultOPTIONAL` |
  | `InArgument` | `bool` | `InUseGroupValueOPTIONAL` |
  | `OutArgument` | `string` | `OutMatchedResult` |
  | `OutArgument` | `bool` | `OutIsExpressionMatched` |

#### SendCaptchaServiceFeedback

- **Archivo:** `SendCaptchaServiceFeedback.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 77 líneas
- **Propósito:** Consumir el servicio de DecaptchaServiceFeedBack.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `int` | `InCaptcha_Id` |
  | `InArgument` | `String` | `InCaptcha_TaskId_ServiceKey` |
  | `InArgument` | `String` | `InCaptcha_ServiceSolved` |
  | `InArgument` | `Boolean` | `InCaptcha_WorksCorrectly` |

#### SendMailActivity

- **Archivo:** `SendMailActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 167 líneas
- **Propósito:** Enviar un mensaje de correo.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InUserEmail` |
  | `InArgument` | `string` | `InUserName` |
  | `InArgument` | `string` | `InUserPassword` |
  | `InArgument` | `string` | `InTo` |
  | `InArgument` | `string` | `InSubject` |
  | `InArgument` | `string` | `InBody` |
  | `InArgument` | `string` | `InSmtpClient` |
  | `InArgument` | `int` | `InPort` |
  | `InArgument` | `Boolean?` | `InBodyHTMLOPTIONAL` |
  | `InArgument` | `Boolean?` | `InEnableSslOPTIONAL` |
  | `InArgument` | `string` | `InCcOPTIONAL` |
  | `InArgument` | `string` | `InBccOPTIONAL` |

#### SetProvisioningSolvedActivity

- **Archivo:** `SetProvisioningSolvedActivity .cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 134 líneas
- **Propósito:** Marca como resuelta una solicitud de captcha aprovisionada e informa el resultado al servicio Decaptcha.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `int?` | `InId` |
  | `InArgument` | `string` | `InIdSolved` |
  | `InArgument` | `string` | `InServiceSolved` |
  | `InArgument` | `bool?` | `InIsSuccess` |
  | `InArgument` | `bool?` | `InIsCorrect` |
  | `InArgument` | `string` | `InCaptchaText` |
  | `InArgument` | `string` | `InUserMessage` |
  | `InArgument` | `string` | `InTecnicalMessage` |
  | `InArgument` | `DateTime` | `InBeginServiceSolved` |
  | `InArgument` | `DateTime` | `InEndServiceSolved` |
  | `InArgument` | `double?` | `InSolvedIn` |
  | `InArgument` | `System.Xml.Linq.XElement` | `InXMLDetail` |
  | `OutArgument` | `ProvisioningDecaptchaServiceResponse` | `OutProvisioningDecaptchaResponse` |
  | `OutArgument` | `bool` | `OutHasException` |
  | `OutArgument` | `Exception` | `OutException` |

#### SetValueToUDCActivity

- **Archivo:** `SetValueToUDCActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 49 líneas
- **Propósito:** Actualizar el valor de un UDCID.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `String` | `InValue` |

#### SplitPDFActivity

- **Archivo:** `SplitPDFActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 260 líneas
- **Propósito:** Separa un PDF en documentos lógicos mediante coincidencias de texto por página y copia de rangos con iTextSharp.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InPdfFilePath` |
  | `InArgument` | `string` | `InDestinationDirectoryPath` |

#### ThrowExceptionActivity

- **Archivo:** `ThrowExceptionActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 134 líneas
- **Propósito:** Registra en WFMessage la excepción recibida y realiza acciones diferentes, dependiendo de excepciones conocidas.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `Exception` | `InException` |

#### UpdateWebCertificatePINActivity

- **Archivo:** `UpdateWebCertificatePINActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivities.BaseActivity`
- **Tamaño aproximado:** 70 líneas
- **Propósito:** Ventana emergente para ingresar y actualizar el nuevo PIN del certificado web de una firma digital.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `string` | `InMessageToUpdatePinOPTIONAL` |

#### UploadFtpActivity

- **Archivo:** `UploadFtpActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 289 líneas
- **Propósito:** Subir archivos a un servidor FTP, según configuración de UDC.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `OutArgument` | `bool` | `OutUploadSuccessful` |
  | `OutArgument` | `string` | `OutMessageFtp` |

#### ValidateRequiredAttachmentsActivity

- **Archivo:** `ValidateRequiredAttachmentsActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 160 líneas
- **Propósito:** Valida si un análisis de TTY contiene los archivos adjuntos requeridos de la cédula del cliente. Utilizado en los RPAs de CIC_AUTORIZACIONES (clientes: DAVICR, SBCR, BCR, BACCR) y CICOC_REPORTE_CREDITICIO (clientes: MONIFAICR, UNICOMERCR).
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `OutArgument` | `string` | `OutResult` |

#### WaitUntilUserReadyActivity

- **Archivo:** `WaitUntilUserReadyActivity.cs`
- **Namespace:** `Apptividad.Ozono.RPA.UtilsActivities`
- **Clase base:** `BaseActivity`
- **Tamaño aproximado:** 105 líneas
- **Propósito:** Muestra ventana emergente para poner en pausa el flujo de un RPA mientras se espera hasta que el usuario esté listo para continuar.
- **Argumentos declarados:**

  | Dirección | Tipo | Nombre |
  |---|---|---|
  | `InArgument` | `Action` | `InActionToDoWhileWaitingOPTIONAL` |
  | `InArgument` | `int?` | `InWaitSecondsToCloseOPTIONAL` |
  | `InArgument` | `bool?` | `InThrowTimeOutExceptionOPTIONAL` |
  | `InArgument` | `string` | `InMessageToWaitReadyOPTIONAL` |
  | `InArgument` | `int?` | `InXPositionOPTIONAL` |
  | `InArgument` | `int?` | `InYPositionOPTIONAL` |

<a id="e-historial-de-versiones-de-los-paquetes-de-rpadroid-shell"></a>

## E. Historial de versiones de los paquetes de RPADroid Shell

Versiones de los paquetes de RPADroid Shell publicadas desde el 2025-01-01 hasta la versión 3.1.0.2 (2026-11-27): **10 versiones** y **40 notas de cambio**. Las fechas usan el formato aaaa-mm-dd.

- **Versión publicada:** versión disponible de RPADroid Shell. Que una versión esté publicada no significa que esté instalada en un cliente.
- **Versión de un cliente:** versión de RPADroid Shell que usa un cliente en un servicio RPA (apartado «Versiones por cliente»).
- **Tipo de nota:** `NEW`, nueva funcionalidad implementada que se ha agregado a RPA; `BUG`, resolver un error.
- **Ámbito:** `RPA CORE` para los cambios del Core RPA; en los demás casos, el servicio RPA (IdService) que cambia.

### E.1 Resumen de versiones

| Versión | Fecha | Notas | Ámbitos | UDC que agrega o cambia | Guía de implementación |
|---|---|---|---|---|---|
| [3.1.0.2](#version-3-1-0-2) | 2026-11-27 | 12 | `RPA CORE` | `OZONO_RPA_CONFIG`: `EDGE_ALERT_AUTO_CLOSE_SECONDS`, `KEEP_ACTIVE_WINDOWS_SESSION`, `SHELL_REBOOT_AFTER_CANCELLATION`, `SHELL_SUPERVISOR_ACTIVITY` | [20261101_-_20261130]-CoreDeploymentGuide-[Noviembre26] |
| [3.1.0.1](#version-3-1-0-1) | 2026-10-27 | 11 | `RPA CORE` | `OZONO_RPA_CONFIG`: `RPA_EMPTY_QUEUE_WAIT_MILLISECONDS`, `RPA_MONITOR_ROOM_ACTION_EXTRA_MARGIN`, `RPA_MONITOR_ROOM_ACTION_POLL_SECONDS`, `RPA_MONITOR_ROOM_ACTION_RETRY`, `RPA_MONITOR_ROOM_HEARTBEAT_INTERVAL` | [20261101_-_20261130]-CoreDeploymentGuide-[Noviembre26] |
| [3.0.3.9](#version-3-0-3-9) | 2026-09-16 | 5 | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF`, `RPA CORE` | `CIC_AUTORIZACIONES_RPA_DEF`, `CONSULTA_CIC_SUGEF_RPA_DEF`: `V2_AUTOMATIC_DIGITAL_AUTHENTICATION`, `V2_AUTOMATIC_DIGITAL_AUTHENTICATION_FIELD_ID`, `V2_AUTOMATIC_DIGITAL_AUTHENTICATION_BUTTON_AUTHENTICATE`, `V2_REGEX_TO_VALIDATE_WEBSITE_LOGIN` | — |
| [3.0.3.8](#version-3-0-3-8) | 2026-01-12 | 1 | `RPA CORE` | — | — |
| [3.0.3.7](#version-3-0-3-7) | 2025-09-22 | 1 | `CIC_AUTORIZACIONES` | — | — |
| [3.0.3.6](#version-3-0-3-6) | 2025-07-22 | 2 | `CIC_AUTORIZACIONES`, `RPA CORE` | `CIC_AUTORIZACIONES_RPA_DEF`: `V2_COMPANY_GENERAL_PARAMETER`<br>`DAVI_PARAM_GENERALES`: `COMPANY_NAME`, `COMPANY_ID` | DAVICR - Guía de Implementación - 06-2025 |
| [3.0.3.5](#version-3-0-3-5) | 2025-04-09 | 1 | `RPA CORE` | — | DAVICR - Guía de Implementación - 04-2025<br>DAVICR - Guía de Implementación - 05-2025 |
| [3.0.3.4](#version-3-0-3-4) | 2025-03-21 | 1 | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF` | — | DAVICR - Guia de Implementación - 03-2025 |
| [3.0.3.3](#version-3-0-3-3) | 2025-03-11 | 2 | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF`, `DOWNLOAD_FILES` | — | DAVICR - Guia de Implementación - 03-2025 |
| [3.0.3.2](#version-3-0-3-2) | 2025-01-31 | 4 | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF`, `ETAX_CONSULTA_CONTRIBUYENTE`, `RPA CORE` | — | — |

### E.2 Notas de cada versión

<a id="version-3-1-0-2"></a>

#### 3.1.0.2 (2026-11-27)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `RPA CORE` | El archivo @CloseIEAndRestartRPAShell.bat reinicia el RPA de forma más segura: espera a que se cierren los procesos, aplica la actualización pendiente de Microsoft Edge, detiene el RPA Droid Shell ante una contraseña rechazada para no bloquear la cuenta, confirma que el RPA Droid Shell y Microsoft Edge queden en ejecución y termina con un código que indica el resultado. |
| NEW | `RPA CORE` | Los archivos BAT leen sus carpetas del archivo de configuración y escriben una bitácora diaria con el estado de la sesión de Windows, de modo que la misma copia sirve para cualquier cliente y ambiente. |
| NEW | `RPA CORE` | El archivo @CloseRPAShellAndIE.bat detiene el RPA por completo para actualizaciones o mantenimiento: deshabilita la tarea programada de reinicio y cierra el RPA Droid Shell de forma ordenada, sin que vuelva a iniciarse solo. Para reanudarlo, se habilita de nuevo la tarea. |
| NEW | `RPA CORE` | Se incluyó el archivo TaskScheduler_RestartRPA.xml, con la tarea programada que reinicia el RPA a diario y al iniciar sesión. |
| NEW | `RPA CORE` | El RPA Droid Shell termina con un código distinto para cada causa, como una contraseña rechazada o un servicio no disponible, sin mostrar mensajes que esperen a un usuario. El BAT de reinicio informa la causa sin revisar el log. |
| NEW | `RPA CORE` | Ante una falla al iniciar Microsoft Edge, el RPA reintenta una vez, cierra el controlador que quedó abierto y muestra una alerta que se cierra sola (parámetro UDC EDGE_ALERT_AUTO_CLOSE_SECONDS), sin detener las demás instancias. El log indica las versiones de Microsoft Edge y de su controlador. |
| NEW | `RPA CORE` | La validación del certificado web ya no muestra mensajes que detengan el RPA, y su búsqueda siempre finaliza. |
| NEW | `RPA CORE` | Las instancias KeepAlive vuelven a iniciarse solas después de una falla del sistema, con esperas crecientes y un límite por hora, nunca ante una cancelación del usuario (parámetro UDC SHELL_REBOOT_AFTER_CANCELLATION, desactivado de forma predeterminada). |
| NEW | `RPA CORE` | Un supervisor recupera las instancias que dejan de avanzar y reinicia el RPA Droid Shell si deja de responder (parámetro UDC SHELL_SUPERVISOR_ACTIVITY, desactivado de forma predeterminada). |
| NEW | `RPA CORE` | RPA Command Center muestra el estado real de cada instancia: una instancia cerrada ya no vuelve a RUNNING, las instancias quedan en STOPPED al cerrar el RPA Droid Shell y una instancia cancelada a los pocos segundos se cierra correctamente. |
| NEW | `RPA CORE` | El RPA Droid Shell registra en su log el motivo de su cierre y los cambios de la sesión de Windows: bloqueo, desbloqueo, desconexión y reconexión. |
| NEW | `RPA CORE` | Nuevo parámetro UDC KEEP_ACTIVE_WINDOWS_SESSION de OZONO_RPA_CONFIG, desactivado de forma predeterminada, para mantener activa la sesión de Windows conectada mientras no se usa. |

<a id="version-3-1-0-1"></a>

#### 3.1.0.1 (2026-10-27)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `RPA CORE` | El RPA Droid Shell revisa las acciones del RPA Command Center cada pocos segundos (parámetro UDC RPA_MONITOR_ROOM_ACTION_POLL_SECONDS, 5 segundos de forma predeterminada), ejecuta cada acción una sola vez y sigue informando que está activo aunque tenga un mensaje abierto en pantalla. |
| NEW | `RPA CORE` | El envío de acciones desde el RPA Command Center es más rápido y confiable: el RPA Droid Shell confirma el resultado real y, si el servicio no responde, repite solo la confirmación, sin repetir la acción. Al llegar al límite (parámetro UDC RPA_MONITOR_ROOM_ACTION_RETRY, 3 intentos de forma predeterminada), la acción termina en WARNING y guarda el motivo. |
| NEW | `RPA CORE` | Cada acción guarda la hora en que se atendió y la hora en que terminó. La tabla de RPA Droid Shell muestra si la última acción está pendiente (PENDING), completada (COMPLETED) o caducada (EXPIRED), con las horas en formato de 24 horas. |
| NEW | `RPA CORE` | La tabla de RPA Droid Shell y el listado de versiones cargan más rápido, porque leen menos datos de la base de datos y ya no transfieren los registros ni los instaladores completos. |
| NEW | `RPA CORE` | El heartbeat, la señal con la que el RPA Droid Shell informa que sigue activo, tiene su propio intervalo (parámetro UDC RPA_MONITOR_ROOM_HEARTBEAT_INTERVAL, 10 segundos de forma predeterminada). Con la configuración entregada, un RPA Droid Shell detenido se muestra como tal en menos de 40 segundos, sin marcar como detenido a uno activo. |
| NEW | `RPA CORE` | El estado de las instancias es más estable: el cierre del RPA Droid Shell registra un solo estado STOPPED y las instancias cerradas o detenidas ya no vuelven a RUNNING. |
| NEW | `RPA CORE` | Cada instancia informa BUSY al tomar una solicitud y RUNNING al liberarla. Mientras atiende una solicitud, renueva su aviso de actividad cada 15 segundos con la configuración entregada, aunque un paso del workflow dure más. |
| NEW | `RPA CORE` | El RPA Droid Shell usa menos procesador mientras no tiene solicitudes (parámetro UDC RPA_EMPTY_QUEUE_WAIT_MILLISECONDS). |
| NEW | `RPA CORE` | Se corrigieron las acciones SEND_BY_EMAIL_LOGS y SEND_BY_EMAIL_SCREENSHOT: el correo escrito en el RPA Command Center se guarda siempre y el RPA Droid Shell vuelve a atenderlas. |
| NEW | `RPA CORE` | Las acciones con un identificador mayor que 2,147,483,647 se completan correctamente. |
| NEW | `RPA CORE` | El RPA Droid Shell informa en los datos del equipo las versiones de Microsoft Edge y de MSEdgeDriver, y registra en su log cada acción del RPA Command Center que atiende, con su resultado. |

<a id="version-3-0-3-9"></a>

#### 3.0.3.9 (2026-09-16)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF` | • Se incorporaron ajustes de compatibilidad ante cambios recientes en el sitio web del CIC de SUGEF, mejorando el reconocimiento dinámico de elementos de interfaz y reforzando la lógica de navegación del RPA.<br>• Se actualizaron parámetros UDC y lógica de validación para soportar el nuevo título de pantalla, el botón “Ingresar” y el nuevo campo de identificación y mejorando la tolerancia a cambios futuros del sitio. |
| NEW | `RPA CORE` | Se fortaleció el gestor de actualizaciones de versiones de paquetes de RPA, mejorando la publicación y aplicación controlada de nuevas versiones y reduciendo riesgos asociados con solicitudes de gran tamaño. |
| NEW | `RPA CORE` | Se corrigieron brechas de lógica, integridad y trazabilidad en el proceso de actualización, incorporando validaciones de archivos, copias, respaldo, recuperación y confirmación efectiva de la versión instalada. |
| NEW | `RPA CORE` | Se fortaleció el inicio del RPA Droid Shell posterior a una actualización, con parámetros configurables, control de reintentos y cierre, procesamiento correcto de argumentos y mejoras en el manejo de solicitudes entre servicios. |
| NEW | `RPA CORE` | Se optimizó el desempeño y la operación mediante compresión de paquetes, eliminación de transferencias innecesarias, esperas controladas, registros de diagnóstico y actualización de los scripts batch "*.bat" de soporte. |

<a id="version-3-0-3-8"></a>

#### 3.0.3.8 (2026-01-12)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `RPA CORE` | Actualización librería Telerik 2025.4.1111.48, para resolver la vulnerabilidad Path Traversal (CVE-2025-0332) reportada en versiones anteriores de Progress Telerik UI for WinForms (previas a la versión 2025.1.211). |

<a id="version-3-0-3-7"></a>

#### 3.0.3.7 (2025-09-22)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES` | Ajuste al robot de CIC_AUTORIZACIONES, asegurando que siempre tome correctamente la ruta definida en los parámetros de configuración de Udc Code de CIC_AUTORIZACIONES_RPA_DEF, específicamente desde el Udc Id de V2_ATTACHMENTS_FOLDER. Este ajuste garantiza la creación automática del directorio de la ruta en caso de que no exista, evitando fallas durante el almacenamiento de archivos. |

<a id="version-3-0-3-6"></a>

#### 3.0.3.6 (2025-07-22)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES` | Se ha implementado una mejora en el RPA de CIC_AUTORIZACIONES para la generación del archivo PDF del reporte del Formulario CIC a partir de la plantilla XSLT de RPA_AUTORIZA_INFO_CREDITICIA, agregando los siguientes valores adicionales al documento:<br>• Fecha actual<br>• Nombre y apellidos del usuario autorizado<br>• Número de Identificación del usuario autorizado<br>• Nombre de la entidad que tramita<br>• Cédula jurídica de la entidad que tramita |
| NEW | `RPA CORE` | Mejora en el CORE del RPA que automatiza completamente la descarga y actualización del controlador de Microsoft Edge desde la nueva URL oficial, eliminando la necesidad de intervención manual. Garantizando que el controlador esté siempre actualizado, asegurando un funcionamiento continuo y sin interrupciones. Además reduce el riesgo de fallos ocasionados por incompatibilidades entre la versión del navegador web y el controlador. |

<a id="version-3-0-3-5"></a>

#### 3.0.3.5 (2025-04-09)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `RPA CORE` | • Se implementó lógica en el CORE de RPA para reducir el peso de los archivos PDF generados a partir de imágenes (cédulas y formularios). Esto se logró mediante redimensionamiento de imágenes, ajustes en el nivel de calidad y conversión a escala de grises si es necesario.<br>• Parámetros configurables por UDC:<br>- Dimensiones máximas de imágenes.<br>- Método de interpolación para escalado.<br>- Nivel de calidad de compresión. |

<a id="version-3-0-3-4"></a>

#### 3.0.3.4 (2025-03-21)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF` | • Se incorporó validación para confirmar que cada pantalla del CIC cargue correctamente al navegar por URL. En caso contrario, el RPA intentará recargar antes de abortar con un mensaje claro de error.<br>• Se reforzó la lógica para obtener el contenido del DOM con JavaScript inyectado, mejorando la precisión en el reconocimiento de elementos dinámicos.<br>• Se aplicaron comandos JavaScript para mantener seleccionada la opción en campos como "Tipo Persona" en el formulario "Incluir Autorización", asegurando la consulta exitosa. |

<a id="version-3-0-3-3"></a>

#### 3.0.3.3 (2025-03-11)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF` | Implementación de mejoras en los RPAs de CIC_AUTORIZACIONES y CONSULTA_CIC_SUGEF, incorporando las siguientes optimizaciones:<br>• Validación de expiración de sesión: Configuración de expresión regular para detectar la nueva ventana emergente de alerta por expiración de sesión. En caso de aparecer, el RPA ejecutará automáticamente un click en el botón "Extender sesión" para evitar interrupciones en el proceso.<br>• Navegación por URL: Capacidad de habilitar alternativa para acceder directamente a las pantallas de "Consultar Padrón", "Incluir Autorización" y "Generar Reporte", en lugar de depender únicamente de la navegación mediante click en el menú. Optimizando el rendimiento y estabilidad en la interacción con el sitio web del CIC de SUGEF.<br>• Autenticación con el Agente GAUDI: Validación en el proceso de autenticación si se detecta un problema con la firma digital a través del Agente GAUDI, la instancia de RPA se detendrá y se enviará una notificación por correo electrónico. |
| NEW | `DOWNLOAD_FILES` | Se han implementado mejoras en el RPA DOWNLOAD_FILES para habilitar una nueva configuración de UDC, permitiendo definir en una estructura XML distintos tipos de attachments por cada modelo. Ahora, para cada tipo de attachment, es posible establecer las rutas de los directorios donde se localizarán los archivos y configurar expresiones regulares para identificar el formato estándar esperado en los nombres de archivo dentro de dichas rutas.<br>Con esta actualización, la configuración puede definirse por modelo con la siguiente información:<br>• ModelId: Identificador del modelo.<br>• CustomerIdType: Tipo de identificación para crear el análisis del modelo.<br>• Attachment1Type: Identificador del tipo de attachment en TTY.<br>• Attachment1Regex: Expresión regular para identificar el archivo correspondiente.<br>• Attachment1Path: Listado de rutas de carpetas donde se buscará el archivo.<br>• …<br>• AttachmentNType: Configuración extensible para múltiples attachments. |

<a id="version-3-0-3-2"></a>

#### 3.0.3.2 (2025-01-31)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `ETAX_CONSULTA_CONTRIBUYENTE` | Implementación de nuevo RPA de ETAX_CONSULTA_CONTRIBUYENTE para automatizar en el sitio web de ETAX las consultas de Dígito Verificador y Verificar Certificación |
| NEW | `RPA CORE` | Se ha implementado una mejora en las políticas de seguridad al iniciar sesión en la aplicación RPADroid Shell, enfocada en la validación del atributo RPA_WEBCERTIFICATE_PIN en el perfil de usuario:<br>• Si el PIN del certificado de firma digital ha sido almacenado en el campo del atributo RPA_WEBCERTIFICATE_PIN y no está encriptado, la aplicación mostrará un mensaje de alerta. Este mensaje indicará la necesidad de configurar correctamente el PIN de manera encriptada.<br>• Si el PIN ha sido almacenado y está correctamente encriptado, la aplicación iniciará con normalidad, cumpliendo con las políticas de seguridad definidas.<br>• En caso de que el PIN no se haya almacenado en el atributo, no se realizará ninguna validación adicional, manteniendo el atributo como opcional y permitiendo el inicio de sesión sin alertas. |
| NEW | `CIC_AUTORIZACIONES` | Implementación de nuevo RPA de CIC_AUTORIZACIONES para automatizar el nuevo sitio web del CIC de SUGEF y realizar lo siguiente:<br>• Automatización del Agente GAUDI para realizar la autenticación de acceso al nuevo sitio web del CIC de SUGEF.<br>• Validar si una cédula tiene autorización de consulta crediticia mediante el Módulo Padrón del sistema CIC.<br>• Si la cédula no está autorizada, proceder con el flujo de autorización en el Módulo Autorizaciones, cargando los documentos correspondientes (cédula por ambos lados y formulario firmado).<br>• Verificar en el sitio web del CIC de SUGEF que la cédula haya sido autorizada. |
| NEW | `CONSULTA_CIC_SUGEF` | Implementación de nuevo RPA de CONSULTA_CIC_SUGEF para automatizar el nuevo sitio web del CIC de SUGEF y realizar lo siguiente:<br>• Automatización del Agente GAUDI para realizar la autenticación de acceso al nuevo sitio web del CIC de SUGEF.<br>• Validar si una cédula tiene autorización de consulta crediticia mediante el Módulo Padrón del sitio web del CIC de SUGEF.<br>• Dependiendo del resultado ("Autorización" o "No Autorización"), generar el reporte adecuado desde el Módulo Información Crediticia.<br>• Extraer toda la información del reporte crediticio. |

### E.3 Versiones por cliente

Versión de RPADroid Shell que usa cada cliente en cada servicio RPA, versión liberada para ese servicio y si el cliente ya la tiene.

| N.º | Cliente | Servicio RPA (IdService) | Versión del cliente | Versión liberada | ¿El cliente tiene la versión liberada? |
|---|---|---|---|---|---|
| 1 | BACCR | `CIC_AUTORIZACIONES` | 3.0.3.7 | 3.1.0.2 | NO |
| 1 | BACCR | `CONSULTA_CIC_SUGEF` | 3.0.3.7 | 3.1.0.2 | NO |
| 2 | BACPAN | Sin servicios RPA registrados | — | — | — |
| 3 | BANESCOPAN | `VERIFICATE_BUREAU` | 3.1.0.2 | 3.1.0.2 | SI |
| 4 | BCR | `CIC_AUTORIZACIONES` | 3.0.3.9 | 3.1.0.2 | NO |
| 4 | BCR | `DOWNLOAD_FILES` | 3.0.3.9 | 3.1.0.2 | NO |
| 5 | DAVICR | `CIC_AUTORIZACIONES` | 3.0.3.9 | 3.1.0.2 | NO |
| 5 | DAVICR | `CONSULTA_CIC_SUGEF` | 3.0.3.9 | 3.1.0.2 | NO |
| 5 | DAVICR | `DAVI_WF_GESTIONES` | 3.0.2.6 | 3.1.0.2 | NO |
| 5 | DAVICR | `DAVI_WF_GESTIONES_ESTADOS_FINALES` | 3.0.2.6 | 3.1.0.2 | NO |
| 5 | DAVICR | `DOWNLOAD_FILES` | 3.0.3.9 | 3.1.0.2 | NO |
| 6 | DAVIPAN | `VERIFICATE_BUREAU` | 3.0.3.6 | 3.1.0.2 | NO |
| 7 | GRUPOTRT | Sin servicios RPA registrados | — | — | — |
| 8 | MERCANTIL | `VERIFICATE_BUREAU` | 3.0.3.8 | 3.1.0.2 | NO |
| 9 | SBCR | `CIC_AUTORIZACIONES` | 3.0.3.9 | 3.1.0.2 | NO |
| 9 | SBCR | `CONSULTA_CIC_SUGEF` | 3.0.3.9 | 3.1.0.2 | NO |
| 10 | SBPAN | Sin servicios RPA registrados | — | — | — |

## Conclusión

El Core RPA de Apptividad es una plataforma completa de orquestación y ejecución, no un simple scraper. Combina TTY, WCF, SQL, RPADroid Shell, WWF/XAML, Activities reutilizables y adaptadores a navegadores y aplicaciones externas. Proporciona configurabilidad, trazabilidad y escalabilidad horizontal, pero exige disciplina sobre versiones, sesiones Windows, certificados, UDC, timeouts, cola y observabilidad.

La separación conceptual esencial es:

1. **TTY decide y solicita.**
2. **RPAService registra, coordina y persiste.**
3. **RPADroid Shell hospeda y supervisa.**
4. **WWF/XAML orquesta el robot.**
5. **Activities ejecutan acciones técnicas sobre recursos internos y sistemas de terceros.**

[Volver al inicio](#inicio)
