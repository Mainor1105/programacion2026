"""PROYECTO · PARTE 2 — analisis_capacidad.py: estudio de capacidad de proceso
Se enlaza con datos.py para calcular:
  - Estadísticos descriptivos de cada variable
  - Índices de capacidad (Cp, Cpu, Cpl, Cpk), evaluación y PPM fuera de especificación
  - Nuevos parámetros requeridos de ficha técnica para un Cpk objetivo (ej. Cpk = 1)
  - Puntos de la curva normal y líneas de referencia listos para graficar en la Parte 3
"""
#limite año, nacimientos con max min defuncion max min y pregunta
import numpy as np
import pandas as pd
from scipy.stats import norm

# Enlace con la Parte 1
from datos import RUTA_EXCEL, preparar_datos_completos


def evaluar_capacidad(cpk):
    """Clasifica el proceso según el criterio estándar de Cpk (igual al archivo base)."""
    if cpk >= 1.33:
        return "Capaz"
    elif cpk >= 1.00:
        return "Marginal"
    else:
        return "No capaz"


def calcular_estudio_variable(muestras, ficha, cpk_objetivo=1.0):
    """Realiza el estudio completo de capacidad de proceso para una variable.
    Recibe:
      - muestras: Serie numérica limpia de pandas
      - ficha: dict con {'lsl', 'nominal', 'usl', 'unidad'}
      - cpk_objetivo: meta de capacidad (por defecto 1.0)
    Devuelve un diccionario estructurado listo para exportar a Excel y graficar.
    """
    lsl = ficha["lsl"]
    nominal = ficha["nominal"]
    usl = ficha["usl"]
    unidad = ficha["unidad"]
    tolerancia_actual = usl - lsl

    # 1. Estadísticos de la muestra
    n = int(len(muestras))
    media = float(muestras.mean())
    sigma = float(muestras.std(ddof=1))  # Desviación estándar muestral (como STDEV.S en Excel)
    min_medido = float(muestras.min())
    max_medido = float(muestras.max())
    rango_medido = max_medido - min_medido

    # 2. Índices de capacidad actual
    cp = tolerancia_actual / (6 * sigma)
    cpu = (usl - media) / (3 * sigma)
    cpl = (media - lsl) / (3 * sigma)
    cpk = min(cpu, cpl)
    evaluacion = evaluar_capacidad(cpk)

    # Porcentajes y PPM fuera de especificación (distribución normal)
    prob_menor_lsl = float(norm.cdf(lsl, loc=media, scale=sigma))
    prob_mayor_usl = float(1 - norm.cdf(usl, loc=media, scale=sigma))
    prob_total_fuera = prob_menor_lsl + prob_mayor_usl
    ppm_fuera = prob_total_fuera * 1_000_000

    # 3. Especificación requerida para Cpk objetivo (Nueva Ficha Técnica)
    # Para lograr Cpk = cpk_objetivo centrado en la media actual:
    # Mín_req = media - 3 * Cpk_obj * sigma | Máx_req = media + 3 * Cpk_obj * sigma
    semiancho_req = 3 * cpk_objetivo * sigma
    min_req = media - semiancho_req
    nom_req = media
    max_req = media + semiancho_req
    tol_req = max_req - min_req

    # 4. Datos para la gráfica de curva normal (100 puntos) y líneas de referencia
    x_min_graf = min(lsl, min_req, media - 4 * sigma) - 0.05 * tolerancia_actual
    x_max_graf = max(usl, max_req, media + 4 * sigma) + 0.05 * tolerancia_actual
    x_curva = np.linspace(x_min_graf, x_max_graf, 100)
    y_curva = norm.pdf(x_curva, loc=media, scale=sigma)
    altura_max_y = float(np.max(y_curva)) * 1.05

    lineas_referencia = {
        "LSL ficha": lsl,
        "USL ficha": usl,
        "Nominal ficha": nominal,
        "Mín req. Cpk": min_req,
        "Máx req. Cpk": max_req,
    }

    return {
        "unidad": unidad,
        "cpk_objetivo": cpk_objetivo,
        "ficha_actual": {
            "lsl": lsl,
            "nominal": nominal,
            "usl": usl,
            "tolerancia": tolerancia_actual,
        },
        "estadisticos": {
            "n": n,
            "media": media,
            "sigma": sigma,
            "min_medido": min_medido,
            "max_medido": max_medido,
            "rango": rango_medido,
        },
        "capacidad": {
            "cp": cp,
            "cpu": cpu,
            "cpl": cpl,
            "cpk": cpk,
            "evaluacion": evaluacion,
            "pct_menor_lsl": prob_menor_lsl,
            "pct_mayor_usl": prob_mayor_usl,
            "pct_total_fuera": prob_total_fuera,
            "ppm_fuera": ppm_fuera,
        },
        "nueva_ficha": {
            "min_req": min_req,
            "nom_req": nom_req,
            "max_req": max_req,
            "tol_req": tol_req,
            "cpk_resultante": cpk_objetivo,
        },
        "grafica": {
            "x": x_curva,
            "y": y_curva,
            "altura_y": altura_max_y,
            "lineas": lineas_referencia,
        },
    }


def analizar_lote_completo(paquete_datos, cpk_objetivo=1.0):
    """Recorre todas las variables extraídas por datos.py.
    Calcula el estudio para las que aplican y conserva el aviso para las que no.
    """
    if paquete_datos is None:
        return None

    resultados_estudio = {}

    for nombre, info in paquete_datos["variables"].items():
        if not info["aplica"]:
            resultados_estudio[nombre] = {
                "aplica": False,
                "motivo": info["motivo"],
            }
            continue

        estudio = calcular_estudio_variable(
            muestras=info["muestras"],
            ficha=info["ficha"],
            cpk_objetivo=cpk_objetivo,
        )
        estudio["aplica"] = True
        estudio["muestras"] = info["muestras"]
        resultados_estudio[nombre] = estudio

    return {
        "meta": paquete_datos["meta"],
        "estudios": resultados_estudio,
    }


if __name__ == "__main__":
    print("--- Probando el módulo analisis_capacidad.py ---")
    
    # 1. Llamamos a la Parte 1 (datos.py)
    datos_lote = preparar_datos_completos(RUTA_EXCEL)
    
    # 2. Ejecutamos la Parte 2 (analisis_capacidad.py)
    reporte = analizar_lote_completo(datos_lote, cpk_objetivo=1.0)

    if reporte is not None:
        print(f"\nProducto: {reporte['meta']['titulo']} | Lote: {reporte['meta']['lote']}\n")

        for nombre, res in reporte["estudios"].items():
            if not res["aplica"]:
                print(f"✘ {nombre.upper()}: {res['motivo']}\n")
                continue

            est = res["estadisticos"]
            cap = res["capacidad"]
            f_act = res["ficha_actual"]
            f_nue = res["nueva_ficha"]
            u = res["unidad"]

            print(f"✔ {nombre.upper()} (n = {est['n']} muestras)")
            print(f"  Media: {est['media']:.4f} {u} | σ: {est['sigma']:.4f} {u}")
            print(f"  Cp: {cap['cp']:.3f} | Cpk: {cap['cpk']:.3f} ({cap['evaluacion']}) | PPM fuera: {cap['ppm_fuera']:.1f}")
            print(f"  Actual (Ficha)  -> Mín: {f_act['lsl']:.3f} | Nom: {f_act['nominal']:.3f} | Máx: {f_act['usl']:.3f} | Tol: {f_act['tolerancia']:.3f} {u}")
            print(f"  Nuevas (Cpk {res['cpk_objetivo']:.0f})  -> Mín: {f_nue['min_req']:.3f} | Nom: {f_nue['nom_req']:.3f} | Máx: {f_nue['max_req']:.3f} | Tol: {f_nue['tol_req']:.3f} {u}\n")
