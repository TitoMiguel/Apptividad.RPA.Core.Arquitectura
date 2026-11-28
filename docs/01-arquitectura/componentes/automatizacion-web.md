---
title: "Automatización web y autenticación externa"
description: "Nivel Component (C4): navegador y EdgeDriver, captcha, certificados, firma digital y Agente GAUDI."
category: "Referencia"
c4Level: "Component"
position: 5
tags: [componente, edge, captcha, gaudi, certificado]
---

# Automatización web y autenticación externa

## Automatización web y ciclo de vida del navegador

### Modos de navegador

| Modo | Componentes | Estado |
|---|---|---|
| Selenium Edge | `OpenQA.Selenium`, `WebDriver`, helpers Selenium y EdgeDriver | Mecanismo principal actual. |
| IE/MSHTML/SHDocVw | `mshtml`, `Interop.SHDocVw`, helpers y BAT heredados | Compatibilidad histórica. |
| Navegador interno | `RPAHelperBrowserInternal` | Disponible según UDC/robot. |

### Creación y limpieza de Edge

1. Construir `RPAWebModel` con tipo Selenium Edge.
2. Invocar helper de creación y capturar IDs de procesos.
3. Reintentar y distinguir errores de driver.
4. Al limpiar: `Quit`, `Dispose`, liberar COM y eliminar procesos residuales.

El RPADroid Shell actualiza EdgeDriver de forma automática y dispone de una fuente alternativa administrada. La versión mayor del driver debe coincidir con la versión mayor de Edge.

### Fallas al abrir Edge

Desde la versión 3.1.0.2, una falla al abrir Edge no deja la instancia detenida en un mensaje. El helper `RPAHelperBrowserSelenium` la trata así:

1. **Reintento único ante una falla pasajera.** Solo se reintenta cuando el error puede ser momentáneo: el navegador se cerró durante el arranque («Chrome instance exited») o el controlador no logró crear la sesión («session not created»). La incompatibilidad de versiones entre Edge y EdgeDriver es permanente y no se reintenta, aunque también contenga «session not created».
2. **Liberación del controlador.** Si el intento falla, se cierran la sesión y el servicio de EdgeDriver, y con ellos el navegador que hubiera alcanzado a abrir, para no dejar procesos del controlador con el puerto o el perfil ocupados.
3. **Versiones en el error.** El mensaje incluye la versión de Edge, la de EdgeDriver y si Edge tiene una actualización descargada pendiente de aplicar. Edge señala esa actualización con el archivo `new_msedge.exe` junto a `msedge.exe`, el mismo criterio que usa el BAT de reinicio antes de iniciar el Shell.
4. **Alerta que se cierra sola.** La alerta del error no es modal y se cierra después de los segundos indicados en el UDC `EDGE_ALERT_AUTO_CLOSE_SECONDS`. Si el UDC no está disponible, se usa el parámetro `EdgeAlertAutoCloseSeconds` del archivo de configuración y, en último caso, 60 segundos. El valor 0 omite la alerta y solo registra el error; los valores válidos van de 5 a 600.

### Carga de páginas y esperas

Tres UDC permiten ajustar cómo EdgeDriver espera la carga de una página: `EDGE_DRIVER_PAGE_LOAD_STRATEGY` (`Normal`, `Eager` o `None`), `EDGE_DRIVER_PAGE_LOAD_TIMEOUT_SECONDS` y `EDGE_DRIVER_SCRIPT_TIMEOUT_SECONDS`. Con sus valores predeterminados (vacío y 0), el driver conserva su comportamiento habitual. El helper `RPAHelperBrowserSelenium` los aplica al crear el navegador mediante `SetPageLoadStrategy` y `SetDriverTimeouts`.

Dos parámetros del archivo de configuración reducen el trabajo de las esperas sin cambiar su duración total:

- `WebBrowser.WaitPollingMilliseconds` (100 ms de forma predeterminada) es el intervalo con el que `WaitWebBrowser` revisa si la página está lista; el tiempo máximo sigue definido en segundos por la actividad.
- `WebBrowser.EventSessionMilliseconds` (15 ms de forma predeterminada) es la pausa que `RPAUtils.ApplicationDoEvents` intercala entre los ciclos de eventos de la interfaz, para que una espera no procese eventos sin pausa ni consuma procesador de forma continua.

**Validación del sitio (`ValidateWebSite.xaml`).** Este subworkflow compartido del Core comprueba, después de cada evento (por ejemplo, un clic o la carga de una URL), que el sitio no muestre un error conocido. Usa `WaitUntilConditionActivity` para buscar en el HTML la expresión regular `WEBSITE_SERVER_ERROR` durante los segundos de `WAITING_SECONDS`, neutraliza las alertas de JavaScript con el script `DISABLE_JAVASCRIPT_ALERT` y, ante un error, reintenta cargando `URL_BASE` las veces indicadas en el valor C de `WAITING_SECONDS`. El mensaje del sitio se informa con la frase `WEBSITE_MESSAGE`. Todos estos parámetros pertenecen al paquete UDC de cada RPA (`[SERVICIO]_RPA_DEF`). Con el parámetro opcional `COMPLETE_WHEN_NO_MATCH` del paquete UDC del RPA (`[SERVICIO]_RPA_DEF`) en `TRUE`, la validación termina en cuanto la primera lectura del HTML no contiene ninguna de esas expresiones, en lugar de esperar todo el tiempo configurado; sin el parámetro, o en `FALSE`, conserva el comportamiento habitual. El subworkflow ya no repite la validación con `ValidateRegexMatchWithHTMLActivity` después de cargar la URL, porque `WaitUntilConditionActivity` cubre esa comprobación.

### Interacción con el DOM

- Identificación por Id, atributo, XPath, regex y HTML/iframe.
- Click con espera, click sin espera y click con validación.
- Lectura y escritura de valores.
- Selección de checkbox.
- Extracción de tablas, imágenes, HTML, XML y regex.
- JavaScript antes y después de la Activity.
- Control de alertas, popups, campos dinámicos y título. El cierre automático de alertas de JavaScript se controla con el UDC `CLOSE_JAVASCRIPT_ALERT`; con `SKIP_CLOSE_JAVASCRIPT_ALERT` habilitado, se omite en las cinco activities que solo leen el DOM (`ExtractDataActivity`, `GetElementValueActivity`, `ValidateElementActivity`, `ValidateRegexMatchWithHTMLActivity` y `WaitUntilConditionActivity`), porque por su implementación no pueden abrir alertas. Cada activity lo indica con la propiedad `IsPopupCloseRequired` de `BaseWebActivity`.
- Validación del documento y del sitio.

### Cambios externos y robustez

Un cambio externo puede afectar identificadores, DOM, autenticación, sesión expirada, popups, formularios o reportes. La mitigación combina selectores configurables por UDC, regex tolerantes, errores conocidos, reintentos, recarga de URL y recuperación de sesión.

## Captcha y aprovisionamiento

### Modos

| Modo | Componentes | Comportamiento |
|---|---|---|
| Manual | `WaitUntilCaptchaResolvedActivity` | El usuario resuelve y confirma; puede existir timeout o cierre automático. |
| Automático directo | `ResolveCaptchaActivity`, Decaptcha | Captura metadata/imagen, consume servicio y escribe solución. |
| Aprovisionado | Enqueue/Get/Process/SetProvisioning | Encola captcha, un proceso lo resuelve y el robot consulta/actualiza estado. |

### Parámetros y seguridad

- Compañía/owner y service key.
- Reintentos y mayúsculas.
- OperationId y RPA.
- URL y site key obtenidos del DOM.
- Imagen Base64 y propiedades extendidas.
- Feedback de solución correcta/incorrecta.

Service keys y credenciales deben enmascararse y nunca aparecer en logs de texto plano.

## Certificados, firma digital y Agente GAUDI

### Componentes externos

Agente GAUDI es una aplicación del Banco Central de Costa Rica utilizada por los procesos CIC para autenticar mediante firma digital. No pertenece a Apptividad.

- Tarjeta o dispositivo de firma digital.
- Lector y controladores.
- Certificado personal visible en la sesión Windows.
- Ventanas de Windows Security.
- PIN asociado al usuario/certificado.
- Sitio CIC/SUGEF que solicita autenticación.

### Relación usuario-máquina-certificado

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

### Automatización y PIN

- `LoadUrlAndCertificateSelectionActivity` carga URL y automatiza selección de certificado. Desde la versión 3.1.0.2, valida los datos del certificado (nombre y PIN) sin abrir mensajes modales: si faltan, registra el error y la instancia no queda detenida esperando a una persona. La búsqueda de la ventana de selección con UI Automation se cancela ante cualquier salida de la actividad, de modo que la ventana no queda abierta.
- `AuthenticateDigitalSignatureActivity` opera GAUDI con UI Automation.
- `UpdateWebCertificatePINActivity` actualiza el PIN cuando está permitido.
- `SignFileActivity` firma PDF con certificado.
- Subworkflows GAUDI validan conexión, autenticación y estado.

El RPADroid Shell valida el cifrado de `RPA_WEBCERTIFICATE_PIN`: el texto plano genera una alerta, el valor cifrado permite el inicio y la ausencia del valor se trata como opcional.
