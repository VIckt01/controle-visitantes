import re
from datetime import datetime
from typing import Optional


class Visitante:
    """
    Representa a entidade de Domínio 'Visitante' 
    (Atende a US-04.1 e US-04.2).
    """
    def __init__(self, id_visitante: int, nome_completo: str, documento: str, data_nascimento: str):
        self.id_visitante = id_visitante
        self.nome_completo = nome_completo
        self.documento = self.limpar_cpf(documento)
        self.data_nascimento = data_nascimento

    @staticmethod
    def limpar_cpf(cpf: str) -> str:
        """Remove caracteres não numéricos do CPF (pontos e traços)."""
        return re.sub(r'\D', '', cpf)


class Visita:
    """
    Representa a entidade de Domínio 'Visita' 
    (Atende a US-04.3 e controle de permanência).
    """
    def __init__(
        self, 
        id_visita: int, 
        id_visitante: int, 
        id_unidade: str, 
        data_hora_solicitacao: Optional[datetime] = None
    ):
        self.id_visita = id_visita
        self.id_visitante = id_visitante
        self.id_unidade = id_unidade
        self.data_hora_solicitacao = data_hora_solicitacao or datetime.now()
        self.data_hora_entrada: Optional[datetime] = None
        self.data_hora_saida: Optional[datetime] = None
        self.status_visita: str = "Solicitada"
