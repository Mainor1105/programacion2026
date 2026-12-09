"""FILTRO 2 · GUIADO — Columnas y cálculos

PASOS
  1. Importe pandas y cargue el CSV en datos.
  2. Guarde la columna "Nacimientos" en nacimientos (un par de corchetes: una columna).
  3. Guarde en tabla las columnas "Año" y "Nacimientos" (doble corchete: una tabla).
  4. Guarde en promedio_nacimientos el promedio de nacimientos.
  5. Guarde en max_nacimientos el valor más alto.
  6. Muestre tabla.head(), el promedio con 2 decimales y el máximo.

CÓMO ENCONTRAR EL CSV (está en la misma carpeta que este archivo)
    from pathlib import Path
    RUTA = Path(__file__).parent / "nacimientos_defunciones.csv"

Compruebe: python verificar.py g2
"""

# Escriba TODO su código debajo de esta línea
import pandas as pd

from pathlib import Path

ruta = Path(__file__).parent / "nacimientos_defunciones.csv"
datos = pd.read_csv(ruta)

nacimientos = datos["Nacimientos"]
promedio_nacimientos = nacimientos.mean()
max_nacimientos = nacimientos.max()
filtro = ["Año", "Nacimientos"]

tabla = (datos[filtro])

print ("Tabla filtrada:\n", tabla.head())
print (f"Promedio de nacimientos: {promedio_nacimientos:.2f}")
print (f"Cantidad maxima nacimientos: {max_nacimientos}")



