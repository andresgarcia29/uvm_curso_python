import csv
import random

from db import connection
from main import TipoDeCambio

MESES = [f"{anio}-{mes:02d}" for anio in range(2021, 2027) for mes in range(1, 13)]
INFLACION_MENSUAL = 0.003
VARIACION_MENSUAL = 0.015


def generar_precios(archivo_csv: str) -> list[tuple]:
    tipo_de_cambio = TipoDeCambio().promedio_mensual("2021-01-01", "2026-12-31")
    azar = random.Random(42)
    filas = []
    with open(archivo_csv, encoding="utf-8") as file:
        # product_id = número de fila del CSV, igual que en db.insert_products_to_product_table
        for product_id, linea in enumerate(csv.DictReader(file)):
            precio_mxn = float(linea["precio"].lstrip("$")) * tipo_de_cambio[MESES[0]]
            for mes in MESES:
                filas.append((
                    product_id,
                    round(precio_mxn, 2),
                    round(precio_mxn / tipo_de_cambio[mes], 2),
                    f"{mes}-01 00:00:00",
                ))
                precio_mxn *= 1 + azar.gauss(INFLACION_MENSUAL, VARIACION_MENSUAL)
    return filas


if __name__ == "__main__":
    if connection.execute("SELECT COUNT(*) FROM price").fetchone()[0]:
        raise SystemExit("La tabla price ya tiene datos; bórralos antes de volver a generarlos.")
    connection.executemany(
        "INSERT INTO price (product_id, price_mxn, price_usd, modified_at) VALUES (?, ?, ?, ?)",
        generar_precios("laptops.csv"),
    )
    connection.commit()
