from typing import Optional


class UnidadeMock:
    def __init__(self):
        self.unidades_ocupadas = {"Bloco A - 101", "Bloco A - 102", "Bloco B - 201"}

    def validar_unidade_ocupada(self, identificador_unidade: str) -> bool:
        return identificador_unidade in self.unidades_ocupadas


class MoradorMock:
    def __init__(self):
        self.moradores = {
            "Bloco A - 101": "Carlos Silva",
            "Bloco A - 102": "Ana Souza",
            "Bloco B - 201": "Mariana Oliveira"
        }

    def simular_busca_responsavel(self, identificador_unidade: str) -> Optional[str]:
        return self.moradores.get(identificador_unidade)
