"""FILTRO 5 · RETO — Preguntas sobre la población
Cargue el CSV en datos y cree:

  columna "Razon"   nacimientos divididos entre defunciones
  pocos             filas con Razon menor que 2, solo columnas "Año" y "Razon"
  top5              los 5 años con MÁS nacimientos, solo "Año" y "Nacimientos",
                    del mayor al menor
  anio_menor_saldo  el año donde (nacimientos - defunciones) fue más pequeño

Pista para el último: investigue idxmin.
RESULTADO ESPERADO: pocos tiene 4 filas.

CÓMO ENCONTRAR EL CSV (está en la misma carpeta que este archivo)
    from pathlib import Path
    RUTA = Path(__file__).parent / "nacimientos_defunciones.csv"

Compruebe: python verificar.py r5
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

datos["Razon"] = datos["Nacimientos"] / datos["Defunciones"]

pocos = datos.loc[datos["Razon"] < 2, ["Año", "Razon"]]

top5 = (
    datos.sort_values("Nacimientos", ascending=False)
    .loc[:, ["Año", "Nacimientos"]]
    .head(5)
)

saldo = datos["Nacimientos"] - datos["Defunciones"]
anio_menor_saldo = int(datos.loc[saldo.idxmin(), "Año"])

print(datos)
print(pocos)
print(top5)
print(anio_menor_saldo)