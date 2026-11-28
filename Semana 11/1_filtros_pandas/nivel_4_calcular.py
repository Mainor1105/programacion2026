"""NIVEL 4 — Calcular sobre una columna

SE PIDE
    Calcule el promedio de la columna examen y, usted solo, el de la columna tarea.

RESULTADO ESPERADO (con notas.csv)
    Examen: 68.67   (aprox.)      Tarea: 69.93   (aprox.)

NIVEL 4 · HUECOS Y UN PASO SOLO. En el 1 hay dos huecos: qué columna se toma (nivel 2) y qué
cálculo se hace (el promedio de una columna se llama mean). El 2 lo escribe usted.
Ejecute desde la carpeta material_estudiante:  python 1_filtros_pandas/nivel_4_calcular.py
"""
from pathlib import Path
import pandas as pd

ARCHIVO_CSV=Path(__file__).with_name("notas.csv")

notas = pd.read_csv(ARCHIVO_CSV)

# 1. Promedio de la columna examen (complete los dos huecos)
promedio_examen = notas["examen"].mean()


# 2. Ahora usted solo: promedio de la columna tarea
promedio_tarea = notas["tarea"].mean()  # reemplace el 0 por su código
proyecto_mas_alto = notas["proyecto"].mean()

# 3. Mire los resultados (estas líneas ya están listas)
print("Examen:", round(promedio_examen, 2))
print("Tarea:", round(promedio_tarea, 2))
print("Proyecto con nota mas alta", round(proyecto_mas_alto, 2))
