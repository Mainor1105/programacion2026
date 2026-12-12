"""PROYECTO · PARTE 2 — analisis.py: responder preguntas
Cada función RECIBE la tabla por parámetro y DEVUELVE su respuesta con return.
Dentro de las funciones: no use print ni input, y no lea el CSV.
La tabla que reciben ya trae la columna "Saldo".

FUNCIÓN GUIADA
  1. filtrar_periodo(datos, inicio, fin)
       Devuelva solo las filas cuyo Año esté entre inicio y fin, ambos incluidos.

RETOS
  2. anios_saldo_menor(datos, limite)
       Devuelva las filas con Saldo menor que limite, mostrando solo las columnas
       "Año" y "Saldo".

  3. resumen(datos)
       Devuelva un diccionario con estas claves exactas:
         "anios"                → cantidad de registros
         "total_nacimientos"    → suma de los nacimientos
         "total_defunciones"    → suma de las defunciones
         "promedio_nacimientos" → promedio de los nacimientos

  4. anio_mayor(datos, columna)
       Busque la fila con el valor más alto en esa columna y devuelva una tupla
       (año, valor). Los dos deben ser números enteros.

  5. mi_pregunta(datos)                      ← LA INVENTA USTED
       Invente UNA pregunta propia sobre estos datos y respóndala con código.
       - Escriba la pregunta, en una oración, como docstring de la función.
       - Devuelva algo (tabla, número, diccionario o tupla); no use print.
       - No modifique la tabla recibida.
       - Debe funcionar con cualquier tabla de este formato.
       - No puede repetir una función que ya existe en el proyecto.

PRUEBAS
  6. Al final, dentro de  if __name__ == "__main__":
       - Pida la tabla a datos.py (importe preparar_datos). Si es None, no siga.
       - Llame a cada función y muestre lo que devuelve.

Ejecute:  python proyecto/analisis.py
Compruebe: python verificar.py analisis

© 2026 Prof. Andrés Mena Abarca · TD10 Programación · Material de uso educativo.
"""

# Escriba TODO su código debajo de esta línea
import pandas as pd


def filtrar_periodo(datos, inicio, fin):
    """Devuelva solo las filas cuyo Año esté entre inicio y fin, ambos incluidos."""
    filtro = (datos["Año"] >= inicio) & (datos["Año"] <= fin)
    return datos.loc[filtro].copy()


def anios_saldo_menor(datos, limite):
    """Devuelva las filas con Saldo menor que limite, mostrando solo las columnas Año y Saldo."""
    filtro = datos["Saldo"] < limite
    return datos.loc[filtro, ["Año", "Saldo"]].copy()


def resumen(datos):
    """Devuelva un diccionario con las métricas generales de la tabla."""
    return {
        "anios": int(len(datos)),
        "total_nacimientos": int(datos["Nacimientos"].sum()),
        "total_defunciones": int(datos["Defunciones"].sum()),
        "promedio_nacimientos": float(datos["Nacimientos"].mean()),
    }


def anio_mayor(datos, columna):
    """Busque la fila con el valor más alto en esa columna y devuelva una tupla (año, valor)."""
    idx_max = datos[columna].idxmax()
    fila = datos.loc[idx_max]
    return (int(fila["Año"]), int(fila[columna]))


def mi_pregunta(datos):
    """¿Cuál fue el año con menos nacimientos y cuál fue el año con menos defunciones?"""
    idx_min_nac = datos["Nacimientos"].idxmin()
    idx_min_def = datos["Defunciones"].idxmin()

    return {
        "menos_nacimientos": (
            int(datos.loc[idx_min_nac, "Año"]),
            int(datos.loc[idx_min_nac, "Nacimientos"]),
        ),
        "menos_defunciones": (
            int(datos.loc[idx_min_def, "Año"]),
            int(datos.loc[idx_min_def, "Defunciones"]),
        ),
    }


if __name__ == "__main__":
    from datos import preparar_datos

    df = preparar_datos()
    if df is not None:
        print("\n" + "=" * 48)
        print("1. PERIODO FILTRADO (2015 - 2020)")
        print("=" * 48)
        print(filtrar_periodo(df, 2015, 2020).to_string(index=False))

        print("\n" + "=" * 48)
        print("2. AÑOS CON SALDO MENOR A 0")
        print("=" * 48)
        saldo_menor = anios_saldo_menor(df, 0)
        if saldo_menor.empty:
            print("No hay años registrados con saldo menor a 0.")
        else:
            print(saldo_menor.to_string(index=False))

        print("\n" + "=" * 48)
        print("3. RESUMEN GENERAL")
        print("=" * 48)
        datos_resumen = resumen(df)
        etiquetas = {
            "anios": "Cantidad de años",
            "total_nacimientos": "Total de nacimientos",
            "total_defunciones": "Total de defunciones",
            "promedio_nacimientos": "Promedio de nacimientos",
        }
        for clave, valor in datos_resumen.items():
            nombre_bonito = etiquetas.get(clave, clave)
            if isinstance(valor, float):
                print(f"• {nombre_bonito:<24}: {valor:,.2f}")
            else:
                print(f"• {nombre_bonito:<24}: {valor:,}")

        print("\n" + "=" * 48)
        print("4. RÉCORDS HISTÓRICOS (AÑO Y CANTIDAD)")
        print("=" * 48)
        anio_nac, cant_nac = anio_mayor(df, "Nacimientos")
        anio_def, cant_def = anio_mayor(df, "Defunciones")
        print(f"• Mayor cantidad de nacimientos: {anio_nac} ({cant_nac:,})")
        print(f"• Mayor cantidad de defunciones: {anio_def} ({cant_def:,})")

        print("\n" + "=" * 48)
        print("5. MI PREGUNTA")
        print("=" * 48)
        print(f"Pregunta: {mi_pregunta.__doc__}")
        minimos = mi_pregunta(df)
        a_min_nac, c_min_nac = minimos["menos_nacimientos"]
        a_min_def, c_min_def = minimos["menos_defunciones"]
        print(f"• Menor cantidad de nacimientos: {a_min_nac} ({c_min_nac:,})")
        print(f"• Menor cantidad de defunciones: {a_min_def} ({c_min_def:,})")
        print("=" * 48)

