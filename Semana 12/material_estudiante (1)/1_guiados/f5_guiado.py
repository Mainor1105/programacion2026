"""FILTRO 5 · GUIADO — Columna nueva, elegir columnas y ordenar

PASOS
  1. Importe pandas y cargue el CSV en datos.
  2. Cree la columna "Saldo": nacimientos menos defunciones.
  3. saldo_bajo: con loc, filas con Saldo menor que 30000 y solo las columnas "Año" y "Saldo".
  4. ordenados: datos ordenados por "Saldo" de menor a mayor.
  5. Muestre saldo_bajo y las primeras 5 filas de ordenados.

CÓMO ENCONTRAR EL CSV (está en la misma carpeta que este archivo)
    from pathlib import Path
    RUTA = Path(__file__).parent / "nacimientos_defunciones.csv"

Compruebe: python verificar.py g5
"""

# Escriba TODO su código debajo de esta línea

import pandas as pd

from pathlib import Path

import numpy as np

def cargadatos (archivo = "nacimientos_defunciones.csv"):
  ruta = Path(__file__).parent / archivo
  df = pd.read_csv(ruta)
  
  return df

datos = cargadatos()
datos["Saldo"] = datos["Nacimientos"] - datos["Defunciones"]
print(datos.head())

#filtro de columnas con loc
filtro = datos["Saldo"] < 30000
columnas = ["Año", "Saldo"]
saldo_bajo = datos.loc[filtro, columnas]
ordenados = datos.sort_values("Saldo") #ascending=false ordena a la inversa

print ("Nacimientos menores a 30000: \n",saldo_bajo)
print ("Nacimientos de datos ordenados por saldo: \n", ordenados.head())

filtro = datos["Saldo"].idxmin()
anio_min = datos.loc[filtro]
print(f"El año con menor saldo es: {anio_min["Año"]} con un saldo de {anio_min["Saldo"]:,.0f}")

filtro = datos["Saldo"].idxmax()
anio_max = datos.loc[filtro]

print(f"El año con el saldo mas alto: {anio_max["Año"]} con un saldo de {anio_max["Saldo"]:,.0f}")

datos["cambio_anual"] = datos["Saldo"].diff()

condiciones = [
  datos["cambio_anual"] > 0,
  datos["cambio_anual"] < 0,
  datos["cambio_anual"] == 0
]
etiquetas = [
  "Crecimiento positivo",
  "Decrecimiento",
  "crecimiento nulo"
]
datos["indicador"] = np.select(condiciones, etiquetas, default = "Sin datos")
print(datos.head())