from pathlib import Path

import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from features import cargar_laptops

COLUMNAS = ["precio_usd", "ram_gb", "pantalla", "ssd", "gpu", "procesador"]
GRAFICA = Path(__file__).with_name("grupos.png")

laptops = cargar_laptops()

# KMeans mide distancias: sin escalar, el precio (cientos) aplastaría a la RAM (unidades).
datos = StandardScaler().fit_transform(laptops[COLUMNAS])
laptops["grupo"] = KMeans(n_clusters=3, n_init=10, random_state=42).fit_predict(datos)

resumen = laptops.groupby("grupo")[COLUMNAS].mean().round(1)
resumen["laptops"] = laptops["grupo"].value_counts()
print(resumen.sort_values("precio_usd").to_string())

for numero, grupo in laptops.groupby("grupo"):
    plt.scatter(grupo["pantalla"], grupo["precio_usd"], label=f"Grupo {numero}", alpha=0.7)
plt.xlabel("Pantalla (pulgadas)")
plt.ylabel("Precio (USD)")
plt.title("Laptops agrupadas por KMeans")
plt.legend()
plt.savefig(GRAFICA, dpi=120)
print(f"\nGráfica guardada en {GRAFICA}")
