import re
from datetime import datetime
from typing import Dict, Optional
from src.models import Visitante, Visita
from src.repositories import VisitanteRepository, VisitaRepository
from src.mocks import UnidadeMock, MoradorMock


class RegraDeNegocioException(Exception):
    pass


class PortariaFacade:
    def __init__(self):
        self.visitante_repo = VisitanteRepository()
        self.visita_repo = VisitaRepository()
        self.unidade_mock = UnidadeMock()
        self.morador_mock = MoradorMock()

    @staticmethod
    def validar_formato_cpf(cpf: str) -> bool:
        cpf_limpo = re.sub(r'\D', '', cpf)
        return len(cpf_limpo) == 11 and not (cpf_limpo == cpf_limpo[0] * 11)

    @staticmethod
    def validar_data_nascimento(data_str: str) -> bool:
        try:
            data = datetime.strptime(data_str, "%Y-%m-%d")
            return data <= datetime.now()
        except ValueError:
            return False

    def cadastrar_visitante(self, nome: str, cpf: str, data_nasc: str) -> Visitante:
        if not nome or not cpf or not data_nasc:
            raise RegraDeNegocioException("preenchimento obrigatório")

        if not self.validar_formato_cpf(cpf) or not self.validar_data_nascimento(data_nasc):
            raise RegraDeNegocioException("formato inválido")

        visitante_existente = self.visitante_repo.buscar_por_cpf(cpf)
        if visitante_existente:
            raise RegraDeNegocioException("visitante já cadastrado na base de dados")

        return self.visitante_repo.salvar(nome, cpf, data_nasc)

    def buscar_visitante_por_cpf(self, cpf: str) -> Optional[Visitante]:
        if not self.validar_formato_cpf(cpf):
            raise RegraDeNegocioException("formato inválido")
        return self.visitante_repo.buscar_por_cpf(cpf)

    def vincular_visita_unidade(self, id_visitante: int, identificador_unidade: str) -> Dict:
        if not self.unidade_mock.validar_unidade_ocupada(identificador_unidade):
            raise RegraDeNegocioException("unidade inválida ou desocupada")

        if self.visita_repo.possui_visita_em_andamento(id_visitante):
            raise RegraDeNegocioException("visitante já possui visita em andamento")

        nova_visita = self.visita_repo.criar_visita(id_visitante, identificador_unidade)
        responsavel = self.morador_mock.simular_busca_responsavel(identificador_unidade)

        return {
            "id_visita": nova_visita.id_visita,
            "status_visita": nova_visita.status_visita,
            "unidade": identificador_unidade,
            "morador_responsavel": responsavel,
            "data_hora_solicitacao": nova_visita.data_hora_solicitacao.strftime("%Y-%m-%d %H:%M:%S"),
            "evento_disparado": True
        }
