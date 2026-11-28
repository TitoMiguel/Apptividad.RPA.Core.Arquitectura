---
title: "Riesgos y deuda técnica"
description: "Explicación: riesgos técnicos y mejoras arquitectónicas recomendadas."
category: "Explicación"
c4Level: "Operación"
position: 10
tags: [riesgos, deuda-tecnica]
---

# Riesgos y deuda técnica

## Riesgos, deuda técnica y vacíos documentales

### Riesgos técnicos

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

### Mejoras arquitectónicas recomendadas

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
