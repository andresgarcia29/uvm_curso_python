import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow  # noqa: F401  (cargarlo antes de cronometrar)

CARPETA = Path(__file__).parent
ARCHIVO_CSV = CARPETA / "ventas_grandes.csv"
ARCHIVO_PARQUET = CARPETA / "ventas_grandes.parquet"
FILAS = 3_000_000
PEDAZO = 500_000


def generar_datos() -> None:
    azar = np.random.default_rng(42)
    ventas = pd.DataFrame({
        "tienda_id": azar.integers(1, 500, FILAS),
        "product_id": azar.integers(0, 117, FILAS),
        "fecha": pd.Timestamp("2021-01-01")
        + pd.to_timedelta(azar.integers(0, 2190, FILAS), unit="D"),
        "price_mxn": azar.normal(15_000, 4_000, FILAS).round(2),
    })
    ventas.to_csv(ARCHIVO_CSV, index=False)
    ventas.to_parquet(ARCHIVO_PARQUET)


def megas(bytes_: int) -> str:
    return f"{bytes_ / 1_000_000:,.0f} MB"


def cronometrar(titulo: str, funcion):
    inicio = time.perf_counter()
    resultado = funcion()
    print(f"{titulo:<28} {time.perf_counter() - inicio:6.2f} s")
    return resultado


def todo_de_golpe() -> pd.Series:
    ventas = pd.read_csv(ARCHIVO_CSV)
    return ventas.groupby("product_id")["price_mxn"].mean()


def memoria(datos: pd.DataFrame) -> str:
    return megas(datos.memory_usage(deep=True).sum())


def por_pedazos() -> pd.Series:
    sumas, conteos = 0, 0
    for pedazo in pd.read_csv(ARCHIVO_CSV, chunksize=PEDAZO):
        grupo = pedazo.groupby("product_id")["price_mxn"]
        sumas = grupo.sum().add(sumas, fill_value=0)
        conteos = grupo.count().add(conteos, fill_value=0)
    return sumas / conteos


def con_parquet() -> pd.Series:
    ventas = pd.read_parquet(ARCHIVO_PARQUET, columns=["product_id", "price_mxn"])
    return ventas.groupby("product_id")["price_mxn"].mean()


if __name__ == "__main__":
    if not ARCHIVO_PARQUET.exists():
        cronometrar(f"Generar {FILAS:,} filas", generar_datos)

    print(f"\nTamaño CSV:     {megas(ARCHIVO_CSV.stat().st_size)}")
    print(f"Tamaño Parquet: {megas(ARCHIVO_PARQUET.stat().st_size)}")
    print(f"RAM con todo de golpe:  {memoria(pd.read_csv(ARCHIVO_CSV))}")
    print(f"RAM con un pedazo:      {memoria(pd.read_csv(ARCHIVO_CSV, nrows=PEDAZO))}\n")

    golpe = cronometrar("1. Todo de golpe (CSV)", todo_de_golpe)
    pedazos = cronometrar(f"2. Por pedazos de {PEDAZO:,}", por_pedazos)
    parquet = cronometrar("3. Parquet, 2 columnas", con_parquet)

    assert np.allclose(golpe, pedazos) and np.allclose(golpe, parquet)
    print("\nLas 3 formas dan el mismo promedio por producto ✔")
    print(golpe.head().round(2).to_string())
