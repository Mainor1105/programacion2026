from pathlib import Path
import openpyxl
from openpyxl.chart import Reference, ScatterChart, Series
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from analisis_capacidad import analizar_lote_completo
from datos import RUTA_EXCEL, preparar_datos_completos


def _normalizar_texto(texto):
    reemplazos = (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"))
    t = " ".join(str(texto).strip().lower().split())
    for a, b in reemplazos:
        t = t.replace(a, b)
    return t


def _buscar_destino_variable(wb, nombre_variable):
    """Busca la hoja exacta de cada variable; si no existe, busca su bloque en la hoja 0
    o crea una pestaña nueva con las muestras apiladas.
    """
    objetivo = _normalizar_texto(nombre_variable)

    # 1. Buscar coincidencia exacta o inequívoca en las pestañas (desde la 2da hoja en adelante)
    for hoja in wb.sheetnames[1:]:
        h_norm = _normalizar_texto(hoja)

        coincide = False
        if "altura" in objetivo and "altura" in h_norm:
            coincide = True
        elif "superior" in objetivo and "sup" in h_norm and "inf" not in h_norm:
            coincide = True
        elif "inferior" in objetivo and "inf" in h_norm and "sup" not in h_norm:
            coincide = True
        elif objetivo == "peso" and "peso" in h_norm and "espesor" not in h_norm:
            coincide = True
        elif ("espesor" in objetivo or "pared" in objetivo) and ("espesor" in h_norm or "pared" in h_norm):
            coincide = True

        if coincide:
            ws = wb[hoja]
            for r in range(1, min(25, ws.max_row + 1)):
                val = ws.cell(row=r, column=1).value
                if val and "muestra" in _normalizar_texto(val):
                    return ws, r
            return ws, 7

    # 2. Si la pestaña no existe en el libro, buscar el bloque apilado en la hoja principal (hoja 0)
    ws0 = wb.worksheets[0]
    for r in range(1, ws0.max_row + 1):
        val = ws0.cell(row=r, column=1).value
        if val and "variable a medir" in _normalizar_texto(val):
            t_norm = _normalizar_texto(val)
            coincide_bloque = (
                ("altura" in objetivo and "altura" in t_norm)
                or ("superior" in objetivo and "sup" in t_norm and "inf" not in t_norm)
                or ("inferior" in objetivo and "inf" in t_norm and "sup" not in t_norm)
                or (objetivo == "peso" and "peso" in t_norm and "espesor" not in t_norm)
                or (("espesor" in objetivo or "pared" in objetivo) and ("espesor" in t_norm or "pared" in t_norm))
            )
            if coincide_bloque:
                for r_sub in range(r + 1, min(r + 10, ws0.max_row + 1)):
                    val_sub = ws0.cell(row=r_sub, column=1).value
                    if val_sub and "muestra" in _normalizar_texto(val_sub):
                        return ws0, r_sub
                return ws0, r + 4

    # 3. Si tampoco está en la hoja 0, crear pestaña nueva
    ws_nueva = wb.create_sheet(title=nombre_variable[:31])
    return ws_nueva, 7

def _obtener_rango_muestras(ws, fila_encabezado):
    """Detecta el rango completo de muestras (ej. 'B8:B107' o 'B8:D57') sin detenerse antes."""
    fila_ini = fila_encabezado + 1
    fila_fin = fila_ini

    # Avanzar mientras la columna A tenga un número de muestra válido
    while fila_fin <= ws.max_row:
        val_a = ws.cell(row=fila_fin, column=1).value
        if val_a is not None and str(val_a).strip().isdigit():
            fila_fin += 1
        else:
            break
    fila_fin -= 1
    if fila_fin < fila_ini:
        fila_fin = fila_ini

    # Detectar cuántas columnas a la derecha de B tienen datos numéricos en esa tabla (hasta col E=5)
    col_fin = 2
    for c in range(2, 6):
        val = ws.cell(row=fila_ini, column=c).value
        if isinstance(val, (int, float)):
            col_fin = c

    letra_fin = get_column_letter(col_fin)
    return fila_ini, fila_fin, f"B{fila_ini}:{letra_fin}{fila_fin}"


def _limpiar_zona_destino(ws, fila_inicio, fila_fin, col_inicio=6, col_fin=16):
    """Descombina cualquier rango que invada el área F:P desde fila_base hacia abajo."""
    fila_ini_segura = max(1, fila_inicio)
    rangos_a_descombinar = []
    for rango in list(ws.merged_cells.ranges):
        if not (
            rango.max_row < fila_ini_segura
            or rango.min_row > fila_fin
            or rango.max_col < col_inicio
            or rango.min_col > col_fin
        ):
            rangos_a_descombinar.append(str(rango))

    for r_str in rangos_a_descombinar:
        ws.unmerge_cells(r_str)

    for r in range(fila_ini_segura, fila_fin + 1):
        for c in range(col_inicio, col_fin + 1):
            celda = ws.cell(row=r, column=c)
            if not isinstance(celda, openpyxl.cell.cell.MergedCell):
                celda.value = None
                celda.fill = PatternFill(fill_type=None)
                celda.border = Border()


def _escribir_estudio_dinamico(ws, fila_base, nombre_variable, res):
    """Escribe las tablas dinámicas a partir de la columna F (F:G e I:K) con fórmulas universales."""
    _limpiar_zona_destino(ws, fila_base, fila_base + 105, col_inicio=6, col_fin=16)


    fill_osc = PatternFill("solid", fgColor="1F4E78")
    fill_cla = PatternFill("solid", fgColor="D9E1F2")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_sub = Font(name="Calibri", size=10, bold=True, color="1F4E78")
    f_bld = Font(name="Calibri", size=10, bold=True)
    f_nrm = Font(name="Calibri", size=10)
    borde = Border(
        left=Side(style="thin", color="BFBFBF"),
        right=Side(style="thin", color="BFBFBF"),
        top=Side(style="thin", color="BFBFBF"),
        bottom=Side(style="thin", color="BFBFBF"),
    )

    if not res["aplica"]:
        ws.merge_cells(start_row=fila_base, start_column=6, end_row=fila_base, end_column=11)
        c = ws.cell(row=fila_base, column=6, value=f"{nombre_variable}: {res['motivo']}")
        c.font = Font(name="Calibri", size=10, bold=True, color="9C0006")
        c.fill = PatternFill("solid", fgColor="FFC7CE")
        return

    # Si la hoja se acaba de crear y no tiene muestras en columna B, escribirlas
    if ws.cell(row=fila_base + 1, column=2).value is None and "muestras" in res:
        ws.cell(row=fila_base, column=1, value="Muestra #").font = f_bld
        ws.cell(row=fila_base, column=2, value=nombre_variable).font = f_bld
        for idx, val_m in enumerate(res["muestras"], start=1):
            ws.cell(row=fila_base + idx, column=1, value=idx)
            ws.cell(row=fila_base + idx, column=2, value=float(val_m))

    _, _, rango_datos = _obtener_rango_muestras(ws, fila_base)
    f_act = res["ficha_actual"]
    cap = res["capacidad"]
    u = res["unidad"]
    eu = f" ({u})" if u else ""
    b = fila_base

    # --- TABLA IZQUIERDA: Columnas F (6) y G (7) ---
    ws.merge_cells(start_row=b, start_column=6, end_row=b, end_column=7)
    t1 = ws.cell(row=b, column=6, value="Estudio de capacidad de proceso")
    t1.fill, t1.font, t1.alignment = fill_osc, f_hdr, Alignment(horizontal="center")

    filas_izq = [
        ("Especificaciones (ficha técnica)", None, True, None),
        (f"LSL - Mín{eu}", float(f_act["lsl"]), False, "0.00"),
        (f"Nominal{eu}", float(f_act["nominal"]), False, "0.00"),
        (f"USL - Máx{eu}", float(f_act["usl"]), False, "0.00"),
        (f"Tolerancia{eu}", f"=G{b+4}-G{b+2}", False, "0.00"),
        ("Estadísticos de la muestra", None, True, None),
        ("n (muestras)", f"=COUNT({rango_datos})", False, "0"),
        (f"Media{eu}", f"=AVERAGE({rango_datos})", False, "0.000"),
        (f"Desv. estándar σ{eu}", f"=STDEV({rango_datos})", False, "0.000"),
        (f"Mínimo medido{eu}", f"=MIN({rango_datos})", False, "0.00"),
        (f"Máximo medido{eu}", f"=MAX({rango_datos})", False, "0.00"),
        (f"Rango{eu}", f"=G{b+11}-G{b+10}", False, "0.00"),
        ("Índices de capacidad", None, True, None),
        ("Cp", f"=(G{b+4}-G{b+2})/(6*G{b+9})", False, "0.00"),
        ("Cpu", f"=(G{b+4}-G{b+8})/(3*G{b+9})", False, "0.00"),
        ("Cpl", f"=(G{b+8}-G{b+2})/(3*G{b+9})", False, "0.00"),
        ("Cpk", f"=MIN(G{b+15},G{b+16})", True, "0.00"),
        ("Evaluación", f'=IF(G{b+17}>=1.33,"Capaz",IF(G{b+17}>=1,"Marginal","No capaz"))', True, None),
        ("% esperado < LSL", f"=NORMDIST(G{b+2},G{b+8},G{b+9},TRUE)", False, "0.00%"),
        ("% esperado > USL", f"=1-NORMDIST(G{b+4},G{b+8},G{b+9},TRUE)", False, "0.00%"),
        ("% total fuera", f"=G{b+19}+G{b+20}", False, "0.00%"),
        ("PPM fuera", f"=G{b+21}*1000000", False, "0.00"),
    ]

    r_act = b + 1
    for etq, val, dest, fmt in filas_izq:
        if val is None:
            ws.merge_cells(start_row=r_act, start_column=6, end_row=r_act, end_column=7)
            c = ws.cell(row=r_act, column=6, value=etq)
            c.fill, c.font = fill_cla, f_sub
        else:
            c1 = ws.cell(row=r_act, column=6, value=etq)
            c2 = ws.cell(row=r_act, column=7, value=val)
            c1.font = f_bld if dest else f_nrm
            c2.font = f_bld if dest else f_nrm
            c2.alignment = Alignment(horizontal="right")
            if fmt:
                c2.number_format = fmt
            if etq == "Evaluación":
                colores = {
                    "Capaz": ("C6EFCE", "006100"),
                    "Marginal": ("FFEB9C", "9C6500"),
                    "No capaz": ("FFC7CE", "9C0006"),
                }
                bg, fg = colores.get(cap["evaluacion"], ("FFFFFF", "000000"))
                c2.fill = PatternFill("solid", fgColor=bg)
                c2.font = Font(name="Calibri", size=10, bold=True, color=fg)
            c1.border = c2.border = borde
        r_act += 1

    # --- TABLA DERECHA: Columnas I (9), J (10) y K (11) ---
    ws.merge_cells(start_row=b, start_column=9, end_row=b, end_column=11)
    t2 = ws.cell(row=b, column=9, value="Especificación requerida para Cpk objetivo")
    t2.fill, t2.font, t2.alignment = fill_osc, f_hdr, Alignment(horizontal="center")

    ws.cell(row=b + 1, column=9, value="Cpk objetivo").font = f_bld
    c_obj = ws.cell(row=b + 1, column=10, value=float(res["cpk_objetivo"]))
    c_obj.font, c_obj.number_format = f_bld, "0.00"
    c_obj.fill = PatternFill("solid", fgColor="FFF2CC")

    headers_der = ["Parámetro", "Actual (ficha)", "Requerido"]
    for idx, h_txt in enumerate(headers_der, start=9):
        ch = ws.cell(row=b + 2, column=idx, value=h_txt)
        ch.fill, ch.font, ch.border = fill_cla, f_sub, borde

    filas_der = [
        (f"Mín{eu}", f"=G{b+2}", f"=G{b+8}-3*J{b+1}*G{b+9}"),
        (f"Nominal{eu}", f"=G{b+3}", f"=G{b+8}"),
        (f"Máx{eu}", f"=G{b+4}", f"=G{b+8}+3*J{b+1}*G{b+9}"),
        (f"Tolerancia{eu}", f"=J{b+5}-J{b+3}", f"=K{b+5}-K{b+3}"),
        ("Cpk resultante", f"=G{b+17}", f"=MIN((K{b+5}-G{b+8})/(3*G{b+9}),(G{b+8}-K{b+3})/(3*G{b+9}))"),
    ]

    for offset, (param, f_actual, f_req) in enumerate(filas_der):
        r_d = b + 3 + offset
        c_p = ws.cell(row=r_d, column=9, value=param)
        c_a = ws.cell(row=r_d, column=10, value=f_actual)
        c_r = ws.cell(row=r_d, column=11, value=f_req)
        c_p.font = f_bld if "Cpk" in param else f_nrm
        c_a.font = f_bld if "Cpk" in param else f_nrm
        c_r.font = f_bld if "Cpk" in param else f_nrm
        c_a.number_format = c_r.number_format = "0.00"
        c_p.border = c_a.border = c_r.border = borde

    # --- TABLA DE CURVA NORMAL DINÁMICA (Columnas M=13 y N=14) + GRÁFICO NATIVO ---
    ws.cell(row=b, column=13, value=f"X{eu}").font = f_sub
    ws.cell(row=b, column=14, value="Densidad normal").font = f_sub

    n_puntos = 60
    for i in range(n_puntos):
        r_c = b + 1 + i
        f_x = f"=($G${b+8}-4*$G${b+9})+{i}*(8*$G${b+9}/{n_puntos-1})"
        f_y = f"=NORMDIST(M{r_c},$G${b+8},$G${b+9},FALSE)"
        cx = ws.cell(row=r_c, column=13, value=f_x)
        cy = ws.cell(row=r_c, column=14, value=f_y)
        cx.number_format = "0.00"
        cy.number_format = "0.000"

    chart = ScatterChart()
    chart.title = f"Capacidad de Proceso - {nombre_variable}"
    chart.style = 2
    chart.x_axis.title = f"Medición{eu}"
    chart.y_axis.title = "Densidad"
    chart.legend = None
    chart.width = 14
    chart.height = 8

    xvalues = Reference(ws, min_col=13, min_row=b + 1, max_row=b + n_puntos)
    yvalues = Reference(ws, min_col=14, min_row=b + 1, max_row=b + n_puntos)
    serie = Series(yvalues, xvalues, title="Distribución Normal")
    serie.graphicalProperties.line.solidFill = "1F4E78"
    serie.graphicalProperties.line.width = 22000
    chart.series.append(serie)

    ws.add_chart(chart, f"I{b+9}")

    anchos = {6: 26, 7: 13, 9: 18, 10: 14, 11: 14, 13: 11, 14: 14}
    for col_idx, ancho in anchos.items():
        letra = get_column_letter(col_idx)
        ws.column_dimensions[letra].width = max(ws.column_dimensions[letra].width or 0, ancho)



    _, _, rango_datos = _obtener_rango_muestras(ws, fila_base)
    f_act = res["ficha_actual"]
    cap = res["capacidad"]
    u = res["unidad"]
    eu = f" ({u})" if u else ""
    b = fila_base

    # --- TABLA IZQUIERDA: Columnas D (4) y E (5) ---
    ws.merge_cells(start_row=b, start_column=4, end_row=b, end_column=5)
    t1 = ws.cell(row=b, column=4, value="Estudio de capacidad de proceso")
    t1.fill, t1.font, t1.alignment = fill_osc, f_hdr, Alignment(horizontal="center")

    filas_izq = [
        ("Especificaciones (ficha técnica)", None, True, None),
        (f"LSL - Mín{eu}", float(f_act["lsl"]), False, "0.00"),
        (f"Nominal{eu}", float(f_act["nominal"]), False, "0.00"),
        (f"USL - Máx{eu}", float(f_act["usl"]), False, "0.00"),
        (f"Tolerancia{eu}", f"=E{b+4}-E{b+2}", False, "0.00"),
        ("Estadísticos de la muestra", None, True, None),
        ("n (muestras)", f"=COUNT({rango_datos})", False, "0"),
        (f"Media{eu}", f"=AVERAGE({rango_datos})", False, "0.000"),
        (f"Desv. estándar σ{eu}", f"=STDEV.S({rango_datos})", False, "0.000"),
        (f"Mínimo medido{eu}", f"=MIN({rango_datos})", False, "0.00"),
        (f"Máximo medido{eu}", f"=MAX({rango_datos})", False, "0.00"),
        (f"Rango{eu}", f"=E{b+11}-E{b+10}", False, "0.00"),
        ("Índices de capacidad", None, True, None),
        ("Cp", f"=(E{b+4}-E{b+2})/(6*E{b+9})", False, "0.00"),
        ("Cpu", f"=(E{b+4}-E{b+8})/(3*E{b+9})", False, "0.00"),
        ("Cpl", f"=(E{b+8}-E{b+2})/(3*E{b+9})", False, "0.00"),
        ("Cpk", f"=MIN(E{b+15},E{b+16})", True, "0.00"),
        ("Evaluación", f'=IF(E{b+17}>=1.33,"Capaz",IF(E{b+17}>=1,"Marginal","No capaz"))', True, None),
        ("% esperado < LSL", f"=NORM.DIST(E{b+2},E{b+8},E{b+9},TRUE)", False, "0.00%"),
        ("% esperado > USL", f"=1-NORM.DIST(E{b+4},E{b+8},E{b+9},TRUE)", False, "0.00%"),
        ("% total fuera", f"=E{b+19}+E{b+20}", False, "0.00%"),
        ("PPM fuera", f"=E{b+21}*1000000", False, "0.00"),
    ]

    r_act = b + 1
    for etq, val, dest, fmt in filas_izq:
        if val is None:
            ws.merge_cells(start_row=r_act, start_column=4, end_row=r_act, end_column=5)
            c = ws.cell(row=r_act, column=4, value=etq)
            c.fill, c.font = fill_cla, f_sub
        else:
            c1 = ws.cell(row=r_act, column=4, value=etq)
            c2 = ws.cell(row=r_act, column=5, value=val)
            c1.font = f_bld if dest else f_nrm
            c2.font = f_bld if dest else f_nrm
            c2.alignment = Alignment(horizontal="right")
            if fmt:
                c2.number_format = fmt
            if etq == "Evaluación":
                colores = {
                    "Capaz": ("C6EFCE", "006100"),
                    "Marginal": ("FFEB9C", "9C6500"),
                    "No capaz": ("FFC7CE", "9C0006"),
                }
                bg, fg = colores.get(cap["evaluacion"], ("FFFFFF", "000000"))
                c2.fill = PatternFill("solid", fgColor=bg)
                c2.font = Font(name="Calibri", size=10, bold=True, color=fg)
            c1.border = c2.border = borde
        r_act += 1

    # --- TABLA DERECHA: Columnas G (7), H (8) e I (9) ---
    ws.merge_cells(start_row=b, start_column=7, end_row=b, end_column=9)
    t2 = ws.cell(row=b, column=7, value="Especificación requerida para Cpk objetivo")
    t2.fill, t2.font, t2.alignment = fill_osc, f_hdr, Alignment(horizontal="center")

    ws.cell(row=b + 1, column=7, value="Cpk objetivo").font = f_bld
    c_obj = ws.cell(row=b + 1, column=8, value=float(res["cpk_objetivo"]))
    c_obj.font, c_obj.number_format = f_bld, "0.00"
    c_obj.fill = PatternFill("solid", fgColor="FFF2CC")

    headers_der = ["Parámetro", "Actual (ficha)", "Requerido"]
    for idx, h_txt in enumerate(headers_der, start=7):
        ch = ws.cell(row=b + 2, column=idx, value=h_txt)
        ch.fill, ch.font, ch.border = fill_cla, f_sub, borde

    filas_der = [
        (f"Mín{eu}", f"=E{b+2}", f"=E{b+8}-3*H{b+1}*E{b+9}"),
        (f"Nominal{eu}", f"=E{b+3}", f"=E{b+8}"),
        (f"Máx{eu}", f"=E{b+4}", f"=E{b+8}+3*H{b+1}*E{b+9}"),
        (f"Tolerancia{eu}", f"=H{b+5}-H{b+3}", f"=I{b+5}-I{b+3}"),
        ("Cpk resultante", f"=E{b+17}", f"=MIN((I{b+5}-E{b+8})/(3*E{b+9}),(E{b+8}-I{b+3})/(3*E{b+9}))"),
    ]

    for offset, (param, f_actual, f_req) in enumerate(filas_der):
        r_d = b + 3 + offset
        c_p = ws.cell(row=r_d, column=7, value=param)
        c_a = ws.cell(row=r_d, column=8, value=f_actual)
        c_r = ws.cell(row=r_d, column=9, value=f_req)
        c_p.font = f_bld if "Cpk" in param else f_nrm
        c_a.font = f_bld if "Cpk" in param else f_nrm
        c_r.font = f_bld if "Cpk" in param else f_nrm
        c_a.number_format = c_r.number_format = "0.00"
        c_p.border = c_a.border = c_r.border = borde

    # --- TABLA DE CURVA NORMAL DINÁMICA (Columnas K=11 y L=12) + GRÁFICO NATIVO ---
    ws.cell(row=b, column=11, value=f"X{eu}").font = f_sub
    ws.cell(row=b, column=12, value="Densidad normal").font = f_sub

    n_puntos = 60
    for i in range(n_puntos):
        r_c = b + 1 + i
        f_x = f"=($E${b+8}-4*$E${b+9})+{i}*(8*$E${b+9}/{n_puntos-1})"
        f_y = f"=NORM.DIST(K{r_c},$E${b+8},$E${b+9},FALSE)"
        cx = ws.cell(row=r_c, column=11, value=f_x)
        cy = ws.cell(row=r_c, column=12, value=f_y)
        cx.number_format = "0.00"
        cy.number_format = "0.000"

    chart = ScatterChart()
    chart.title = f"Capacidad de Proceso - {nombre_variable}"
    chart.style = 2
    chart.x_axis.title = f"Medición{eu}"
    chart.y_axis.title = "Densidad"
    chart.legend = None
    chart.width = 14
    chart.height = 8

    xvalues = Reference(ws, min_col=11, min_row=b + 1, max_row=b + n_puntos)
    yvalues = Reference(ws, min_col=12, min_row=b + 1, max_row=b + n_puntos)
    serie = Series(yvalues, xvalues, title="Distribución Normal")
    serie.graphicalProperties.line.solidFill = "1F4E78"
    serie.graphicalProperties.line.width = 22000
    chart.series.append(serie)

    ws.add_chart(chart, f"G{b+9}")

    anchos = {4: 26, 5: 13, 7: 18, 8: 14, 9: 14, 11: 11, 12: 14}
    for col_idx, ancho in anchos.items():
        letra = get_column_letter(col_idx)
        ws.column_dimensions[letra].width = max(ws.column_dimensions[letra].width or 0, ancho)


def mostrar_resumen_consola(reporte):
    """Imprime los resultados del estudio en la terminal."""
    print(f"\nProducto: {reporte['meta']['titulo']} | Lote: {reporte['meta']['lote']}\n")
    for nombre, res in reporte["estudios"].items():
        if not res["aplica"]:
            print(f"✘ {nombre.upper()}: {res['motivo']}\n")
            continue
        est, cap = res["estadisticos"], res["capacidad"]
        f_act, f_nue, u = res["ficha_actual"], res["nueva_ficha"], res["unidad"]
        print(f"✔ {nombre.upper()} (n = {est['n']})")
        print(f"  Media: {est['media']:.3f} {u} | σ: {est['sigma']:.3f} {u}")
        print(f"  Cp: {cap['cp']:.2f} | Cpk: {cap['cpk']:.2f} ({cap['evaluacion']}) | PPM: {cap['ppm_fuera']:.1f}")
        print(f"  Ficha actual -> Mín: {f_act['lsl']:.2f} | Nom: {f_act['nominal']:.2f} | Máx: {f_act['usl']:.2f}")
        print(f"  Requerido    -> Mín: {f_nue['min_req']:.2f} | Nom: {f_nue['nom_req']:.2f} | Máx: {f_nue['max_req']:.2f}\n")


def generar_excel_dinamico(ruta_entrada, reporte):
    """Escribe las tablas con fórmulas y gráficos dinámicos en el archivo Excel."""
    ruta_entrada = Path(ruta_entrada)
    ruta_salida = ruta_entrada.with_name(f"{ruta_entrada.stem}_DINAMICO.xlsx")
    wb = openpyxl.load_workbook(ruta_entrada)

    for nombre_var, res in reporte["estudios"].items():
        ws_dest, fila_enc = _buscar_destino_variable(wb, nombre_var)
        print(f"   -> Procesando '{nombre_var}' en hoja '{ws_dest.title}' (fila {fila_enc})")
        _escribir_estudio_dinamico(ws_dest, fila_enc, nombre_var, res)

    wb.save(ruta_salida)
    print(f"\n✔ Archivo dinámico guardado en:\n{ruta_salida}")


def menu():
    ruta_actual = Path(RUTA_EXCEL)
    cpk_objetivo = 1.0

    while True:
        print("\n" + "=" * 50)
        print("  ESTUDIO DE CAPACIDAD DE PROCESO")
        print("=" * 50)
        print("1. Generar estudio dinámico en Excel")
        print("2. Ver resultados en consola (sin modificar Excel)")
        print("3. Salir")
        print("=" * 50)

        opcion = input("Selecciona una opción (1-3): ").strip()

        if opcion == "1":
            datos_lote = preparar_datos_completos(ruta_actual)
            if datos_lote:
                reporte = analizar_lote_completo(datos_lote, cpk_objetivo=cpk_objetivo)
                try:
                    generar_excel_dinamico(ruta_actual, reporte)
                except PermissionError:
                    print("\n✘ Error: Cierra el archivo Excel antes de generar el reporte.")

        elif opcion == "2":
            datos_lote = preparar_datos_completos(ruta_actual)
            if datos_lote:
                reporte = analizar_lote_completo(datos_lote, cpk_objetivo=cpk_objetivo)
                mostrar_resumen_consola(reporte)

        elif opcion == "3":
            print("Saliendo del programa...")
            break
        else:
            print("Opción no válida. Elige entre 1 y 3.")


if __name__ == "__main__":
    menu()
