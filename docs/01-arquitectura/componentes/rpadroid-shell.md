---
title: "RPADroid Shell"
description: "Nivel Component (C4): la aplicación WinForms que hospeda el runtime RPA y su gestor de tareas."
category: "Referencia"
c4Level: "Component"
position: 2
tags: [componente, shell, rpadroid, tareas]
---

# RPADroid Shell

## RPADroid Shell y gestor de tareas

### Naturaleza del componente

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

### Inicio de una instancia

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

### Reflexión y carga del workflow

`TaskManager` utiliza `ASSEMBLY_CLASS_NAME`:

1. Valida formato `Clase, Ensamblado`.
2. Usa `Activator.CreateInstance(assemblyName, typeName).Unwrap()`.
3. Confirma que el objeto sea `System.Activities.Activity`.
4. Busca la propiedad `rpaMessage` y le inyecta `InArgument<RPAMessage>`.
5. Invoca `WorkflowInvoker.Invoke` en un hilo STA.

Esto permite desplegar nuevos workflows sin modificar el Shell, siempre que el ensamblado exista y la UDC apunte a la clase correcta.

### Modelo de tareas

| Tipo | Comportamiento | Uso |
|---|---|---|
| **Normal** | Toma un request, ejecuta, persiste y finaliza. | Consultas o transacciones independientes. |
| **KeepAlive** | Conserva navegador/sesión y atiende múltiples requests. | Autenticación costosa, certificado o sesión persistente. |
| **Acción Monitor Room** | Ejecuta una orden remota sobre Shell o tarea. | Reinicio, cancelación, logs, captura o mensaje. |

### Hilos y cancelación

El Shell combina `BackgroundWorker`, `Thread`, `Task`, eventos de progreso y banderas de cancelación. El workflow se ejecuta en un hilo separado y el código puede usar abortado abrupto al exceder timeout.

- `Thread.Abort` puede dejar COM, archivos o sesiones inconsistentes.
- La mezcla de modelos de concurrencia aumenta la complejidad.
- WebDriver, COM y UI deben crearse y liberarse en contexto apropiado.
- Recovery debe cerrar navegador, liberar request y limpiar sesiones guardadas.

### Inicio de sesión desatendido y códigos de salida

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

### Estado de las instancias

Desde la versión 3.1.0.1, la instancia informa `BUSY` en el momento en que toma una solicitud y `RUNNING` cuando la libera. Mientras atiende una solicitud, renueva su aviso de actividad cada `HeartBeatTimeOut / 2` segundos (15 s con la configuración predeterminada), aunque un paso del workflow dure más.

En la versión 3.1.0.2, esta lógica pasa de `RPAUtils` a la clase `RPAInstanceWorker`, que centraliza el hilo y el canal de comunicación (`BackgroundWorkerChannel`) de cada instancia con la interfaz del Shell. `RPAInstanceWorker` también distingue si una cancelación la pidió el usuario o el sistema; por ejemplo, una falla al abrir el navegador es una cancelación del sistema. Al cerrar el Shell, cada instancia queda en `STOPPED`, y una instancia cancelada a los pocos segundos de iniciar se cierra sin volver a aparecer en ejecución. El ciclo de estados resultante se describe en [Flujo end-to-end](/01-arquitectura/flujo-end-to-end).

### Recuperación automática de instancias KeepAlive

Cuando el sistema cancela una instancia KeepAlive por una causa recuperable, como una falla al abrir el navegador, el Shell puede volver a crearla sin intervención. La función se controla con el UDC `SHELL_REBOOT_AFTER_CANCELLATION` (desactivado de forma predeterminada) y está disponible desde la versión 3.1.0.2.

- Solo actúa sobre los servicios incluidos en la lista del UDC y nunca después de una cancelación pedida por el usuario.
- La espera antes de recuperar la instancia crece en cada intento: 30 s la primera vez, multiplicada por 2 en cada intento siguiente y con un máximo de 300 s.
- Cada servicio admite como máximo 4 recuperaciones en una ventana de 60 minutos.
- `RPARecoveryCoordinator` impide que coincidan dos recuperaciones del mismo servicio y no inicia recuperaciones mientras el Shell se está cerrando.

Los valores de cada parámetro están en [Configuración UDC](/02-referencia/configuracion-udc).

### Vigilancia de actividad y supervisor externo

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

### Motivo de cierre y eventos de la sesión de Windows

Cada vez que el Shell se cierra, registra en su log el motivo (`CloseReason`): cierre de la sesión o apagado de Windows (`WindowsShutDown`), uso del administrador de tareas (`TaskManagerClosing`), cierre desde la ventana (`UserClosing`) o cierre desde el propio Shell (`ApplicationExitCall`). También registra los cambios de la sesión de Windows: bloqueo, desbloqueo, desconexión y reconexión. Esta información permite saber por qué se detuvo el RPA sin revisar el equipo.

### Sesión de Windows activa

El UDC `KEEP_ACTIVE_WINDOWS_SESSION` (desactivado de forma predeterminada) permite que el Shell mueva el puntero del mouse un píxel y lo regrese cuando la sesión lleva el tiempo configurado sin uso, sin hacer clic ni cambiar la ventana activa. Ayuda a que una política de inactividad no cierre una sesión **conectada**. Con la sesión desconectada o bloqueada, Windows rechaza el movimiento, el Shell lo registra y continúa; por lo tanto, no impide que una política cierre una sesión desconectada.
