"""PROYECTO · PARTE 1 — datos.py: lector dinámico de plantillas dimensionales
Detecta automáticamente cualquier variable presente en el encabezado de la tabla,
extrae su ficha técnica (Min, Nom, Max, unidad) y agrupa sus columnas de datos.
Si una variable no aplica o no tiene ficha técnica, lo indica sin detener el programa.
"""

from pathlib import Path

import pandas as pd

RUTA_EXCEL = Path(r"C:\Users\wilme\Documents\GitHub\programacion2026\Proyecto final analisis de capacidad de proceso\Estudio y analisis dimensional, Envase 402 PP (1).xlsx")
#RUTA_EXCEL = Path(__file__).parent / "Estudio y analisis dimensional, Envase 402 PP.xslx"

# Lista opcional de variables esperadas si deseas verificar si alguna falta
VARIABLES_ESPERADAS = [
    "Altura total",
    "Diámetro superior externo",
    "Diámetro inferior externo",
    "Peso",
    "Espesor de pared",
]


def cargar_hoja_mediciones(ruta, nombre_hoja=0):
    """Lee la hoja principal del Excel y devuelve el DataFrame crudo."""
    try:
        return pd.read_excel(ruta, sheet_name=nombre_hoja, header=None)
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{ruta}'.")
        return None
    except ValueError as e:
        print(f"Error al leer la hoja de Excel: {e}")
        return None


def extraer_metadatos(df):
    """Extrae el nombre del producto y el número de lote desde las primeras filas."""
    titulo = str(df.iloc[1, 0]).strip() if pd.notna(df.iloc[1, 0]) else "Sin título"
    lote = ""
    for r in range(min(5, len(df))):
        celda = str(df.iloc[r, 0]) if pd.notna(df.iloc[r, 0]) else ""
        if "Lote:" in celda:
            lote = celda.replace("Lote:", "").strip()
            break
    return {"titulo": titulo, "lote": lote}


def _encontrar_fila_encabezado(df):
    """Busca dinámicamente en qué fila está 'Muestra #'."""
    for r in range(min(15, len(df))):
        if pd.notna(df.iloc[r, 0]) and "Muestra" in str(df.iloc[r, 0]):
            return r
    raise ValueError("No se encontró la fila de encabezado 'Muestra #' en la hoja.")


def _buscar_ficha_en_bloque(df, fila_inicio_ficha, fila_encabezado, col_inicio, col_fin):
    """Busca los valores numéricos de Min, Nom, Max y su unidad dentro del rango
    de columnas de una variable específica. Si no existen, devuelve None.
    """
    valores = {"lsl": None, "nominal": None, "usl": None, "unidad": ""}

    for r in range(fila_inicio_ficha, fila_encabezado):
        etiqueta_fila = ""
        for c in range(col_inicio, col_fin):
            val = df.iloc[r, c]
            if pd.isna(val):
                continue
            texto = str(val).strip()

            # Identificar si la celda indica Min, Nom o Max
            texto_low = texto.lower()
            if "min" in texto_low:
                etiqueta_fila = "lsl"
            elif "nom" in texto_low:
                etiqueta_fila = "nominal"
            elif "max" in texto_low:
                etiqueta_fila = "usl"
            else:
                # Intentar leer el número
                num = pd.to_numeric(texto.replace(",", "."), errors="coerce")
                if pd.notna(num) and etiqueta_fila:
                    valores[etiqueta_fila] = float(num)
                    # Buscar unidad en la celda siguiente si existe
                    if c + 1 < col_fin and pd.notna(df.iloc[r, c + 1]):
                        posible_uni = str(df.iloc[r, c + 1]).strip()
                        if pd.isna(pd.to_numeric(posible_uni, errors="coerce")):
                            valores["unidad"] = posible_uni

    # Validar si la ficha técnica está completa
    if None in (valores["lsl"], valores["nominal"], valores["usl"]):
        return None
    return valores


def descubrir_estructura_y_datos(df):
    """Escanea los encabezados de variables, descubre sus rangos de columnas,
    extrae su ficha técnica y apila sus muestras.
    """
    fila_enc = _encontrar_fila_encabezado(df)
    num_cols = df.shape[1]

        # 1. Detectar columnas donde inicia cada variable en la fila de 'Muestra #'
    inicios_variables = []
    espesor_ya_agregado = False

    for c in range(1, num_cols):
        celda = df.iloc[fila_enc, c]
        if pd.notna(celda) and str(celda).strip() != "":
            nombre_var = str(celda).strip()

            if nombre_var.lower() in ("superior", "centro", "inferior"):
                if espesor_ya_agregado:
                    continue
                encontrado = None
                for r_up in range(0, fila_enc):
                    for c_izq in range(max(1, c - 3), c + 1):
                        celda_up = df.iloc[r_up, c_izq]
                        if pd.notna(celda_up) and "espesor" in str(celda_up).lower():
                            encontrado = str(celda_up).strip()
                            break
                    if encontrado:
                        break
                nombre_var = encontrado if encontrado else "Espesor de pared"
                espesor_ya_agregado = True

            inicios_variables.append((c, nombre_var))


    # 2. Definir el rango de columnas [col_inicio, col_fin) para cada variable detectada
    bloques = []
    for i, (col_ini, nombre) in enumerate(inicios_variables):
        if i + 1 < len(inicios_variables):
            col_fin = inicios_variables[i + 1][0]
        else:
            # Para la última variable, avanzar hasta que terminen las columnas con datos en las muestras
            col_fin = col_ini + 1
            while col_fin < num_cols and df.iloc[fila_enc + 1 : fila_enc + 6, col_fin].notna().any():
                col_fin += 1
        bloques.append((nombre, col_ini, col_fin))

    # 3. Extraer filas válidas de muestras (donde columna 0 sea número)
    bloque_muestras = df.iloc[fila_enc + 1 :].copy()
    num_muestra = pd.to_numeric(bloque_muestras.iloc[:, 0], errors="coerce")
    filas_validas = bloque_muestras[num_muestra.notna()]

    # Detenerse en la primera serie de muestras si hay tablas repetidas abajo
    # (Detecta cuando el número de muestra vuelve a empezar en 1)
    indices_muestra = num_muestra[num_muestra.notna()].tolist()
    corte = len(indices_muestra)
    for idx in range(1, len(indices_muestra)):
        if indices_muestra[idx] <= indices_muestra[idx - 1]:
            corte = idx
            break
    filas_validas = filas_validas.iloc[:corte]

    # 4. Construir diccionario final de resultados
    resultados = {}
    for nombre, col_ini, col_fin in bloques:
        ficha = _buscar_ficha_en_bloque(df, 2, fila_enc, col_ini, col_fin)
        serie = (
            filas_validas.iloc[:, col_ini:col_fin]
            .stack(future_stack=True)
            .apply(pd.to_numeric, errors="coerce")
            .dropna()
            .reset_index(drop=True)
        )

        if ficha is None or serie.empty:
            resultados[nombre] = {
                "aplica": False,
                "motivo": "No aplica para la ficha técnica o sin datos válidos",
                "ficha": None,
                "muestras": serie,
            }
        else:
            resultados[nombre] = {
                "aplica": True,
                "motivo": "OK",
                "ficha": ficha,
                "muestras": serie,
            }

    # 5. Verificar si alguna de las variables estándar no vino en este archivo
    nombres_detectados_low = {k.lower() for k in resultados}
    for var_esp in VARIABLES_ESPERADAS:
        if var_esp.lower() not in nombres_detectados_low:
            resultados[var_esp] = {
                "aplica": False,
                "motivo": "Variable no presente en este archivo (No aplica para la ficha técnica)",
                "ficha": None,
                "muestras": pd.Series(dtype=float),
            }

    return resultados


def preparar_datos_completos(ruta, nombre_hoja=0):
    """Punto de entrada único para enlazar con el módulo de cálculos y gráficos."""
    df = cargar_hoja_mediciones(ruta, nombre_hoja)
    if df is None:
        return None

    return {
        "meta": extraer_metadatos(df),
        "variables": descubrir_estructura_y_datos(df),
    }


if __name__ == "__main__":
    print("--- Probando el módulo datos.py (100% Dinámico) ---")
    paquete = preparar_datos_completos(RUTA_EXCEL)

    if paquete is not None:
        print(f"\nProducto: {paquete['meta']['titulo']}")
        print(f"Lote:     {paquete['meta']['lote']}\n")

        for nombre, info in paquete["variables"].items():
            if info["aplica"]:
                spec = info["ficha"]
                n = len(info["muestras"])
                print(
                    f"✔ {nombre:<26} | n = {n:<3} | "
                    f"Mín: {spec['lsl']} | Nom: {spec['nominal']} | "
                    f"Máx: {spec['usl']} {spec['unidad']}"
                )
            else:
                print(f"✘ {nombre:<26} | {info['motivo']}")
