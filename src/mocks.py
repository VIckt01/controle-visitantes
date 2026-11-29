from typing import Optional
from time import monotonic
from math import ceil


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
    
class NotificacaoMock:

    def __init__(self):
        self.notificacoes = {}
        self.inicios = {}

    def simular_disparo_alerta(self, id_visita, nome_visitante, morador):

        notificacao = {
            "id_visita": id_visita,
            "visitante": nome_visitante,
            "morador": morador,
            "mensagem": f"{nome_visitante} está aguardando na portaria.",
            "opcoes": ["Autorizar", "Negar"],
            "status_resposta": "Pendente"
        }

        self.notificacoes[id_visita] = notificacao
        self.inicios[id_visita] = monotonic()

        return notificacao

    def simular_resposta_morador(self, id_visita, resposta):
       
        notificacao = self.notificacoes.get(id_visita)

        if notificacao is None:
            return None

        notificacao["status_resposta"] = resposta

        return notificacao
    
    def segundos_restantes(self, id_visita):

        if id_visita not in self.inicios:
            return None

        tempo_decorrido = monotonic() - self.inicios[id_visita]

        return max(0, ceil(180 - tempo_decorrido))