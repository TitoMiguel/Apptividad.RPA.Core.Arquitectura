# Apptividad.RPA.Core.Arquitectura — Sitio de documentación técnica del Core RPA

Sitio estático de documentación de la arquitectura del **Core RPA de Apptividad**, organizado con
el **Modelo C4** (niveles de abstracción) y el framework **Diátaxis** (tipos de documentación).
Generador: **VitePress**. Diagramas en **Markdown + Mermaid**. Búsqueda local integrada.

El documento canónico es `file/Apptividad.Ozono.RPA.Core.Arquitectura.md`; el sitio lo presenta en páginas por nivel C4
y responsabilidad. El proyecto `Apptividad.Ozono` guarda una copia en
`Apptividad.Ozono.RPA.UI\Apptividad.Ozono.RPA.Core.Arquitectura.md`, que se actualiza con `npm run sync:canonico`.

## Estructura del repositorio

```text
Apptividad.RPA.Core.Arquitectura/
├── docs/
│   ├── .vitepress/config.mjs        # Configuración: nav, sidebar, búsqueda, Mermaid
│   ├── index.md                     # Portada
│   ├── 01-arquitectura/             # C4: contexto, contenedores, componentes, flujo, diagramas, ADR
│   ├── 02-referencia/               # Diátaxis · Referencia (persistencia, UDC, WCF, SPs, Activities, historial de versiones)
│   └── 03-operaciones/              # Diátaxis · Guías/Runbooks (monitoreo, despliegue, soporte)
├── scripts/check-links.mjs          # Validador de enlaces internos (sin red)
├── scripts/generar_historial_versiones.py  # Genera el historial de versiones desde el Excel de lanzamientos
├── scripts/sincronizar-documento-canonico.mjs  # Copia el documento canónico al proyecto Apptividad.Ozono
├── .github/workflows/rpa-arquitectura-pages.yml   # Validación, construcción y publicación en GitHub Pages
├── .markdownlint-cli2.jsonc         # Reglas de estilo Markdown
├── .lycheeignore                    # Exclusiones de validación de enlaces (localhost/infra interna)
├── package.json
└── README.md
```

## Requisitos

- **Node.js 18+** (probado con Node 24). No requiere Python.

## Instalar dependencias

```bash
npm install
```

## Ejecutar el sitio localmente

```bash
npm run docs:dev
```

Abre el servidor de desarrollo con recarga en caliente (por defecto en `http://localhost:5173`).

## Construir el sitio estático

```bash
npm run docs:build       # genera docs/.vitepress/dist
npm run docs:preview     # sirve la versión construida para revisión
```

El HTML final queda en `docs/.vitepress/dist/`.

## Validar la documentación

```bash
npm run lint:md          # markdownlint sobre docs/**/*.md y README.md
npm run check:links      # enlaces internos rotos (scripts/check-links.mjs)
npm run docs:build       # el build falla si hay enlaces internos rotos (ignoreDeadLinks: false)
```

El workflow de CI (`.github/workflows/rpa-arquitectura-pages.yml`) valida el estilo Markdown y los enlaces internos, y construye el sitio;
no valida enlaces externos. `.lycheeignore` contiene las exclusiones (`localhost` e infraestructura interna) para cuando se ejecute **lychee**.

## Generar el historial de versiones de RPADroid Shell

El anexo E del documento canónico y la página `docs/02-referencia/historial-versiones.md` se generan desde
`RPADroid Shell Releases And Change Log.xlsx` (hojas `Versiones`, `Clientes` y `Tipo Versión`).
No se editan a mano: la siguiente generación reemplaza el anexo completo y la página completa.

- **Requisitos:** Python 3 con `openpyxl`.
- **Comando:** `python scripts/generar_historial_versiones.py ["ruta del Excel"] [aaaa-mm-dd de inicio]`. Sin argumentos usa la ruta anterior y el 2025-01-01.
- **Qué publica:** versiones desde la fecha de inicio, notas de cambio, UDC y guías por versión, y versiones por cliente. No publica la columna «Ruta», que contiene rutas internas de la red. Una descripción combinada entre dos ámbitos se publica como una nota con ambos ámbitos.
- **Validaciones:** el script termina con el código 1, sin modificar archivos, si la fecha no tiene el formato aaaa-mm-dd, si el Excel no existe, si le falta alguna de las tres hojas o si no hay versiones desde la fecha indicada.
- **Después:** ejecute `npm run sync:canonico` y `npm run docs:build`.

## Sincronizar el documento canónico con Apptividad.Ozono

```bash
npm run sync:canonico
```

- **Origen:** `file/Apptividad.Ozono.RPA.Core.Arquitectura.md` de este repositorio. El proceso nunca escribe en el origen.
- **Destino:** `../Apptividad.Ozono/Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md`, es decir, el repositorio `Apptividad.Ozono` en la misma carpeta que este (por ejemplo, `E:\RPA`). Para otras ubicaciones: `node scripts/sincronizar-documento-canonico.mjs --origen <ruta> --destino <ruta>`.
- **Requisitos:** Node.js (el mismo del sitio) y el repositorio `Apptividad.Ozono` disponible en esa ruta, con permiso de escritura.
- **Archivos idénticos:** compara el SHA-256 de ambos; si coinciden, informa «SIN CAMBIOS» y no escribe.
- **Archivos distintos:** copia byte a byte (conserva la codificación y los finales de línea) en un archivo temporal de la carpeta de destino y lo renombra sobre el destino; después comprueba que el SHA-256 del destino sea igual al del origen e informa «COPIADO» con el tamaño y el hash.
- **Errores (código 1, destino sin cambios):** no existe el origen, no existe la carpeta de destino, el origen y el destino son el mismo archivo, no se puede leer alguno de los dos, no se puede escribir el destino (por ejemplo, archivo de solo lectura o en uso) o la copia no coincide con el origen.
- La copia en `Apptividad.Ozono` se confirma en ese repositorio con su propio flujo de Pull Request.
- El workflow de GitHub Pages no ejecuta este proceso, porque no tiene acceso al repositorio `Apptividad.Ozono`.

## Incorporar una nueva página

1. Crea el archivo `.md` en la carpeta del nivel C4 correspondiente (`01-arquitectura/`,
   `02-referencia/` o `03-operaciones/`).
2. Añade **frontmatter** consistente:

   ```yaml
   ---
   title: "Título de la página"
   description: "Una frase que resume el contenido."
   category: "Referencia"      # Tutorial | Guía | Referencia | Explicación
   c4Level: "Component"          # General | System Context | Container | Component | Code | Operación
   position: 5
   tags: [etiqueta1, etiqueta2]
   ---
   ```

3. Empieza el cuerpo con un único `# Título` (H1).
4. Enlaza la página en el Sidebar (ver siguiente sección).

## Modificar la navegación

La navegación superior (`nav`) y el menú lateral (`sidebar`) se definen en
`docs/.vitepress/config.mjs`. Para añadir una página al Sidebar, agrega un ítem
`{ text: '...', link: '/ruta/sin-extension' }` en la sección correspondiente. Las rutas usan
URLs limpias (sin `.md` ni `.html`).

## Convenciones

- **Diagramas:** siempre en bloques ```mermaid``` acompañados de una breve explicación textual.
- **Seguridad del contenido:** no se publican credenciales, PIN, service keys, direcciones internas, rutas compartidas específicas de clientes ni valores operativos sensibles; se omiten o se generalizan.
- **Un H1 por página**; el resto de encabezados en H2/H3 (alimentan la tabla de contenidos local).
- **No mezclar niveles C4** ni tipos Diátaxis distintos dentro de una misma página.
- **ADR**: registros inmutables en `01-arquitectura/adrs/`; no se reescriben.
- **Prefijos numéricos (excepción de nomenclatura):** los prefijos `01-`, `02-` y `03-` de las carpetas fijan el orden de las
  secciones de navegación y forman parte de las URL publicadas, por lo que no se renombran. La numeración `0001`, `0002`… de los
  ADR sigue la convención estándar de los registros de decisiones, que identifica cada decisión de forma permanente.

## Publicación en GitHub Pages (con GitHub Actions)

El sitio se publica automáticamente en **GitHub Pages** mediante el workflow ubicado en la
**raíz del repositorio** (los workflows solo se ejecutan desde ahí, no desde subcarpetas):

```text
.github/workflows/rpa-arquitectura-pages.yml
```

- **URL publicada:** `https://titomiguel.github.io/Apptividad.RPA.Core.Arquitectura/`
- **`base` de VitePress:** `/Apptividad.RPA.Core.Arquitectura/` (configurado en `docs/.vitepress/config.mjs`). Si el
  repositorio cambia de nombre, ajusta este valor al nuevo `/<nombre-repo>/`.
- **Disparadores:** cada `push` a `master`, o ejecución manual
  desde la pestaña **Actions** (`workflow_dispatch`).
- **Qué hace:** instala dependencias, valida Markdown y enlaces internos, construye el sitio y
  publica `docs/.vitepress/dist` como artefacto de Pages.

### Configuración única en GitHub (una sola vez)

1. En el repositorio: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. Asegúrate de que **Actions** esté habilitado (Settings → Actions → General).
3. Haz `push` de la rama `master` con el workflow y el contenido del repositorio. El primer
   despliegue aparecerá en **Actions**; al terminar, la URL queda disponible en Settings → Pages.
