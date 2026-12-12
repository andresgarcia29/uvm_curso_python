import re
import sqlite3
from pathlib import Path

import pandas as pd

BASE_DE_DATOS = Path(__file__).parent.parent / "radar.db"
CONSULTA = """
    SELECT p.name AS producto, p.description AS descripcion,
           pr.price_usd AS precio_usd
    FROM product p
    JOIN price pr ON pr.product_id = p.id
    WHERE pr.modified_at = (SELECT MIN(modified_at) FROM price)
"""
NIVEL_PROCESADOR = {"i7": 3, "i5": 2, "i3": 1}


def buscar_numero(patron: str, texto: str) -> float:
    encontrado = re.search(patron, texto)
    return float(encontrado.group(1)) if encontrado else None


def nivel_procesador(texto: str) -> int:
    for nombre, nivel in NIVEL_PROCESADOR.items():
        if nombre in texto:
            return nivel
    return 0


def extraer_specs(descripcion: str) -> dict:
    return {
        "ram_gb": buscar_numero(r"(\d+)GB", descripcion),
        "pantalla": buscar_numero(r'(\d+(?:\.\d)?)"', descripcion),
        "ssd": int("SSD" in descripcion),
        "gpu": int(bool(re.search(r"GTX|GeForce|Radeon|Quadro", descripcion))),
        "procesador": nivel_procesador(descripcion),
    }


def cargar_laptops() -> pd.DataFrame:
    with sqlite3.connect(BASE_DE_DATOS.as_uri() + "?mode=ro", uri=True) as conexion:
        laptops = pd.read_sql_query(CONSULTA, conexion)
    specs = pd.DataFrame(laptops["descripcion"].map(extraer_specs).tolist())
    return pd.concat([laptops, specs], axis=1).dropna()


if __name__ == "__main__":
    ejemplo = 'Dell Latitude 5480, 14" FHD, Core i7-7600U, 8GB, 1TB, GeForce GT930MX'
    assert extraer_specs(ejemplo) == {
        "ram_gb": 8, "pantalla": 14, "ssd": 0, "gpu": 1, "procesador": 3,
    }

    laptops = cargar_laptops()
    print(laptops.drop(columns="descripcion").head(10).to_string())
    print(f"\n{len(laptops)} laptops con specs completas")
