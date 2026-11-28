---
title: "Errores, resiliencia y recuperación"
description: "Explicación: taxonomía de errores, excepciones especializadas y el patrón de Recovery."
category: "Explicación"
c4Level: "Operación"
position: 3
tags: [errores, recuperacion, resiliencia]
---

# Errores, resiliencia y recuperación

## Errores, resiliencia, reintentos y recuperación

### Taxonomía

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

### Excepciones especializadas

El Core define excepciones específicas para timeout, certificados, worker cancelado, negocio, desktop/excel/web activities, EdgeDriver, mensajes nulos, configuración crítica, captcha, sesiones, Shell, navegador, sitio no disponible, usuario no autorizado y workflow. Esto permite recuperación dirigida y mensajes más precisos.

### Patrón de Recovery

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

### Recuperación automática del RPADroid Shell

Desde la versión 3.1.0.2, el Core agrega una recuperación por capas, que actúa de la más local a la más amplia. Las capas de recuperación y supervisión están desactivadas de forma predeterminada y se habilitan por UDC.

| Capa | Qué resuelve | Mecanismo |
|---|---|---|
| Apertura del navegador | Una falla pasajera al abrir Edge. | Reintento único y liberación del controlador ([Automatización web](/01-arquitectura/componentes/automatizacion-web)). |
| Instancia KeepAlive | Una instancia cancelada por el sistema. | `SHELL_REBOOT_AFTER_CANCELLATION`: la recrea con esperas crecientes y un límite por hora. |
| Servicio | Una instancia que deja de avanzar o un servicio sin instancias. | `SHELL_SUPERVISOR_ACTIVITY`, vigilancia interna: cancela y crea otra instancia. |
| Shell | Un Shell que termina sin cierre ordenado o que deja de responder. | Supervisor externo: ejecuta la tarea programada de reinicio. |
| Equipo | Arranque diario o al iniciar sesión. | BAT de reinicio con comprobación del arranque ([Despliegue](/03-operaciones/despliegue-actualizacion)). |

Ninguna capa actúa ante una cancelación pedida por el usuario, y cada una tiene su propio límite para evitar reinicios sin fin. El detalle de cada mecanismo está en [RPADroid Shell](/01-arquitectura/componentes/rpadroid-shell).
