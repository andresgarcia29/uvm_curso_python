import sqlite3
from pathlib import Path

import pandas as pd

BASE_DE_DATOS = Path(__file__).with_name("radar.db")
CONSULTA = """
    SELECT pr.product_id, p.name AS producto, pr.price_mxn, pr.price_usd,
           pr.modified_at
    FROM price pr
    JOIN product p ON p.id = pr.product_id
"""


def seccion(titulo: str) -> None:
    print(f"\n{'=' * 72}\n{titulo}\n{'=' * 72}")


def mas_caro(precios: pd.DataFrame) -> str:
    # Se agrupa por id porque hay nombres de producto repetidos.
    promedio = precios.groupby(["product_id", "producto"])["price_mxn"].mean()
    product_id, producto = promedio.idxmax()
    return f"{producto} (id {product_id}): ${promedio.max():,.2f} MXN"


def main() -> None:
    conexion = sqlite3.connect(BASE_DE_DATOS.as_uri() + "?mode=ro", uri=True)
    precios = pd.read_sql_query(
        CONSULTA, conexion, parse_dates=["modified_at"]
    )
    conexion.close()

    seccion("Primeras filas (head)")
    print(precios.head())

    seccion("Estadísticas (describe)")
    print(precios.describe())

    seccion("Estructura (info)")
    precios.info()

    # La base no tiene ventas, solo precios: "se vendió más" se responde
    # como el producto con el precio promedio más alto.
    seccion("1. Producto más caro en diciembre (promedio de todos los años)")
    print(mas_caro(precios[precios["modified_at"].dt.month == 12]))

    seccion("2. Producto más caro en 2023 (promedio del año)")
    print(mas_caro(precios[precios["modified_at"].dt.year == 2023]))

    seccion("3. Año con menor aumento del precio promedio")
    promedio_anual = precios.groupby(precios["modified_at"].dt.year)[
        "price_mxn"
    ].mean()
    aumento = (promedio_anual.pct_change().dropna() * 100).round(2)
    print(aumento.rename_axis("año").rename("aumento_%").to_string())
    print(f"\nMenor aumento: {aumento.idxmin()} con {aumento.min()}%")


if __name__ == "__main__":
    main()
