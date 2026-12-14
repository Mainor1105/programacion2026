from io import BytesIO
from pathlib import Path
import matplotlib.pyplot as plt
import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from datos import RUTA_EXCEL, preparar_datos_completos
from analisis_capacidad import analizar_lote_completo

def _normalizar_texto(texto):
    reemplazos = (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"))
    t = str(texto).strip().lower()
    for a, b in reemplazos:
        t = t.replace(a, b)
    return t

def _buscar_destinos_variables(wb, nombre_variable):
    objetivo = _normalizar_texto(nombre_variable)
    palabra_clave = objetivo.split()[0]

    for hoja in wb.sheetnames[1:]:
        h_norm = _normalizar_texto(hoja)
        if objetivo == h_norm or objetivo in h_norm or h_norm in objetivo or palabra_clave in h_norm:
            ws = wb[hoja]
            for r in range(1, min(20, ws.max_row + 1)):
                val = ws.cell(row=r, column=1).value
                if val and "muestra" in _normalizar_texto(val):
                    return ws, r
            return ws, 6

    if len(wb.sheetnames) > 1:
        ws_nueva = wb.create_sheet(title=nombre_variable[:31])
        return ws_nueva, 6

    ws_principal = wb.worksheets[0]
    for r in range(1, ws_principal.max_row + 1):
        val = ws_principal.cell(row=r, column=1).value
        if val is None:
            continue
        texto_norm = _normalizar_texto(val)
        if "variable a medir" in texto_norm and objetivo in texto_norm:
            for r_sub in range(r + 1, min(r + 10, ws_principal.max_row + 1)):
                val_sub = ws_principal.cell(row=r_sub, column=1).value
                if val_sub and "muestra" in _normalizar_texto(val_sub):
                    return ws_principal, r_sub
            return ws_principal, r + 4

    ws_nueva = wb.create_sheet(title=nombre_variable[:31])
    return ws_nueva, 6

def _limpiar_zona_destino(ws, fila_inicio, fila_fin, col_inicio=4, col_fin=12):
    rangos_a_descombinar = []
    for rango in ws.merged_cells.ranges:
        if not (rango.max_row < fila_inicio or rango.min_row > fila_fin or
                rango.max_col < col_inicio or rango.min_col > col_fin):
            rangos_a_descombinar.append(str(rango))
    for r_str in rangos_a_descombinar:
        ws.unmerge_cells(r_str)
    for r in range(fila_inicio, fila_fin + 1):
        for c in range(col_inicio, col_fin + 1):
            celda = ws.cell(row=r, column=c)
            celda.value = None
            celda.fill = PatternFill(fill_type=None)
            celda.border = Border()

def _generar_grafico_capacidad(nombre_variable, res, meta):
    graf, est, cap = res["grafica"], res["estadisticos"], res["capacidad"]
    f_act, f_nue, u = res["ficha_actual"], res["nueva_ficha"], res["unidad"]
    fig, ax = plt.subplots(figsize=(6.0, 3.3), dpi=115)
    ax.plot(graf["x"], graf["y"], color="#1F4E78", linewidth=2.0, label="Distribución normal")
    ax.fill_between(graf["x"], graf["y"], color="#BDD7EE", alpha=0.45)
    ax.axvline(f_act["lsl"], color="#C00000", linestyle="-", linewidth=1.6, label=f"LSL ({f_act['lsl']:.2f})")
    ax.axvline(f_act["usl"], color="#C00000", linestyle="-", linewidth=1.6, label=f"USL ({f_act['usl']:.2f})")
    ax.axvline(f_act["nominal"], color="#595959", linestyle=":", linewidth=1.3, label=f"Nom ({f_act['nominal']:.2f})")
    ax.axvline(f_nue["min_req"], color="#2E75B6", linestyle="--", linewidth=1.5, label=f"Mín Cpk ({f_nue['min_req']:.2f})")
    ax.axvline(f_nue["max_req"], color="#2E75B6", linestyle="--", linewidth=1.5, label=f"Máx Cpk ({f_nue['max_req']:.2f})")
    ax.axvline(est["media"], color="#548235", linestyle="-.", linewidth=1.4, label=f"Media ({est['media']:.2f})")
    ax.set_title(f"{nombre_variable} | Cpk={cap['cpk']:.2f} ({cap['evaluacion']})", fontsize=9, fontweight="bold")
    ax.set_xlabel(f"Medición ({u})" if u else "Medición", fontsize=8)
    ax.set_ylabel("Densidad", fontsize=8)
    ax.tick_params(labelsize=7.5)
    ax.set_ylim(0, graf["altura_y"] * 1.15)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="upper right", fontsize=6.5, framealpha=0.9)
    plt.tight_layout()
    buf = BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return XLImage(buf)
def _escribir_tablas_plantilla(ws, fila_base, nombre_variable, res):
    _limpiar_zona_destino(ws, fila_base, fila_base + 24, col_inicio=4, col_fin=12)
    fill_osc = PatternFill("solid", fgColor="1F4E78")
    fill_cla = PatternFill("solid", fgColor="D9E1F2")
    fill_gri = PatternFill("solid", fgColor="F2F2F2")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_sub = Font(name="Calibri", size=10, bold=True, color="1F4E78")
    f_bld = Font(name="Calibri", size=10, bold=True)
    f_nrm = Font(name="Calibri", size=10)
    borde = Border(left=Side(style="thin", color="BFBFBF"), right=Side(style="thin", color="BFBFBF"), top=Side(style="thin", color="BFBFBF"), bottom=Side(style="thin", color="BFBFBF"))

    if not res["aplica"]:
        ws.merge_cells(start_row=fila_base, start_column=6, end_row=fila_base, end_column=11)
        c = ws.cell(row=fila_base, column=6, value=f"{nombre_variable}: {res['motivo']}")
        c.font = Font(name="Calibri", size=10, bold=True, color="C00006")
        c.fill = PatternFill("solid", fgColor="FFC7CE")
        return

    est, cap, f_act, f_nue, u = res["estadisticos"], res["capacidad"], res["ficha_actual"], res["nueva_ficha"], res["unidad"]
    eu = f" ({u})" if u else ""

    ws.merge_cells(start_row=fila_base, start_column=6, end_row=fila_base, end_column=7)
    t1 = ws.cell(row=fila_base, column=6, value="Estudio de capacidad de proceso")
    t1.fill, t1.font, t1.alignment = fill_osc, f_hdr, Alignment(horizontal="center")

    filas_izq = [
        ("Especificaciones (ficha técnica)", None, True), (f"LSL - Mín{eu}", round(f_act["lsl"], 2), False),
        (f"Nominal{eu}", round(f_act["nominal"], 2), False), (f"USL - Máx{eu}", round(f_act["usl"], 2), False),
        (f"Tolerancia{eu}", round(f_act["tolerancia"], 2), False), ("Estadísticos de la muestra", None, True),
        ("n (muestras)", est["n"], False), (f"Media{eu}", round(est["media"], 2), False),
        (f"Desv. estándar σ{eu}", round(est["sigma"], 2), False), (f"Mínimo medido{eu}", round(est["min_medido"], 2), False),
        (f"Máximo medido{eu}", round(est["max_medido"], 2), False), (f"Rango{eu}", round(est["rango"], 2), False),
        ("Índices de capacidad", None, True), ("Cp", round(cap["cp"], 2), False), ("Cpu", round(cap["cpu"], 2), False),
        ("Cpl", round(cap["cpl"], 2), False), ("Cpk", round(cap["cpk"], 2), True), ("Evaluación", cap["evaluacion"], True),
        ("% esperado < LSL", f"{cap['pct_menor_lsl']*100:.2f}%", False), ("% esperado > USL", f"{cap['pct_mayor_usl']*100:.2f}%", False),
        ("% total fuera", f"{cap['pct_total_fuera']*100:.2f}%", False), ("PPM fuera", round(cap["ppm_fuera"], 2), False)
    ]

    r_act = fila_base + 1
    for etq, val, dest in filas_izq:
        if val is None:
            ws.merge_cells(start_row=r_act, start_column=6, end_row=r_act, end_column=7)
            c = ws.cell(row=r_act, column=6, value=etq)
            c.fill, c.font = fill_cla, f_sub
        else:
            c1, c2 = ws.cell(row=r_act, column=6, value=etq), ws.cell(row=r_act, column=7, value=val)
            c1.font = f_bld if dest else f_nrm
            c2.font = f_bld if dest else f_nrm
            c2.alignment = Alignment(horizontal="right")
            if isinstance(val, float):
                c2.number_format = "0.00"
            if etq == "Evaluación":
                colores = {"Capaz": ("C6EFCE", "006100"), "Marginal": ("FFEB9C", "9C6500"), "No capaz": ("FFC7CE", "9C0006")}
                bg, fg = colores.get(val, ("FFFFFF", "000000"))
                c2.fill, c2.font = PatternFill("solid", fgColor=bg), Font(name="Calibri", size=10, bold=True, color=fg)
            c1.border = c2.border = borde
        r_act += 1

    ws.merge_cells(start_row=fila_base, start_column=9, end_row=fila_base, end_column=11)
    t2 = ws.cell(row=fila_base, column=9, value="Especificación requerida para Cpk objetivo")
    t2.fill, t2.font, t2.alignment = fill_osc, f_hdr, Alignment(horizontal="center")

    ws.cell(row=fila_base+1, column=9, value="Cpk objetivo").font = f_bld
    cm = ws.cell(row=fila_base+1, column=10, value=round(res["cpk_objetivo"], 2))
    cm.font, cm.number_format, cm.alignment = f_bld, "0.00", Alignment(horizontal="right")
    for col in (9, 10, 11):
        ws.cell(row=fila_base+1, column=col).border = borde
        ws.cell(row=fila_base+1, column=col).fill = fill_gri

    for idx, txt in enumerate(["Parámetro", "Actual (ficha)", "Requerido"]):
        ce = ws.cell(row=fila_base+2, column=9+idx, value=txt)
        ce.fill, ce.font, ce.border = fill_cla, f_sub, borde

    filas_der = [
        (f"Mín{eu}", round(f_act["lsl"], 2), round(f_nue["min_req"], 2), False),
        (f"Nominal{eu}", round(f_act["nominal"], 2), round(f_nue["nom_req"], 2), False),
        (f"Máx{eu}", round(f_act["usl"], 2), round(f_nue["max_req"], 2), False),
        (f"Tolerancia{eu}", round(f_act["tolerancia"], 2), round(f_nue["tol_req"], 2), False),
        ("Cpk resultante", round(cap["cpk"], 2), round(f_nue["cpk_resultante"], 2), True)
    ]

    for i, (p, va, vr, dest) in enumerate(filas_der):
        rd = fila_base + 3 + i
        cp, ca, cr = ws.cell(row=rd, column=9, value=p), ws.cell(row=rd, column=10, value=va), ws.cell(row=rd, column=11, value=vr)
        cp.font = ca.font = cr.font = f_bld if dest else f_nrm
        ca.number_format = cr.number_format = "0.00"
        ca.alignment = cr.alignment = Alignment(horizontal="right")
        cp.border = ca.border = cr.border = borde

    for col_l, anc in {"F": 31, "G": 14, "H": 3, "I": 21, "J": 15, "K": 15}.items():
        if anc > (ws.column_dimensions[col_l].width or 0):
            ws.column_dimensions[col_l].width = anc

def exportar_reporte_excel(ruta_excel, cpk_objetivo=1.0):
    ruta = Path(ruta_excel)
    datos_lote = preparar_datos_completos(ruta)
    if datos_lote is None: return
    reporte = analizar_lote_completo(datos_lote, cpk_objetivo=cpk_objetivo)
    if reporte is None: return
    wb = openpyxl.load_workbook(ruta)
    for h in wb.worksheets: h._images.clear()
    for nombre_var, res in reporte["estudios"].items():
        ws, fb = _buscar_destinos_variables(wb, nombre_var)
        _escribir_tablas_plantilla(ws, fb, nombre_var, res)
        if res["aplica"]:
            ws.add_image(_generar_grafico_capacidad(nombre_var, res, reporte["meta"]), f"I{fb + 9}")
            print(f" ✔ {nombre_var} -> Hoja '{ws.title}'")
    wb.save(ruta)
    print(f"\n¡Listo! Archivo actualizado en: {ruta}")

if __name__ == "__main__":
    op = input("1: Cpk 1.00 | 2: Cpk personalizado -> Elige: ").strip()
    meta_cpk = float(input("Cpk objetivo: ").replace(",", ".")) if op == "2" else 1.0
    exportar_reporte_excel(RUTA_EXCEL, cpk_objetivo=meta_cpk)
