"""FILTRO 1 · GUIADO — Cargar y mirar los datos
Escriba usted cada línea mientras el docente la explica.

PASOS
  1. Importe pandas con el alias pd.
  2. Cree RUTA (vea abajo) y lea ese archivo en la variable datos.
  3. Muestre las primeras 5 filas (head).
  4. Muestre las últimas 3 filas (tail).
  5. Muestre cuántas filas y columnas hay (shape).
  6. Muestre la lista de nombres de las columnas (columns).

CÓMO ENCONTRAR EL CSV (está en la misma carpeta que este archivo)
    from pathlib import Path
    RUTA = Path(__file__).parent / "nacimientos_defunciones.csv"

Ejecute:  python 1_guiados/f1_guiado.py
Compruebe: python verificar.py g1
"""

# Escriba TODO su código debajo de esta línea

import pandas as pd

from pathlib import Path

ruta = Path(__file__).parent / "nacimientos_defunciones.csv"
datos = pd.read_csv(ruta)
print("Primeras 5 filas:\n", datos.head()) #muestras primeras 5 filas
print("Ultimas 3 filas:\n", datos.tail(3)) #parimetrice el numero de filas 3
print("filas y columnas:", datos.shape) #muestras el numero de filas y columnas del dataframe
print("Nombres de las columnas:", list(datos.columns)) #muestras la lista de nombres