"""PROYECTO · PARTE 3 — app.py: menú y generación del Excel dinámico
Une datos.py (Parte 1) y analisis_capacidad.py (Parte 2) y escribe, en cada pestaña
de variable, un estudio de capacidad con FÓRMULAS de Excel y un gráfico de curva normal
con los límites de la ficha técnica y los límites requeridos para el Cpk objetivo.
También crea una pestaña "Resumen" con todas las variables.
"""

from pathlib import Path

import openpyxl
from openpyxl.cell.cell import MergedCell
from openpyxl.chart import Reference, ScatterChart, Series
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter, quote_sheetname

# Importación tolerante a mayúsculas/minúsculas (Windows no distingue, Mac/Linux sí)
try:
    from datos import RUTA_EXCEL, preparar_datos_completos
except ImportError:
    from datos import RUTA_EXCEL, preparar_datos_completos
try:
    from analisis_capacidad import analizar_lote_completo
except ImportError:
    from analisis_capacidad import analizar_lote_completo


# ----------------------------------------------------------------------------
# Estilos
# ----------------------------------------------------------------------------
FILL_OSC = PatternFill("solid", fgColor="1F4E78")
FILL_CLA = PatternFill("solid", fgColor="D9E1F2")
FILL_OBJ = PatternFill("solid", fgColor="FFF2CC")
F_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
F_SUB = Font(name="Calibri", size=10, bold=True, color="1F4E78")
F_BLD = Font(name="Calibri", size=10, bold=True)
F_NRM = Font(name="Calibri", size=10)
_LADO = Side(style="thin", color="BFBFBF")
BORDE = Border(left=_LADO, right=_LADO, top=_LADO, bottom=_LADO)

# Columnas donde se escribe el estudio (la zona A:D queda intacta para los datos)
COL_ETQ, COL_VAL = 6, 7                 # F, G  -> tabla de capacidad
COL_PAR, COL_ACT, COL_REQ = 9, 10, 11   # I, J, K -> nueva ficha técnica
COL_X, COL_Y = 13, 14                   # M, N  -> puntos de la curva normal
COL_LIN_N, COL_LIN_X, COL_LIN_Y = 16, 17, 18  # P, Q, R -> líneas verticales del gráfico
N_PUNTOS = 60


# ----------------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------------
def _normalizar_texto(texto):
    reemplazos = (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"))
    t = " ".join(str(texto).strip().lower().split())
    for a, b in reemplazos:
        t = t.replace(a, b)
    return t


def _coincide_variable(objetivo, texto):
    """True si el texto (nombre de hoja o título) corresponde a la variable buscada."""
    o, t = _normalizar_texto(objetivo), _normalizar_texto(texto)
    if "altura" in o:
        return "altura" in t
    if "superior" in o and "diametro" in o:
        return "sup" in t and "diam" in t
    if "inferior" in o and "diametro" in o:
        return "inf" in t and "diam" in t
    if o == "peso":
        return "peso" in t and "espesor" not in t
    if "espesor" in o or "pared" in o:
        return "espesor" in t or "pared" in t
    return o == t


def _es_numero(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _buscar_fila_encabezado(ws):
    for r in range(1, min(30, ws.max_row) + 1):
        val = ws.cell(row=r, column=1).value
        if val and "muestra" in _normalizar_texto(val):
            return r
    return None


def _buscar_destino_variable(wb, nombre_variable):
    """Devuelve (hoja, fila_encabezado, creada). Busca la pestaña de la variable;
    si no existe, crea una nueva."""
    for hoja in wb.sheetnames[1:]:
        if _coincide_variable(nombre_variable, hoja):
            ws = wb[hoja]
            fila = _buscar_fila_encabezado(ws)
            if fila is not None:
                return ws, fila, False

    ws_nueva = wb.create_sheet(title=nombre_variable[:31])
    return ws_nueva, 7, True


def _obtener_rango_muestras(ws, fila_encabezado):
    """Rango de datos: desde la fila siguiente al encabezado mientras la columna A
    tenga un número de muestra (se detiene en 'Promedio' o en una celda vacía).
    Las muestras están apiladas en la columna B; se agregan C y D solo si también
    contienen datos propios (no celdas combinadas)."""
    fila_ini = fila_encabezado + 1
    fila_fin = fila_ini - 1
    r = fila_ini
    while r <= ws.max_row and _es_numero(ws.cell(row=r, column=1).value):
        fila_fin = r
        r += 1
    if fila_fin < fila_ini:
        return None

    col_fin = 2
    for c in (3, 4):
        celda = ws.cell(row=fila_ini, column=c)
        if isinstance(celda, MergedCell) or celda.value in (None, ""):
            break
        col_fin = c
    return f"$B${fila_ini}:${get_column_letter(col_fin)}${fila_fin}"


def _limpiar_zona_destino(ws, fila_ini, fila_fin, col_ini=COL_ETQ, col_fin=COL_LIN_Y + 1):
    """Descombina y borra la zona donde se escribirá el estudio (no toca A:D)."""
    for rango in list(ws.merged_cells.ranges):
        if not (rango.max_row < fila_ini or rango.min_row > fila_fin
                or rango.max_col < col_ini or rango.min_col > col_fin):
            ws.unmerge_cells(str(rango))
    for r in range(fila_ini, fila_fin + 1):
        for c in range(col_ini, col_fin + 1):
            celda = ws.cell(row=r, column=c)
            celda.value = None
            celda.fill = PatternFill(fill_type=None)
            celda.border = Border()
    ws._charts = []


def _titulo(ws, fila, col_ini, col_fin, texto, fill=FILL_OSC, font=F_HDR):
    ws.merge_cells(start_row=fila, start_column=col_ini, end_row=fila, end_column=col_fin)
    c = ws.cell(row=fila, column=col_ini, value=texto)
    c.fill, c.font = fill, font
    c.alignment = Alignment(horizontal="center")
    return c


# ----------------------------------------------------------------------------
# Escritura del estudio de una variable
# ----------------------------------------------------------------------------
def _escribir_estudio(ws, b, nombre_variable, res):
    """Escribe el estudio a partir de la fila b (fila del encabezado 'Muestra #').
    Devuelve un diccionario con las celdas clave (para la hoja Resumen) o None."""
    _limpiar_zona_destino(ws, b, b + N_PUNTOS + 5)

    if not res["aplica"]:
        c = _titulo(ws, b, COL_ETQ, COL_REQ, f"{nombre_variable}: {res['motivo']}")
        c.fill = PatternFill("solid", fgColor="FFC7CE")
        c.font = Font(name="Calibri", size=10, bold=True, color="9C0006")
        return None

    rango = _obtener_rango_muestras(ws, b)
    if rango is None:
        c = _titulo(ws, b, COL_ETQ, COL_REQ, f"{nombre_variable}: no se encontraron muestras")
        c.fill = PatternFill("solid", fgColor="FFC7CE")
        return None

    f_act = res["ficha_actual"]
    u = res["unidad"].strip()
    eu = f" ({u})" if u else ""
    G = get_column_letter(COL_VAL)          # "G"
    J = get_column_letter(COL_ACT)          # "J"
    K = get_column_letter(COL_REQ)          # "K"

    # Fila de cada dato en la tabla izquierda (se calculan aquí para no equivocarse)
    filas = [
        ("Especificaciones (ficha técnica)", None, None),
        ("lsl", f"LSL - Mín{eu}", float(f_act["lsl"])),
        ("nom", f"Nominal{eu}", float(f_act["nominal"])),
        ("usl", f"USL - Máx{eu}", float(f_act["usl"])),
        ("tol", f"Tolerancia{eu}", "={usl}-{lsl}"),
        ("Estadísticos de la muestra", None, None),
        ("n", "n (muestras)", f"=COUNT({rango})"),
        ("media", f"Media{eu}", f"=AVERAGE({rango})"),
        ("sigma", f"Desv. estándar σ{eu}", f"=STDEV({rango})"),
        ("min", f"Mínimo medido{eu}", f"=MIN({rango})"),
        ("max", f"Máximo medido{eu}", f"=MAX({rango})"),
        ("rango", f"Rango{eu}", "={max}-{min}"),
        ("Índices de capacidad", None, None),
        ("cp", "Cp", "=({usl}-{lsl})/(6*{sigma})"),
        ("cpu", "Cpu", "=({usl}-{media})/(3*{sigma})"),
        ("cpl", "Cpl", "=({media}-{lsl})/(3*{sigma})"),
        ("cpk", "Cpk", "=MIN({cpu},{cpl})"),
        ("eval", "Evaluación", '=IF({cpk}>=1.33,"Capaz",IF({cpk}>=1,"Marginal","No capaz"))'),
        ("p_lsl", "% esperado < LSL", "=NORMDIST({lsl},{media},{sigma},TRUE)"),
        ("p_usl", "% esperado > USL", "=1-NORMDIST({usl},{media},{sigma},TRUE)"),
        ("p_tot", "% total fuera", "={p_lsl}+{p_usl}"),
        ("ppm", "PPM fuera", "={p_tot}*1000000"),
    ]
    ref = {}
    r = b + 1
    for clave, _, valor in filas:
        if valor is not None:
            ref[clave] = f"${G}${r}"
        r += 1
    ref["obj"] = f"${J}${b + 1}"

    formatos = {"n": "0", "cp": "0.00", "cpu": "0.00", "cpl": "0.00", "cpk": "0.00",
                "p_lsl": "0.00%", "p_usl": "0.00%", "p_tot": "0.00%", "ppm": "#,##0"}

    # --- Tabla izquierda (F:G) ---
    _titulo(ws, b, COL_ETQ, COL_VAL, "Estudio de capacidad de proceso")
    r = b + 1
    for clave, etiqueta, valor in filas:
        if valor is None:
            _titulo(ws, r, COL_ETQ, COL_VAL, clave, fill=FILL_CLA, font=F_SUB)
        else:
            if isinstance(valor, str):
                valor = valor.format(**ref)
            c1 = ws.cell(row=r, column=COL_ETQ, value=etiqueta)
            c2 = ws.cell(row=r, column=COL_VAL, value=valor)
            negrita = clave in ("cpk", "eval")
            c1.font = c2.font = F_BLD if negrita else F_NRM
            c2.alignment = Alignment(horizontal="right")
            c2.number_format = formatos.get(clave, "0.000")
            c1.border = c2.border = BORDE
        r += 1

    # Colores de la evaluación con formato condicional (se actualizan solos)
    celda_eval = ref["eval"].replace("$", "")
    for texto, bg, fg in (("Capaz", "C6EFCE", "006100"),
                          ("Marginal", "FFEB9C", "9C6500"),
                          ("No capaz", "FFC7CE", "9C0006")):
        ws.conditional_formatting.add(
            celda_eval,
            FormulaRule(formula=[f'{ref["eval"]}="{texto}"'],
                        fill=PatternFill("solid", fgColor=bg),
                        font=Font(bold=True, color=fg)),
        )

    # --- Tabla derecha (I:K): nueva ficha técnica para el Cpk objetivo ---
    _titulo(ws, b, COL_PAR, COL_REQ, "Especificación requerida para Cpk objetivo")
    ws.cell(row=b + 1, column=COL_PAR, value="Cpk objetivo (editable)").font = F_BLD
    c_obj = ws.cell(row=b + 1, column=COL_ACT, value=float(res["cpk_objetivo"]))
    c_obj.font, c_obj.number_format, c_obj.fill = F_BLD, "0.00", FILL_OBJ

    for i, h in enumerate(("Parámetro", "Actual (ficha)", "Requerido")):
        ch = ws.cell(row=b + 2, column=COL_PAR + i, value=h)
        ch.fill, ch.font, ch.border = FILL_CLA, F_SUB, BORDE

    r_min, r_max = b + 3, b + 5
    ref["minreq"], ref["maxreq"] = f"${K}${r_min}", f"${K}${r_max}"
    filas_der = [
        (f"Mín{eu}", "={lsl}", "={media}-3*{obj}*{sigma}"),
        (f"Nominal{eu}", "={nom}", "={media}"),
        (f"Máx{eu}", "={usl}", "={media}+3*{obj}*{sigma}"),
        (f"Tolerancia{eu}", f"={J}{r_max}-{J}{r_min}", f"={K}{r_max}-{K}{r_min}"),
        ("Cpk resultante", "={cpk}",
         f"=MIN(({K}{r_max}-{{media}})/(3*{{sigma}}),({{media}}-{K}{r_min})/(3*{{sigma}}))"),
    ]
    for i, (param, f_a, f_r) in enumerate(filas_der):
        rr = b + 3 + i
        celdas = (ws.cell(row=rr, column=COL_PAR, value=param),
                  ws.cell(row=rr, column=COL_ACT, value=f_a.format(**ref)),
                  ws.cell(row=rr, column=COL_REQ, value=f_r.format(**ref)))
        for c in celdas:
            c.font = F_BLD if "Cpk" in param else F_NRM
            c.border = BORDE
        celdas[1].number_format = celdas[2].number_format = "0.00" if "Cpk" in param else "0.000"

    # --- Puntos de la curva normal (M:N) ---
    ws.cell(row=b, column=COL_X, value=f"X{eu}").font = F_SUB
    ws.cell(row=b, column=COL_Y, value="Densidad").font = F_SUB
    # El eje X cubre la curva y también los límites de la ficha
    x_ini = f"MIN({ref['lsl']},{ref['media']}-4*{ref['sigma']})"
    x_fin = f"MAX({ref['usl']},{ref['media']}+4*{ref['sigma']})"
    X = get_column_letter(COL_X)
    fila_x1 = b + 1
    for i in range(N_PUNTOS):
        rr = fila_x1 + i
        cx = ws.cell(row=rr, column=COL_X,
                     value=f"={x_ini}+{i}*({x_fin}-{x_ini})/{N_PUNTOS - 1}")
        cy = ws.cell(row=rr, column=COL_Y,
                     value=f"=NORMDIST({X}{rr},{ref['media']},{ref['sigma']},FALSE)")
        cx.number_format, cy.number_format = "0.000", "0.000"
    fila_xn = fila_x1 + N_PUNTOS - 1
    y_max = f"MAX(${get_column_letter(COL_Y)}${fila_x1}:${get_column_letter(COL_Y)}${fila_xn})*1.05"

    # --- Líneas verticales (P:R): 2 puntos por línea ---
    ws.cell(row=b, column=COL_LIN_N, value="Línea").font = F_SUB
    ws.cell(row=b, column=COL_LIN_X, value="X").font = F_SUB
    ws.cell(row=b, column=COL_LIN_Y, value="Y").font = F_SUB
    lineas = [
        ("LSL ficha", ref["lsl"], "C00000", "solid"),
        ("USL ficha", ref["usl"], "C00000", "solid"),
        ("Nominal", ref["nom"], "7F7F7F", "dash"),
        ("Mín req.", f"${K}${r_min}", "2E7D32", "dash"),
        ("Máx req.", f"${K}${r_max}", "2E7D32", "dash"),
    ]
    filas_lineas = []
    rr = b + 1
    for nombre, celda_x, _, _ in lineas:
        filas_lineas.append(rr)
        for y in ("0", y_max):  # punto inferior y punto superior de la línea
            ws.cell(row=rr, column=COL_LIN_N, value=nombre)
            ws.cell(row=rr, column=COL_LIN_X, value=f"={celda_x}").number_format = "0.000"
            ws.cell(row=rr, column=COL_LIN_Y, value=f"={y}").number_format = "0.000"
            rr += 1

    # --- Gráfico ---
    chart = ScatterChart()
    chart.title = f"Capacidad de proceso - {nombre_variable}"
    chart.x_axis.title = f"Medición{eu}"
    chart.y_axis.title = "Densidad"
    chart.x_axis.delete = False   # openpyxl 3.1 oculta los ejes si no se indica
    chart.y_axis.delete = False
    chart.x_axis.number_format = "0.00"
    chart.y_axis.majorGridlines = None
    chart.x_axis.majorGridlines = None
    chart.legend.position = "b"
    chart.width, chart.height = 22, 11

    xs = Reference(ws, min_col=COL_X, min_row=fila_x1, max_row=fila_xn)
    ys = Reference(ws, min_col=COL_Y, min_row=fila_x1, max_row=fila_xn)
    curva = Series(ys, xs, title="Distribución normal")
    curva.smooth = True
    curva.marker.symbol = "none"
    curva.graphicalProperties.line.solidFill = "1F4E78"
    curva.graphicalProperties.line.width = 28000
    chart.series.append(curva)

    for (nombre, _, color, estilo), fila_l in zip(lineas, filas_lineas):
        xs_l = Reference(ws, min_col=COL_LIN_X, min_row=fila_l, max_row=fila_l + 1)
        ys_l = Reference(ws, min_col=COL_LIN_Y, min_row=fila_l, max_row=fila_l + 1)
        s = Series(ys_l, xs_l, title=nombre)
        s.marker.symbol = "none"
        s.smooth = False
        s.graphicalProperties.line.solidFill = color
        s.graphicalProperties.line.width = 19000
        s.graphicalProperties.line.dashStyle = estilo
        chart.series.append(s)

    ws.add_chart(chart, f"{get_column_letter(COL_ETQ)}{b + 25}")  # debajo de las tablas

    anchos = {COL_ETQ: 26, COL_VAL: 13, COL_PAR: 22, COL_ACT: 14, COL_REQ: 14,
              COL_X: 10, COL_Y: 10, COL_LIN_N: 11, COL_LIN_X: 9, COL_LIN_Y: 9}
    for col, ancho in anchos.items():
        ws.column_dimensions[get_column_letter(col)].width = ancho

    return ref


# ----------------------------------------------------------------------------
# Hoja Resumen
# ----------------------------------------------------------------------------
def _escribir_resumen(wb, resumen, meta):
    if "Resumen" in wb.sheetnames:
        del wb["Resumen"]
    ws = wb.create_sheet("Resumen", 1)
    ws["A1"] = f"Resumen de capacidad de proceso - {meta['titulo']}"
    ws["A1"].font = Font(name="Calibri", size=13, bold=True, color="1F4E78")
    ws["A2"] = f"Lote: {meta['lote']}"

    columnas = [("Variable", None, None), ("n", "n", "0"), ("Media", "media", "0.000"),
                ("σ", "sigma", "0.000"), ("LSL", "lsl", "0.000"), ("USL", "usl", "0.000"),
                ("Cp", "cp", "0.00"), ("Cpk", "cpk", "0.00"), ("Evaluación", "eval", None),
                ("PPM fuera", "ppm", "#,##0"), ("Mín req.", "minreq", "0.000"),
                ("Máx req.", "maxreq", "0.000")]
    for j, (titulo, _, _) in enumerate(columnas, start=1):
        c = ws.cell(row=4, column=j, value=titulo)
        c.fill, c.font, c.border = FILL_OSC, F_HDR, BORDE
        c.alignment = Alignment(horizontal="center")

    fila = 5
    for nombre, (hoja, ref) in resumen.items():
        ws.cell(row=fila, column=1, value=nombre).border = BORDE
        if ref is None:
            c = ws.cell(row=fila, column=2, value="No aplica")
            c.font = Font(italic=True, color="9C0006")
        else:
            h = quote_sheetname(hoja)
            for j, (_, clave, fmt) in enumerate(columnas[1:], start=2):
                c = ws.cell(row=fila, column=j, value=f"={h}!{ref[clave]}")
                c.border = BORDE
                if fmt:
                    c.number_format = fmt
        fila += 1

    rango_eval = f"I5:I{fila - 1}"
    for texto, bg, fg in (("Capaz", "C6EFCE", "006100"),
                          ("Marginal", "FFEB9C", "9C6500"),
                          ("No capaz", "FFC7CE", "9C0006")):
        ws.conditional_formatting.add(
            rango_eval,
            FormulaRule(formula=[f'I5="{texto}"'],
                        fill=PatternFill("solid", fgColor=bg),
                        font=Font(bold=True, color=fg)))
    ws.column_dimensions["A"].width = 28
    for j in range(2, len(columnas) + 1):
        ws.column_dimensions[get_column_letter(j)].width = 12


# ----------------------------------------------------------------------------
# Flujo principal
# ----------------------------------------------------------------------------
def mostrar_resumen_consola(reporte):
    print(f"\nProducto: {reporte['meta']['titulo']} | Lote: {reporte['meta']['lote']}\n")
    for nombre, res in reporte["estudios"].items():
        if not res["aplica"]:
            print(f"✘ {nombre.upper()}: {res['motivo']}\n")
            continue
        est, cap = res["estadisticos"], res["capacidad"]
        f_act, f_nue, u = res["ficha_actual"], res["nueva_ficha"], res["unidad"].strip()
        print(f"✔ {nombre.upper()} (n = {est['n']})")
        print(f"  Media: {est['media']:.3f} {u} | σ: {est['sigma']:.3f} {u}")
        print(f"  Cp: {cap['cp']:.2f} | Cpk: {cap['cpk']:.2f} ({cap['evaluacion']}) | PPM: {cap['ppm_fuera']:,.0f}")
        print(f"  Ficha actual -> Mín: {f_act['lsl']:.3f} | Nom: {f_act['nominal']:.3f} | Máx: {f_act['usl']:.3f}")
        print(f"  Requerido    -> Mín: {f_nue['min_req']:.3f} | Nom: {f_nue['nom_req']:.3f} | Máx: {f_nue['max_req']:.3f}\n")


def generar_excel_dinamico(ruta_entrada, reporte):
    ruta_entrada = Path(ruta_entrada)
    ruta_salida = ruta_entrada.with_name(f"{ruta_entrada.stem}_DINAMICO.xlsx")
    wb = openpyxl.load_workbook(ruta_entrada)

    resumen = {}
    for nombre_var, res in reporte["estudios"].items():
        ws, fila_enc, creada = _buscar_destino_variable(wb, nombre_var)
        if creada and res.get("aplica"):
            # Hoja nueva: se copian las muestras apiladas en la columna B
            ws.cell(row=fila_enc, column=1, value="Muestra #").font = F_BLD
            ws.cell(row=fila_enc, column=2, value=nombre_var).font = F_BLD
            for i, v in enumerate(res["muestras"], start=1):
                ws.cell(row=fila_enc + i, column=1, value=i)
                ws.cell(row=fila_enc + i, column=2, value=float(v))
        print(f"   -> '{nombre_var}' en hoja '{ws.title}' (encabezado fila {fila_enc})")
        resumen[nombre_var] = (ws.title, _escribir_estudio(ws, fila_enc, nombre_var, res))

    # Las variables "No aplica" que no tienen hoja propia no deben crear hojas vacías
    for nombre in list(resumen):
        hoja, ref = resumen[nombre]
        if ref is None and hoja in wb.sheetnames and wb[hoja].max_row <= 8 \
                and _buscar_fila_encabezado(wb[hoja]) is None:
            del wb[hoja]

    _escribir_resumen(wb, resumen, reporte["meta"])

    # Que Excel recalcule todas las fórmulas al abrir el archivo
    wb.calculation.fullCalcOnLoad = True
    wb.save(ruta_salida)
    print(f"\n✔ Archivo dinámico guardado en:\n{ruta_salida}")
    return ruta_salida


def _resolver_ruta_excel():
    """Usa RUTA_EXCEL de datos.py; si no existe, busca el Excel en la carpeta del script."""
    ruta = Path(RUTA_EXCEL)
    if ruta.exists():
        return ruta
    carpeta = Path(__file__).resolve().parent
    candidatos = [p for p in carpeta.glob("*.xlsx")
                  if "_DINAMICO" not in p.stem and not p.name.startswith("~$")]
    if candidatos:
        print(f"Aviso: no existe '{ruta}'. Se usará '{candidatos[0].name}'.")
        return candidatos[0]
    return ruta


def menu():
    ruta_actual = _resolver_ruta_excel()
    cpk_objetivo = 1.0

    while True:
        print("\n" + "=" * 50)
        print("  ESTUDIO DE CAPACIDAD DE PROCESO")
        print("=" * 50)
        print(f"Archivo: {ruta_actual.name}")
        print(f"Cpk objetivo: {cpk_objetivo:.2f}")
        print("-" * 50)
        print("1. Generar estudio dinámico en Excel")
        print("2. Ver resultados en consola (sin modificar Excel)")
        print("3. Cambiar Cpk objetivo")
        print("4. Salir")
        print("=" * 50)

        opcion = input("Selecciona una opción (1-4): ").strip()

        if opcion in ("1", "2"):
            datos_lote = preparar_datos_completos(ruta_actual)
            if not datos_lote:
                continue
            reporte = analizar_lote_completo(datos_lote, cpk_objetivo=cpk_objetivo)
            if opcion == "2":
                mostrar_resumen_consola(reporte)
            else:
                try:
                    generar_excel_dinamico(ruta_actual, reporte)
                except PermissionError:
                    print("\n✘ Error: cierra el archivo _DINAMICO en Excel y vuelve a intentarlo.")
        elif opcion == "3":
            try:
                nuevo = float(input("Nuevo Cpk objetivo (ej. 1.33): ").replace(",", "."))
                if nuevo <= 0:
                    raise ValueError
                cpk_objetivo = nuevo
            except ValueError:
                print("Valor no válido.")
        elif opcion == "4":
            print("Saliendo del programa...")
            break
        else:
            print("Opción no válida. Elige entre 1 y 4.")


if __name__ == "__main__":
    menu()