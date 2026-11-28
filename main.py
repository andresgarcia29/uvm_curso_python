import requests

respuesta = requests.get(
    "https://api.frankfurter.dev/v1/latest", 
    params={"base": "USD", "symbols": "MXN"},
    timeout=10
)

datos = respuesta.json()
print(datos["rates"]["MXN"])
