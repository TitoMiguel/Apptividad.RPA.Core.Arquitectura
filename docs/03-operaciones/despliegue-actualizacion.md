---
title: "Despliegue, actualización y compatibilidad"
description: "Guía operativa: publicación, proceso de actualización (Updater) y compatibilidad."
category: "Guía"
c4Level: "Operación"
position: 5
tags: [despliegue, actualizacion, updater, compatibilidad]
---

# Despliegue, actualización y compatibilidad

## Despliegue, instalación, actualización y compatibilidad

### Publicación y estructura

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

### Proceso de actualización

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

### Compatibilidad

| Componente | Requisito/estado |
|---|---|
| Sistema operativo | Windows 10 o superior; factibilidad documentada en Windows Server 2025. |
| Runtime | .NET Framework 4.8 / CLR 4.x en las versiones 3.0.3.6 y 3.1.0.2. |
| Navegador | Microsoft Edge Chromium de 64 bits. |
| Driver | Misma versión mayor que Edge. |
| Hardware base | 4 núcleos ~3.5 GHz, 8 GB RAM y SSD 120 GB por una instancia. |
| Red | Servicios Apptividad, sitio objetivo, driver, SMTP/IMAP y VPN cuando aplique. |
| Sesión | Sesión Windows interactiva para UI Automation, certificado y navegador. |

El `ChangeLog.txt` del Shell registra las versiones de RPADroid hasta la 3.1.0.2: la 3.1.0.1 incorpora las mejoras del RPA Command Center y la 3.1.0.2, la estabilidad del inicio, la recuperación automática y la supervisión. Las versiones 3.0.3.8 y 3.0.3.6 siguen identificadas en instalaciones existentes. Las versiones publicadas desde 2025, sus notas de cambio y las versiones asociadas a cada cliente están en el [historial de versiones](/02-referencia/historial-versiones).

### Reinicio, detención y reanudación del RPADroid Shell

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
