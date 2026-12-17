"""PROYECTO · PARTE 4 (GUIADA) — app.py: el menú que une todo
Este es el ÚNICO archivo que conversa con la persona: usa input, muestra resultados
y abre las ventanas de los gráficos. No hace cálculos ni filtros propios: los pide.

PASOS
  1. Importe lo necesario de datos (preparar_datos), de analisis y de graficos,
     y pyplot de matplotlib con el alias plt.

  2. Las imágenes se guardan en la carpeta del proyecto: arme cada nombre con la
     carpeta de ESTE archivo (use __file__ y .parent).

  3. Función main()
       a. Pida la tabla con preparar_datos. Si es None, termine.
       b. Repita este menú hasta que elijan 0:
            1. Resumen general
            2. Ver un periodo                   (pide año inicial y final)
            3. Años con saldo menor que un límite
            4. Año con menos y año con mas nacimientos y año con menos defunciones y años con mas defuncione
            5. Mi pregunta                      (muestre la pregunta y su respuesta)
            6. Gráfico de tendencia             (guarda grafico.png y lo muestra)
            7. Gráfico de un periodo            (pide los años; guarda grafico_periodo.png)
            8. Barras del saldo de un periodo   (pide los años; guarda grafico_saldo.png)
            0. Salir
       c. Si escriben letras donde va un número, el programa no debe caerse:
          avise y vuelva al menú (try/except ValueError).
       d. Si la opción no existe, avise.

  4. Llame a main() dentro de  if __name__ == "__main__":

Ejecute:  python proyecto/app.py
Compruebe: python verificar.py app

© 2026 Prof. Andrés Mena Abarca · TD10 Programación · Material de uso educativo.
"""

# Escriba TODO su código debajo de esta línea
from pathlib import Path
from graficos import grafico_periodo 

CARPETA = Path(__file__).parent

import matplotlib.pyplot as plt
from datos import preparar_datos
from analisis import (
    resumen,
    filtrar_periodo,
    anios_saldo_menor,
    anio_mayor,
    mi_pregunta,
)

from graficos import graficar_tendencias

def main():
    df = preparar_datos()
    if df is None:
        input("NO puedo analizar, no se cargaron los datos... Enter para salir")
        return

    while True:
        print("\n---- SISTEMA DE ANÁLISIS DE NACIMIENTOS Y DEFUNCIONES ----")
        print("1 - Resumen general")
        print("2 - Ver un periodo")
        print("3 - Años con saldo menor que un límite")
        print("4 - Año con menos y más nacimientos, y menos y más defunciones")
        print("5 - Mi pregunta")
        print("6 - Gráfico de tendencia")
        print("7 - Gráfico de un periodo")
        print("0 - Salir")
        opcion = input("Ingrese una opción: ").strip()

        if opcion == "1":
            data = resumen(df)
            etiquetas = {
                "anios": "Cantidad de años",
                "total_nacimientos": "Total de nacimientos",
                "total_defunciones": "Total de defunciones",
                "promedio_nacimientos": "Promedio de nacimientos",
            }
            print("\n--- RESUMEN GENERAL ---")
            for indicador, valor in data.items():
                nombre = etiquetas.get(indicador, indicador)
                if isinstance(valor, float):
                    print(f"• {nombre:<24}: {valor:,.2f}")
                else:
                    print(f"• {nombre:<24}: {valor:,}")

        elif opcion == "2":
            try:
                inicio = int(input("Ingrese el año inicial: "))
                fin = int(input("Ingrese el año final: "))
            except ValueError:
                print("Por favor, ingrese un número válido para los años.")
                continue

            resultado = filtrar_periodo(df, inicio, fin)
            print(f"\n--- PERIODO {inicio} - {fin} ---")
            if resultado.empty:
                print("No hay datos registrados para ese periodo.")
            else:
                print(resultado.to_string(index=False))

        elif opcion == "3":
            try:
                limite = int(input("Ingrese el límite de saldo: "))
            except ValueError:
                print("Por favor, ingrese un número válido para el límite.")
                continue

            resultado = anios_saldo_menor(df, limite)
            print(f"\n--- AÑOS CON SALDO MENOR A {limite:,} ---")
            if resultado.empty:
                print(f"No hay años con saldo menor a {limite:,}.")
            else:
                print(resultado.to_string(index=False))

        elif opcion == "4":
            anio_mas_nac, val_mas_nac = anio_mayor(df, "Nacimientos")
            anio_mas_def, val_mas_def = anio_mayor(df, "Defunciones")

            minimos = mi_pregunta(df)
            anio_min_nac, val_min_nac = minimos["menos_nacimientos"]
            anio_min_def, val_min_def = minimos["menos_defunciones"]

            print("\n--- RÉCORDS DE NACIMIENTOS Y DEFUNCIONES ---")
            print(f"• Año con menos nacimientos: {anio_min_nac} ({val_min_nac:,})")
            print(f"• Año con más nacimientos:   {anio_mas_nac} ({val_mas_nac:,})")
            print(f"• Año con menos defunciones: {anio_min_def} ({val_min_def:,})")
            print(f"• Año con más defunciones:   {anio_mas_def} ({val_mas_def:,})")

        elif opcion == "5":
            print("\n--- MI PREGUNTA ---")
            print(f"Pregunta: {mi_pregunta.__doc__}")
            minimos = mi_pregunta(df)
            a_min_nac, c_min_nac = minimos["menos_nacimientos"]
            a_min_def, c_min_def = minimos["menos_defunciones"]
            print(f"• Año con menos nacimientos: {a_min_nac} ({c_min_nac:,})")
            print(f"• Año con menos defunciones: {a_min_def} ({c_min_def:,})")

        elif opcion == "6":
            graficar_tendencias(df)   
            plt.show()

        elif opcion == "7":
            try:
                inicio = int(input("Ingrese el año inicial: "))
                fin = int(input("Ingrese el año final: "))
            except ValueError:
                print("Por favor, ingrese un número válido para los años.")
                continue

            ruta_img = CARPETA / "grafico_periodo.png"
            grafico_periodo(df, inicio, fin, ruta_img)
            print(f"Gráfico guardado en: {ruta_img}")
            plt.show()

        elif opcion == "0":
            input("Saliendo del programa... Presione Enter para continuar")
            break

        else:
            print("Opción no válida. Por favor, elija una opción del 0 al 7.")


if __name__ == "__main__":
    main()
