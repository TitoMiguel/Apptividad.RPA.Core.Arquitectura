// Copia el documento canónico de la arquitectura hacia su ubicación en el proyecto Apptividad.Ozono.
// Origen (referencia):  file/Apptividad.Ozono.RPA.Core.Arquitectura.md de este repositorio.
// Destino (copia):      ../Apptividad.Ozono/Apptividad.Ozono.RPA.UI/Apptividad.Ozono.RPA.Core.Arquitectura.md
// La copia es byte a byte: conserva la codificación y los finales de línea. Nunca escribe en el origen.
// Si los contenidos ya son iguales, no escribe. Si son distintos, escribe un archivo temporal en la carpeta de destino
// y lo renombra sobre el destino, de modo que un error no deja el destino escrito a medias.
// Uso: npm run sync:canonico  (opcional: --origen <ruta> --destino <ruta>)
// Códigos de salida: 0 copia correcta o sin cambios; 1 error de validación, de lectura o de escritura.
import { createHash } from 'node:crypto'
import { existsSync, readFileSync, renameSync, rmSync, statSync, writeFileSync, openSync, fsyncSync, closeSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const NOMBRE_DOCUMENTO = 'Apptividad.Ozono.RPA.Core.Arquitectura.md'
const RAIZ_REPOSITORIO = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const ORIGEN_PREDETERMINADO = resolve(RAIZ_REPOSITORIO, 'file', NOMBRE_DOCUMENTO)
const DESTINO_PREDETERMINADO = resolve(RAIZ_REPOSITORIO, '..', 'Apptividad.Ozono', 'Apptividad.Ozono.RPA.UI', NOMBRE_DOCUMENTO)

/** Valor de un argumento con nombre (--origen o --destino), o el predeterminado. */
function GetArgument (pNombre, pPredeterminado) {
  const vIndice = process.argv.indexOf(pNombre)
  return vIndice >= 0 && process.argv[vIndice + 1] ? resolve(process.argv[vIndice + 1]) : pPredeterminado
}

/** Hash SHA-256 de un contenido. */
function GetHash (pContenido) {
  return createHash('sha256').update(pContenido).digest('hex')
}

/** Termina con código 1 y un mensaje claro. */
function Fail (pMensaje) {
  console.error(`ERROR: ${pMensaje}`)
  process.exit(1)
}

const vOrigen = GetArgument('--origen', ORIGEN_PREDETERMINADO)
const vDestino = GetArgument('--destino', DESTINO_PREDETERMINADO)
const vCarpetaDestino = dirname(vDestino)

if (vOrigen.toLowerCase() === vDestino.toLowerCase()) Fail('el origen y el destino son el mismo archivo.')
if (!existsSync(vOrigen) || !statSync(vOrigen).isFile()) Fail(`no existe el archivo de origen: ${vOrigen}`)
if (!existsSync(vCarpetaDestino) || !statSync(vCarpetaDestino).isDirectory()) Fail(`no existe la carpeta de destino: ${vCarpetaDestino}`)

let vContenidoOrigen
try {
  vContenidoOrigen = readFileSync(vOrigen)
} catch (vError) {
  Fail(`no se pudo leer el origen (${vError.code ?? vError.message}): ${vOrigen}`)
}
const vHashOrigen = GetHash(vContenidoOrigen)

if (existsSync(vDestino)) {
  let vContenidoDestino
  try {
    vContenidoDestino = readFileSync(vDestino)
  } catch (vError) {
    Fail(`no se pudo leer el destino (${vError.code ?? vError.message}): ${vDestino}`)
  }
  if (GetHash(vContenidoDestino) === vHashOrigen) {
    console.log(`SIN CAMBIOS: el destino ya es idéntico al origen (SHA-256 ${vHashOrigen}). No se escribió ningún archivo.`)
    process.exit(0)
  }
}

// Escritura atómica: archivo temporal en la misma carpeta y reemplazo por renombre
const vTemporal = `${vDestino}.sincronizacion-${process.pid}.tmp`
try {
  writeFileSync(vTemporal, vContenidoOrigen)
  const vDescriptor = openSync(vTemporal, 'r+')
  fsyncSync(vDescriptor)
  closeSync(vDescriptor)
  renameSync(vTemporal, vDestino)
} catch (vError) {
  rmSync(vTemporal, { force: true })
  Fail(`no se pudo escribir el destino (${vError.code ?? vError.message}); el destino no se modificó: ${vDestino}`)
}

const vHashDestino = GetHash(readFileSync(vDestino))
if (vHashDestino !== vHashOrigen) Fail(`la copia no coincide con el origen (destino ${vHashDestino}, origen ${vHashOrigen}).`)
console.log(`COPIADO: ${vOrigen} -> ${vDestino} (${vContenidoOrigen.length} bytes, SHA-256 ${vHashOrigen}).`)
