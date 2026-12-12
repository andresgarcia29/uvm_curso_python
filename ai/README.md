# Big Data y Machine Learning desde cero

Clase básica usando las 117 laptops de `radar.db` (las que scrapeamos con `tienda.py`).

**Goal:** entrenar tu primer modelo que predice el precio de una laptop, y saber cuándo los datos son "Big".

## Preparar

Todo se corre **desde la raíz del proyecto**, no desde dentro de `ai/`.

Mac / Linux:

```bash
source .venv/bin/activate
pip install -r ai/requirements.txt
```

Windows (PowerShell):

```powershell
.venv\Scripts\activate
pip install -r ai\requirements.txt
```

> `scipy<1.15` solo se fija en Mac con Python 3.10: ahí la 1.15 no carga y rompe scikit-learn. En Windows y en Python 3.11+ se instala la versión más nueva.
>
> Si `pip install` falla, no se instala **nada** (por eso luego sale `No module named 'pyarrow'`). Arregla el error y vuelve a correrlo.

## Los 4 pasos

| # | Archivo | Qué hace | Qué aprendes |
|---|---------|----------|--------------|
| 1 | `big_data.py` | Genera 3,000,000 de filas y las procesa de 3 formas | Big Data = no cabe en RAM → pedazos o Parquet |
| 2 | `features.py` | Saca RAM, pantalla, SSD, GPU y procesador de la descripción con regex | El modelo solo entiende números |
| 3 | `modelo_precio.py` | Regresión lineal que predice el precio en USD | Train/test, error promedio, qué pesa cada spec |
| 4 | `grupos.py` | KMeans agrupa las laptops en 3 grupos y guarda `grupos.png` | Aprendizaje no supervisado |

```bash
python ai/big_data.py
python ai/features.py
python ai/modelo_precio.py
python ai/grupos.py
```

> Si ves `can't open file '...\ai\ai\big_data.py'`, estás dentro de `ai/`: regresa con `cd ..`.
> La primera vez `big_data.py` tarda unos segundos sin imprimir nada porque está generando los 3 millones de filas.

## Resultados esperados

- **Big Data:** todo de golpe usa 273 MB de RAM, por pedazos 46 MB. Parquet pesa 28 MB contra 80 MB del CSV.
- **Modelo:** error promedio de unos $197 USD sobre un precio promedio de $896.
- **Grupos:** básicas (~$457), ultraligeras (~$1,206) y gamer (~$1,124).

## Diapositivas

Abre `ai/clase.html` en el navegador. Avanzas con las flechas, la barra espaciadora o un clic.

## Reto

Agrega una feature nueva en `features.py` (tamaño de disco, marca, sistema operativo…) y revisa si baja el error de `modelo_precio.py`.

## Notas

- `big_data.py` crea `ventas_grandes.csv` y `ventas_grandes.parquet` la primera vez. Están en `.gitignore`; si los borras, se vuelven a generar.
- Los precios por mes de `radar.db` los generamos nosotros. Por eso el modelo usa el precio del primer mes, que es el precio real de la tienda.
