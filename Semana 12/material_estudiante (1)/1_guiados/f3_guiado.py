"""FILTRO 3 · GUIADO — Filtrar con UNA condición

PASOS
  1. Importe pandas y cargue el CSV en datos.
  2. Muestre la condición datos["Año"] >= 2010 sola. Observe: salen True y False.
  3. Use esa condición dentro de datos[...] y guárdela en desde_2010.
  4. Guarde en muchos_nacimientos los años con más de 80000 nacimientos.
  5. Muestre ambas tablas y cuántas filas tiene cada una.

CÓMO ENCONTRAR EL CSV (está en la misma carpeta que este archivo)
    from pathlib import Path
    RUTA = Path(__file__).parent / "nacimientos_defunciones.csv"

Compruebe: python verificar.py g3
"""

# Escriba TODO su código debajo de esta línea
import pandas as pd

from pathlib import Path

ruta = Path(__file__).parent / "nacimientos_defunciones.csv"
datos = pd.read_csv(ruta)

filtro = datos["Año"] >= 2010 #crea un vector de true/false

desde_2010 = datos[filtro]
filtro = datos["Nacimientos"] > 8000
muchos_nacimientos = datos[filtro]

print("datos 2010 adelante:", desde_2010)
print("datos con 80000 nacimientos:", muchos_nacimientos)
