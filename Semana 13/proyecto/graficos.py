"""PROYECTO · PARTE 3 — graficos.py: mostrar las respuestas
Cada función RECIBE la tabla, DIBUJA, GUARDA la imagen en "archivo" y DEVUELVE los ejes
(lo que devuelve el método plot de la tabla).
Dentro de las funciones: no use input ni muestre la ventana; eso lo hace app.py.

ANTES DE EMPEZAR
  - Importe pyplot de matplotlib con el alias plt.
  - Importe filtrar_periodo desde analisis: no vuelva a escribir el filtro.

FUNCIÓN GUIADA
  1. graficar_tendencia(datos, archivo)
       - Dibuje un gráfico de LÍNEAS con "Nacimientos" y "Defunciones" según "Año".
       - Póngale título, rótulo al eje X y rótulo al eje Y.
       - Ajuste el diseño para que no se corten los rótulos.
       - Guarde la imagen en archivo y devuelva los ejes.

RETOS
  2. graficar_periodo(datos, inicio, fin, archivo)
       - Igual que el anterior, pero solo con los años entre inicio y fin.
       - Obtenga esos años con su función filtrar_periodo.
       - El título debe mostrar los dos años (por ejemplo, con una f-string).

  3. graficar_saldo(datos, inicio, fin, archivo)
       - Gráfico de BARRAS de la columna "Saldo", una barra por año del periodo.
       - Con título y rótulo en el eje Y. Sin leyenda.

PRUEBAS
  4. Al final, dentro de  if __name__ == "__main__":
       - Pida la tabla a datos.py (importe preparar_datos). Si es None, no siga.
       - Llame a las tres funciones y abra las imágenes que se guardaron.

Ejecute:  python proyecto/graficos.py
Compruebe: python verificar.py graficos

© 2026 Prof. Andrés Mena Abarca · TD10 Programación · Material de uso educativo.
"""

# Escriba TODO su código debajo de esta línea
import matplotlib.pyplot as plt

from analisis import filtrar_periodo


# Escriba TODO su código debajo de esta línea
def graficar_tendencias(df):
  serie_x = "Año"
  filtro = ["Nacimientos", "Defunciones"]  
  grafico = df.plot(x = serie_x, y = filtro,
                title = "Nacimientos y defunciones en Costa Rica",
                xlabel="Año", ylabel="Cantidad",
                figsize=(10, 6))
  return grafico


if __name__ == "__main__":
    from datos import preparar_datos
    df = preparar_datos()
    print("\nResumen:", graficar_tendencias(df))
    


def grafico_periodo(df, inicio, fin, ruta_salida):
    """Filtra un periodo, grafica nacimientos y defunciones y guarda la imagen."""
    datos_periodo = filtrar_periodo(df, inicio, fin)

    plt.figure(figsize=(10, 5))
    plt.plot(
        datos_periodo["Año"],
        datos_periodo["Nacimientos"],
        marker="o",
        label="Nacimientos",
    )
    plt.plot(
        datos_periodo["Año"],
        datos_periodo["Defunciones"],
        marker="s",
        label="Defunciones",
    )

    plt.title(f"Nacimientos y Defunciones ({inicio} - {fin})")
    plt.xlabel("Año")
    plt.ylabel("Cantidad")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()

    plt.savefig(ruta_salida)

