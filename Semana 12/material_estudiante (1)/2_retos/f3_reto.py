"""FILTRO 3 · RETO — Su propio año
Cargue el CSV en datos y cree:

  MI_ANIO              su año de nacimiento (número entre 1950 y 2024)
  desde_mi_anio        registros desde MI_ANIO en adelante (incluido)
  muchas_defunciones   registros con más de 25000 defunciones
  registro_mi_anio        el registro del año 2020

Muestre cada tabla y su cantidad de filas.
RESULTADO ESPERADO: muchas_defunciones tiene 5 filas.

CÓMO ENCONTRAR EL CSV (está en la misma carpeta que este archivo)
    from pathlib import Path
    RUTA = Path(__file__).parent / "nacimientos_defunciones.csv"

Compruebe: python verificar.py r3
"""

# Escriba TODO su código debajo de esta línea

import pandas as pd

from pathlib import Path

ruta = Path(__file__).parent / "nacimientos_defunciones.csv"
datos = pd.read_csv(ruta)

#int(input("ingresa el año de nacimiento entre 1950 y 2024"))"""
mi_anio = 2002   
filtro = datos["Año"] >= mi_anio
desde_mi_anio = datos[filtro]

filtro = datos["Defunciones"] >= 25000
muchas_defunciones = datos[filtro]

filtro = datos["Nacimientos"] == mi_anio
registro_mi_anio = datos[filtro]

print(f"Mi año de nacimiento:\n", mi_anio)
print(f"registros de 2002 en adelante:\n", desde_mi_anio)
print(f"registros con mas defunciones:\n", muchas_defunciones)
print(f"registro de nacimientos en mi año:\n", registro_mi_anio)