"""Investigación, Parte B — Reto

SE PIDE
    Complete resumen_grupo_b(df). Debe devolver una TUPLA (cantidad, promedio):
      - cantidad: estudiantes del grupo B con examen mayor o igual a 70
      - promedio: promedio del examen de TODO el grupo B, con 2 decimales
    Pista: filtre el grupo con df[df["grupo"] == "B"] y trabaje sobre ese resultado.

Ejecute desde la carpeta material_investigacion:  python reto.py
"""
from pathlib import Path
import pandas as pd


def resumen_grupo_b(df):
    """Devuelve (cantidad, promedio) del grupo B."""
    grupo_b = df[df["grupo"] == "B"]
    cantidad = int((grupo_b["examen"] >= 70).sum())
    promedio = (round(float(grupo_b["examen"].mean()),2) if len(grupo_b) > 0 else 0.0)
    return (cantidad, float(promedio))


if __name__ == "__main__":
    ruta_notas = Path(__file__).parent / "notas.csv"
    notas = pd.read_csv(ruta_notas)
    print("Resultado:", resumen_grupo_b(notas))
