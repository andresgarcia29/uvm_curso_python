import requests

respuesta = requests.get(
    "https://api.frankfurter.dev/v1/latest", 
    params={"base": "USD", "symbols": "MXN"},
    timeout=10
)

datos = respuesta.json()

precio_del_dolar_en_pesos = datos["rates"]["MXN"]

total_dolares = int(input("Cuantos dolares quieres convertir en pesos: "))

print("El total es: ", str(total_dolares * precio_del_dolar_en_pesos))

