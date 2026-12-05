from collections import defaultdict
from statistics import mean

import requests


class TipoDeCambio:
    URL = "https://api.frankfurter.dev/v1"

    def actual(self) -> float:
        return self._consultar("latest")["rates"]["MXN"]

    def promedio_mensual(self, inicio: str, fin: str) -> dict[str, float]:
        """Pesos por dólar promedio de cada mes, con llave 'YYYY-MM'."""
        por_mes = defaultdict(list)
        for dia, tasas in self._consultar(f"{inicio}..{fin}")["rates"].items():
            por_mes[dia[:7]].append(tasas["MXN"])
        return {mes: mean(tasas) for mes, tasas in por_mes.items()}

    def _consultar(self, ruta: str) -> dict:
        respuesta = requests.get(
            f"{self.URL}/{ruta}",
            params={"base": "USD", "symbols": "MXN"},
            timeout=10
        )
        respuesta.raise_for_status()
        return respuesta.json()


if __name__ == "__main__":
    total_dolares = int(input("Cuantos dolares quieres convertir en pesos: "))
    print("El total es: ", str(total_dolares * TipoDeCambio().actual()))
