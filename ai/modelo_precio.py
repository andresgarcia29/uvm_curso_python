import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

from features import cargar_laptops

COLUMNAS = ["ram_gb", "pantalla", "ssd", "gpu", "procesador"]

laptops = cargar_laptops()
X = laptops[COLUMNAS]
y = laptops["precio_usd"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

modelo = LinearRegression()
modelo.fit(X_train, y_train)

predicciones = modelo.predict(X_test)
error = mean_absolute_error(y_test, predicciones)
print(f"Entrenamos con {len(X_train)} laptops y probamos con {len(X_test)}")
print(f"Error promedio: ${error:,.2f} USD")
print(f"Precio promedio real: ${y_test.mean():,.2f} USD\n")

print("¿Cuánto suma cada spec al precio?")
for columna, peso in zip(COLUMNAS, modelo.coef_):
    print(f"  {columna:<11} {peso:+9.2f} USD")

nueva = pd.DataFrame(
    [{"ram_gb": 8, "pantalla": 15.6, "ssd": 1, "gpu": 0, "procesador": 2}]
)
print(f"\nLaptop nueva (8GB, 15.6\", SSD, i5): ${modelo.predict(nueva)[0]:,.2f} USD")
