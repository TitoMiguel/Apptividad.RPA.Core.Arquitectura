---
title: "Historial de versiones de RPADroid Shell"
description: "Referencia: versiones de los paquetes de RPADroid Shell publicadas desde 2025, sus notas de cambio y las versiones por cliente."
category: "Referencia"
c4Level: "Code"
position: 8
tags: [referencia, versiones, clientes]
---

# Historial de versiones de los paquetes de RPADroid Shell

Versiones de los paquetes de RPADroid Shell publicadas desde el 2025-01-01 hasta la versión 3.1.0.2 (2026-11-27): **10 versiones** y **40 notas de cambio**. Las fechas usan el formato aaaa-mm-dd.

- **Versión publicada:** versión disponible de RPADroid Shell. Que una versión esté publicada no significa que esté instalada en un cliente.
- **Versión de un cliente:** versión de RPADroid Shell que usa un cliente en un servicio RPA (apartado «Versiones por cliente»).
- **Tipo de nota:** `NEW`, nueva funcionalidad implementada que se ha agregado a RPA; `BUG`, resolver un error.
- **Ámbito:** `RPA CORE` para los cambios del Core RPA; en los demás casos, el servicio RPA (IdService) que cambia.

## Resumen de versiones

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

## Notas de cada versión

<a id="version-3-1-0-2"></a>

### 3.1.0.2 (2026-11-27)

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

### 3.1.0.1 (2026-10-27)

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

### 3.0.3.9 (2026-09-16)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF` | • Se incorporaron ajustes de compatibilidad ante cambios recientes en el sitio web del CIC de SUGEF, mejorando el reconocimiento dinámico de elementos de interfaz y reforzando la lógica de navegación del RPA.<br>• Se actualizaron parámetros UDC y lógica de validación para soportar el nuevo título de pantalla, el botón “Ingresar” y el nuevo campo de identificación y mejorando la tolerancia a cambios futuros del sitio. |
| NEW | `RPA CORE` | Se fortaleció el gestor de actualizaciones de versiones de paquetes de RPA, mejorando la publicación y aplicación controlada de nuevas versiones y reduciendo riesgos asociados con solicitudes de gran tamaño. |
| NEW | `RPA CORE` | Se corrigieron brechas de lógica, integridad y trazabilidad en el proceso de actualización, incorporando validaciones de archivos, copias, respaldo, recuperación y confirmación efectiva de la versión instalada. |
| NEW | `RPA CORE` | Se fortaleció el inicio del RPA Droid Shell posterior a una actualización, con parámetros configurables, control de reintentos y cierre, procesamiento correcto de argumentos y mejoras en el manejo de solicitudes entre servicios. |
| NEW | `RPA CORE` | Se optimizó el desempeño y la operación mediante compresión de paquetes, eliminación de transferencias innecesarias, esperas controladas, registros de diagnóstico y actualización de los scripts batch "*.bat" de soporte. |

<a id="version-3-0-3-8"></a>

### 3.0.3.8 (2026-01-12)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `RPA CORE` | Actualización librería Telerik 2025.4.1111.48, para resolver la vulnerabilidad Path Traversal (CVE-2025-0332) reportada en versiones anteriores de Progress Telerik UI for WinForms (previas a la versión 2025.1.211). |

<a id="version-3-0-3-7"></a>

### 3.0.3.7 (2025-09-22)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES` | Ajuste al robot de CIC_AUTORIZACIONES, asegurando que siempre tome correctamente la ruta definida en los parámetros de configuración de Udc Code de CIC_AUTORIZACIONES_RPA_DEF, específicamente desde el Udc Id de V2_ATTACHMENTS_FOLDER. Este ajuste garantiza la creación automática del directorio de la ruta en caso de que no exista, evitando fallas durante el almacenamiento de archivos. |

<a id="version-3-0-3-6"></a>

### 3.0.3.6 (2025-07-22)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES` | Se ha implementado una mejora en el RPA de CIC_AUTORIZACIONES para la generación del archivo PDF del reporte del Formulario CIC a partir de la plantilla XSLT de RPA_AUTORIZA_INFO_CREDITICIA, agregando los siguientes valores adicionales al documento:<br>• Fecha actual<br>• Nombre y apellidos del usuario autorizado<br>• Número de Identificación del usuario autorizado<br>• Nombre de la entidad que tramita<br>• Cédula jurídica de la entidad que tramita |
| NEW | `RPA CORE` | Mejora en el CORE del RPA que automatiza completamente la descarga y actualización del controlador de Microsoft Edge desde la nueva URL oficial, eliminando la necesidad de intervención manual. Garantizando que el controlador esté siempre actualizado, asegurando un funcionamiento continuo y sin interrupciones. Además reduce el riesgo de fallos ocasionados por incompatibilidades entre la versión del navegador web y el controlador. |

<a id="version-3-0-3-5"></a>

### 3.0.3.5 (2025-04-09)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `RPA CORE` | • Se implementó lógica en el CORE de RPA para reducir el peso de los archivos PDF generados a partir de imágenes (cédulas y formularios). Esto se logró mediante redimensionamiento de imágenes, ajustes en el nivel de calidad y conversión a escala de grises si es necesario.<br>• Parámetros configurables por UDC:<br>- Dimensiones máximas de imágenes.<br>- Método de interpolación para escalado.<br>- Nivel de calidad de compresión. |

<a id="version-3-0-3-4"></a>

### 3.0.3.4 (2025-03-21)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF` | • Se incorporó validación para confirmar que cada pantalla del CIC cargue correctamente al navegar por URL. En caso contrario, el RPA intentará recargar antes de abortar con un mensaje claro de error.<br>• Se reforzó la lógica para obtener el contenido del DOM con JavaScript inyectado, mejorando la precisión en el reconocimiento de elementos dinámicos.<br>• Se aplicaron comandos JavaScript para mantener seleccionada la opción en campos como "Tipo Persona" en el formulario "Incluir Autorización", asegurando la consulta exitosa. |

<a id="version-3-0-3-3"></a>

### 3.0.3.3 (2025-03-11)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `CIC_AUTORIZACIONES`, `CONSULTA_CIC_SUGEF` | Implementación de mejoras en los RPAs de CIC_AUTORIZACIONES y CONSULTA_CIC_SUGEF, incorporando las siguientes optimizaciones:<br>• Validación de expiración de sesión: Configuración de expresión regular para detectar la nueva ventana emergente de alerta por expiración de sesión. En caso de aparecer, el RPA ejecutará automáticamente un click en el botón "Extender sesión" para evitar interrupciones en el proceso.<br>• Navegación por URL: Capacidad de habilitar alternativa para acceder directamente a las pantallas de "Consultar Padrón", "Incluir Autorización" y "Generar Reporte", en lugar de depender únicamente de la navegación mediante click en el menú. Optimizando el rendimiento y estabilidad en la interacción con el sitio web del CIC de SUGEF.<br>• Autenticación con el Agente GAUDI: Validación en el proceso de autenticación si se detecta un problema con la firma digital a través del Agente GAUDI, la instancia de RPA se detendrá y se enviará una notificación por correo electrónico. |
| NEW | `DOWNLOAD_FILES` | Se han implementado mejoras en el RPA DOWNLOAD_FILES para habilitar una nueva configuración de UDC, permitiendo definir en una estructura XML distintos tipos de attachments por cada modelo. Ahora, para cada tipo de attachment, es posible establecer las rutas de los directorios donde se localizarán los archivos y configurar expresiones regulares para identificar el formato estándar esperado en los nombres de archivo dentro de dichas rutas.<br>Con esta actualización, la configuración puede definirse por modelo con la siguiente información:<br>• ModelId: Identificador del modelo.<br>• CustomerIdType: Tipo de identificación para crear el análisis del modelo.<br>• Attachment1Type: Identificador del tipo de attachment en TTY.<br>• Attachment1Regex: Expresión regular para identificar el archivo correspondiente.<br>• Attachment1Path: Listado de rutas de carpetas donde se buscará el archivo.<br>• …<br>• AttachmentNType: Configuración extensible para múltiples attachments. |

<a id="version-3-0-3-2"></a>

### 3.0.3.2 (2025-01-31)

| Tipo | Ámbito | Descripción |
|---|---|---|
| NEW | `ETAX_CONSULTA_CONTRIBUYENTE` | Implementación de nuevo RPA de ETAX_CONSULTA_CONTRIBUYENTE para automatizar en el sitio web de ETAX las consultas de Dígito Verificador y Verificar Certificación |
| NEW | `RPA CORE` | Se ha implementado una mejora en las políticas de seguridad al iniciar sesión en la aplicación RPADroid Shell, enfocada en la validación del atributo RPA_WEBCERTIFICATE_PIN en el perfil de usuario:<br>• Si el PIN del certificado de firma digital ha sido almacenado en el campo del atributo RPA_WEBCERTIFICATE_PIN y no está encriptado, la aplicación mostrará un mensaje de alerta. Este mensaje indicará la necesidad de configurar correctamente el PIN de manera encriptada.<br>• Si el PIN ha sido almacenado y está correctamente encriptado, la aplicación iniciará con normalidad, cumpliendo con las políticas de seguridad definidas.<br>• En caso de que el PIN no se haya almacenado en el atributo, no se realizará ninguna validación adicional, manteniendo el atributo como opcional y permitiendo el inicio de sesión sin alertas. |
| NEW | `CIC_AUTORIZACIONES` | Implementación de nuevo RPA de CIC_AUTORIZACIONES para automatizar el nuevo sitio web del CIC de SUGEF y realizar lo siguiente:<br>• Automatización del Agente GAUDI para realizar la autenticación de acceso al nuevo sitio web del CIC de SUGEF.<br>• Validar si una cédula tiene autorización de consulta crediticia mediante el Módulo Padrón del sistema CIC.<br>• Si la cédula no está autorizada, proceder con el flujo de autorización en el Módulo Autorizaciones, cargando los documentos correspondientes (cédula por ambos lados y formulario firmado).<br>• Verificar en el sitio web del CIC de SUGEF que la cédula haya sido autorizada. |
| NEW | `CONSULTA_CIC_SUGEF` | Implementación de nuevo RPA de CONSULTA_CIC_SUGEF para automatizar el nuevo sitio web del CIC de SUGEF y realizar lo siguiente:<br>• Automatización del Agente GAUDI para realizar la autenticación de acceso al nuevo sitio web del CIC de SUGEF.<br>• Validar si una cédula tiene autorización de consulta crediticia mediante el Módulo Padrón del sitio web del CIC de SUGEF.<br>• Dependiendo del resultado ("Autorización" o "No Autorización"), generar el reporte adecuado desde el Módulo Información Crediticia.<br>• Extraer toda la información del reporte crediticio. |

## Versiones por cliente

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
