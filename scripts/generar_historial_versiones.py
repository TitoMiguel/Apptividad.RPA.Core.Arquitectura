"""Genera el historial de versiones de los paquetes de RPADroid Shell desde el Excel de lanzamientos.

Lee las hojas «Versiones», «Clientes» y «Tipo Versión» de «RPADroid Shell Releases And Change Log.xlsx» y escribe el
mismo contenido en:
  - el anexo E del documento canónico (file/Apptividad.Ozono.RPA.Core.Arquitectura.md), entre su título y la conclusión;
  - la página completa del sitio docs/02-referencia/historial-versiones.md.
El contenido se genera una sola vez y solo cambia el nivel de los títulos, de modo que ambas presentaciones no divergen.

Uso (desde la raíz del repositorio):
    python scripts/generar_historial_versiones.py ["ruta del Excel"] [aaaa-mm-dd de inicio]
Requiere openpyxl. No modifica el Excel.
"""
import datetime
import re
import sys
from pathlib import Path

import openpyxl

EXCEL_PREDETERMINADO = r'E:\RPA\@tests\rpa_core\RPADroid Shell Releases And Change Log.xlsx'
INICIO_PREDETERMINADO = '2025-01-01'
RAIZ = Path(__file__).resolve().parent.parent
DOCUMENTO_CANONICO = RAIZ / 'file' / 'Apptividad.Ozono.RPA.Core.Arquitectura.md'
PAGINA_SITIO = RAIZ / 'docs' / '02-referencia' / 'historial-versiones.md'
TITULO_ANEXO = '## E. Historial de versiones de los paquetes de RPADroid Shell\n'
TITULO_CONCLUSION = '## Conclusión\n'
ENCABEZADO_PAGINA = (
    '---\n'
    'title: "Historial de versiones de RPADroid Shell"\n'
    'description: "Referencia: versiones de los paquetes de RPADroid Shell publicadas desde 2025, sus notas de cambio y las versiones por cliente."\n'
    'category: "Referencia"\n'
    'c4Level: "Code"\n'
    'position: 8\n'
    'tags: [referencia, versiones, clientes]\n'
    '---\n'
    '\n'
    '# Historial de versiones de los paquetes de RPADroid Shell\n'
)
SIN_DATO = '—'


def GetMergedValue(pHoja, pFila: int, pColumna: int):
    """Valor de la celda; si está vacía y pertenece a un rango combinado, el de la celda superior izquierda."""
    vValor = pHoja.cell(pFila, pColumna).value
    if vValor is not None:
        return vValor
    for vRango in pHoja.merged_cells.ranges:
        if vRango.min_row <= pFila <= vRango.max_row and vRango.min_col <= pColumna <= vRango.max_col:
            return pHoja.cell(vRango.min_row, vRango.min_col).value
    return None


def IsMergedContinuation(pHoja, pFila: int, pColumna: int) -> bool:
    """Indica si la celda es parte de un rango combinado que empieza en una fila anterior."""
    return any(vRango.min_row < pFila <= vRango.max_row and vRango.min_col <= pColumna <= vRango.max_col
               for vRango in pHoja.merged_cells.ranges)


def FormatCell(pTexto) -> str:
    """Texto de la fuente para una celda de tabla Markdown, sin cambiar su contenido."""
    if pTexto is None or str(pTexto).strip() == '':
        return SIN_DATO
    vLineas = [vLinea.strip() for vLinea in str(pTexto).replace('\r', '').split('\n')]
    vLineas = ['• ' + vLinea[1:].strip() if vLinea.startswith('*') else vLinea for vLinea in vLineas if vLinea]
    return '<br>'.join(vLineas).replace('|', '\\|')


def FormatUdc(pTexto) -> str:
    """Convierte «UDCCODE: X / UDCID: a, b» en «`X`: `a`, `b`»; si no reconoce el formato, conserva el texto."""
    if pTexto is None or str(pTexto).strip() == '':
        return SIN_DATO
    vBloques = re.findall(r'UDCCODE:\s*([^\n]+?)\s*(?:\n\s*UDCID:\s*([^\n]+))?(?=\n|$)', str(pTexto))
    if not vBloques:
        return FormatCell(pTexto)
    vPartes = []
    for vCodigos, vIds in vBloques:
        vCodigo = ', '.join(f'`{c.strip()}`' for c in vCodigos.split(',') if c.strip())
        vPartes.append(vCodigo + (': ' + ', '.join(f'`{i.strip()}`' for i in vIds.split(',') if i.strip()) if vIds else ''))
    return '<br>'.join(vPartes)


def ReadVersions(pLibro, pInicio: str) -> list:
    """Versiones de la hoja «Versiones» con fecha igual o posterior a pInicio, de la más reciente a la más antigua."""
    vHoja = pLibro['Versiones']
    vVersiones = []
    vActual = None
    for vFila in range(3, vHoja.max_row + 1):
        vVersion = GetMergedValue(vHoja, vFila, 1)
        if vVersion is None:
            continue
        if vActual is None or vActual['Version'] != str(vVersion):
            vFecha = GetMergedValue(vHoja, vFila, 2)
            vActual = {
                'Version': str(vVersion),
                'Fecha': vFecha.strftime('%Y-%m-%d') if isinstance(vFecha, datetime.datetime) else str(vFecha),
                'Udc': GetMergedValue(vHoja, vFila, 7),
                'Guia': GetMergedValue(vHoja, vFila, 8),
                'Notas': [],
            }
            vVersiones.append(vActual)
        vTipo, vAmbito = vHoja.cell(vFila, 4).value, vHoja.cell(vFila, 5).value
        # Una descripción combinada con la fila anterior pertenece a la misma nota: se suma el ámbito
        if IsMergedContinuation(vHoja, vFila, 6) and vActual['Notas']:
            vActual['Notas'][-1]['Ambitos'].append(vAmbito)
            continue
        if vTipo or vAmbito or vHoja.cell(vFila, 6).value:
            vActual['Notas'].append({'Tipo': vTipo, 'Ambitos': [vAmbito], 'Descripcion': vHoja.cell(vFila, 6).value})
    return [v for v in vVersiones if v['Fecha'] >= pInicio]


def ReadClients(pLibro) -> list:
    """Filas de la hoja «Clientes», con el número y el cliente de las celdas combinadas."""
    vHoja = pLibro['Clientes']
    vFilas = []
    for vFila in range(2, vHoja.max_row + 1):
        vNumero = GetMergedValue(vHoja, vFila, 1)
        vFilas.append({
            'Numero': int(vNumero) if isinstance(vNumero, float) else vNumero,
            'Cliente': GetMergedValue(vHoja, vFila, 2),
            'Servicio': vHoja.cell(vFila, 3).value,
            'VersionCliente': vHoja.cell(vFila, 4).value,
            'VersionLiberada': vHoja.cell(vFila, 5).value,
            'TieneLiberada': vHoja.cell(vFila, 6).value,
        })
    return vFilas


def ReadTypes(pLibro) -> dict:
    return {str(f[0]): str(f[1]) for f in pLibro['Tipo Versión'].iter_rows(min_row=2, values_only=True) if f[0]}


def JoinList(pElementos: list) -> str:
    """Enumeración en español: «a», «a y b», «a, b y c»."""
    vElementos = [str(e) for e in pElementos]
    return vElementos[0] if len(vElementos) == 1 else ', '.join(vElementos[:-1]) + ' y ' + vElementos[-1]


def BuildContent(pVersiones: list, pClientes: list, pTipos: dict, pInicio: str, pNivel: int) -> str:
    """Contenido del historial. pNivel es el nivel de título de los apartados (3 en el documento canónico, 2 en el sitio).

    El texto describe solo las versiones y los clientes: no menciona la fuente, su procesamiento ni su actualización.
    """
    vH = '#' * pNivel
    # En el documento canónico los apartados se numeran como los demás anexos (E.1, E.2…); en el sitio, no
    vNumeracion = iter([f'E.{i} ' for i in range(1, 4)]) if pNivel == 3 else iter([''] * 3)
    vNotas = sum(len(v['Notas']) for v in pVersiones)
    vUltima = pVersiones[0]
    vL = []
    vL.append(f"Versiones de los paquetes de RPADroid Shell publicadas desde el {pInicio} hasta la versión {vUltima['Version']} "
              f"({vUltima['Fecha']}): **{len(pVersiones)} versiones** y **{vNotas} notas de cambio**. Las fechas usan el formato aaaa-mm-dd.")
    vL.append('')
    vL.append('- **Versión publicada:** versión disponible de RPADroid Shell. Que una versión esté publicada no significa que esté instalada en un cliente.')
    vL.append('- **Versión de un cliente:** versión de RPADroid Shell que usa un cliente en un servicio RPA (apartado «Versiones por cliente»).')
    vL.append('- **Tipo de nota:** ' + '; '.join(f'`{k}`, {v[0].lower() + v[1:]}' for k, v in pTipos.items()) + '.')
    vL.append('- **Ámbito:** `RPA CORE` para los cambios del Core RPA; en los demás casos, el servicio RPA (IdService) que cambia.')
    vL.append('')
    vL.append(f'{vH} {next(vNumeracion)}Resumen de versiones')
    vL.append('')
    vL.append('| Versión | Fecha | Notas | Ámbitos | UDC que agrega o cambia | Guía de implementación |')
    vL.append('|---|---|---|---|---|---|')
    for v in pVersiones:
        vAmbitos = sorted({str(a) for n in v['Notas'] for a in n['Ambitos'] if a})
        vAncla = 'version-' + v['Version'].replace('.', '-')
        vL.append(f"| [{v['Version']}](#{vAncla}) | {v['Fecha']} | {len(v['Notas'])} | "
                  f"{', '.join(f'`{a}`' for a in vAmbitos) or SIN_DATO} | {FormatUdc(v['Udc'])} | {FormatCell(v['Guia'])} |")
    vL.append('')
    vL.append(f'{vH} {next(vNumeracion)}Notas de cada versión')
    vL.append('')
    for v in pVersiones:
        vL.append(f"<a id=\"version-{v['Version'].replace('.', '-')}\"></a>")
        vL.append('')
        vL.append(f"{vH}# {v['Version']} ({v['Fecha']})")
        vL.append('')
        vL.append('| Tipo | Ámbito | Descripción |')
        vL.append('|---|---|---|')
        for n in v['Notas']:
            vAmbito = ', '.join(f'`{a}`' for a in n['Ambitos'] if a) or SIN_DATO
            vL.append(f"| {n['Tipo'] or SIN_DATO} | {vAmbito} | {FormatCell(n['Descripcion'])} |")
        vL.append('')
    vL.append(f'{vH} {next(vNumeracion)}Versiones por cliente')
    vL.append('')
    vL.append('Versión de RPADroid Shell que usa cada cliente en cada servicio RPA, versión liberada para ese servicio y si el cliente ya la tiene.')
    vL.append('')
    vL.append('| N.º | Cliente | Servicio RPA (IdService) | Versión del cliente | Versión liberada | ¿El cliente tiene la versión liberada? |')
    vL.append('|---|---|---|---|---|---|')
    for c in pClientes:
        vL.append(f"| {c['Numero']} | {c['Cliente'] or SIN_DATO} | {('`' + c['Servicio'] + '`') if c['Servicio'] else 'Sin servicios RPA registrados'} | "
                  f"{c['VersionCliente'] or SIN_DATO} | {c['VersionLiberada'] or SIN_DATO} | {c['TieneLiberada'] or SIN_DATO} |")
    return '\n'.join(vL) + '\n'


def WritePreservingEol(pRuta: Path, pTexto: str, pFinLinea: str) -> None:
    """Escribe el texto con el final de línea indicado en un archivo temporal que luego reemplaza al original."""
    vTemporal = pRuta.with_name(pRuta.name + '.tmp')
    with open(vTemporal, 'w', encoding='utf-8', newline='') as vArchivo:
        vArchivo.write(pTexto.replace('\r\n', '\n').replace('\n', pFinLinea))
    vTemporal.replace(pRuta)


def ReplaceAnnex(pRuta: Path, pContenido: str) -> None:
    """Reemplaza el cuerpo del anexo E del documento canónico, entre su título y la conclusión."""
    with open(pRuta, encoding='utf-8', newline='') as vArchivo:
        vTexto = vArchivo.read()
    vFinLinea = '\r\n' if '\r\n' in vTexto else '\n'
    vTexto = vTexto.replace('\r\n', '\n')
    vInicio, vFin = vTexto.find(TITULO_ANEXO), vTexto.find(TITULO_CONCLUSION)
    if vInicio < 0 or vFin < vInicio:
        raise SystemExit(f'No se encontró el anexo E o la conclusión en {pRuta}. No se modificó ningún archivo.')
    vTexto = vTexto[:vInicio + len(TITULO_ANEXO)] + '\n' + pContenido + '\n' + vTexto[vFin:]
    WritePreservingEol(pRuta, vTexto, vFinLinea)


def WriteSitePage(pRuta: Path, pContenido: str) -> None:
    """Escribe la página completa del sitio: encabezado YAML, título y contenido."""
    vFinLinea = '\n'
    if pRuta.exists():
        with open(pRuta, encoding='utf-8', newline='') as vArchivo:
            vFinLinea = '\r\n' if '\r\n' in vArchivo.read() else '\n'
    WritePreservingEol(pRuta, ENCABEZADO_PAGINA + '\n' + pContenido, vFinLinea)


def Main() -> None:
    vExcel = sys.argv[1] if len(sys.argv) > 1 else EXCEL_PREDETERMINADO
    vInicio = sys.argv[2] if len(sys.argv) > 2 else INICIO_PREDETERMINADO
    # Validaciones previas: si la entrada no es válida, el script termina sin modificar ningún archivo
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', vInicio):
        raise SystemExit(f'La fecha de inicio "{vInicio}" no tiene el formato aaaa-mm-dd. No se modificó ningún archivo.')
    if not Path(vExcel).is_file():
        raise SystemExit(f'No existe el archivo "{vExcel}". No se modificó ningún archivo.')
    vLibro = openpyxl.load_workbook(vExcel, data_only=True, read_only=False)
    vHojasFaltantes = [vHoja for vHoja in ('Versiones', 'Clientes', 'Tipo Versión') if vHoja not in vLibro.sheetnames]
    if vHojasFaltantes:
        raise SystemExit(f'Faltan las hojas {vHojasFaltantes} en el Excel. No se modificó ningún archivo.')
    vVersiones = ReadVersions(vLibro, vInicio)
    if not vVersiones:
        raise SystemExit(f'No hay versiones desde el {vInicio}. No se modificó ningún archivo.')
    vClientes = ReadClients(vLibro)
    vTipos = ReadTypes(vLibro)
    ReplaceAnnex(DOCUMENTO_CANONICO, BuildContent(vVersiones, vClientes, vTipos, vInicio, 3))
    WriteSitePage(PAGINA_SITIO, BuildContent(vVersiones, vClientes, vTipos, vInicio, 2))
    print(f'Versiones: {len(vVersiones)}; notas: {sum(len(v["Notas"]) for v in vVersiones)}; registros de clientes: {len(vClientes)}.')


if __name__ == '__main__':
    Main()
