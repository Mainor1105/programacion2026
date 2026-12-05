"""FILTRO 2 · RETO — Las defunciones
Cargue el CSV en datos y cree:

  tabla_defunciones      tabla con las columnas "Año" y "Defunciones"
  total_defunciones      suma de todas las defunciones
  promedio_defunciones   promedio
  max_defunciones        valor más alto
  min_defunciones        valor más bajo

Muestre los resultados con un mensaje claro para cada uno.

CÓMO ENCONTRAR EL CSV (está en la misma carpeta que este archivo)
    from pathlib import Path
    RUTA = Path(__file__).parent / "nacimientos_defunciones.csv"

Compruebe: python verificar.py r2
"""

# Escriba TODO su código debajo de esta línea

import pandas as pd

from pathlib import Path

ruta = Path(__file__).parent / "nacimientos_defunciones.csv"
datos = pd.read_csv(ruta)

tabla_defunciones = datos[["Año", "Defunciones"]]

total_defunciones = tabla_defunciones["Defunciones"].sum()
promedio_defunciones = tabla_defunciones["Defunciones"].mean()
max_defunciones = tabla_defunciones["Defunciones"].max()
min_defunciones = tabla_defunciones["Defunciones"].min()

print(f"Total de defunciones:{total_defunciones}")
print(f"Promedio de defunciones:{promedio_defunciones}")
print(f"Valor mas alto de defusiones:{max_defunciones}")
print(f"Valor mas bajo de defusiones:{min_defunciones}")