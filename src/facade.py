import re
from datetime import datetime
from typing import Dict, Optional, List
from src.models import Visitante, Visita
from src.repositories import (
    VisitanteRepository,
    VisitaRepository,
    MySQLUnidadeRepository,
    MySQLVisitanteRepository,
    MySQLVisitaRepository,
)
from src.mocks import UnidadeMock, MoradorMock, NotificacaoMock
from src.database import MySQLDatabase

class RegraDeNegocioException(Exception):
    def __init__(self, mensagem, campo=None):
        super().__init__(mensagem)
        self.campo = campo


class PortariaFacade:
    def __init__(
        self,
        visitante_repo=None,
        visita_repo=None,
        unidade_repo=None,
    ):
        self.visitante_repo = visitante_repo or VisitanteRepository()
        self.visita_repo = visita_repo or VisitaRepository()
        self.unidade_mock = UnidadeMock()
        self.morador_mock = MoradorMock()
        self.unidade_repo = unidade_repo
        self.notificacao_mock = NotificacaoMock()

    @classmethod
    def com_mysql(cls):
        database = MySQLDatabase.from_environment()
        return cls(
            visitante_repo=MySQLVisitanteRepository(database),
            visita_repo=MySQLVisitaRepository(database),
            unidade_repo=MySQLUnidadeRepository(database),
        )

    @staticmethod
    def validar_formato_cpf(cpf: str) -> bool:
        if not re.fullmatch(r'(?:[0-9]{11}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2})', cpf):
            return False
        cpf_limpo = re.sub(r'\D', '', cpf)
        return cpf_limpo != cpf_limpo[0] * 11

    @staticmethod
    def validar_data_nascimento(data_str: str) -> bool:
        try:
            data = datetime.strptime(data_str, "%Y-%m-%d")
            return data <= datetime.now()
        except ValueError:
            return False

    def cadastrar_visitante(self, nome: str, cpf: str, data_nasc: str) -> Visitante:
        for campo, valor in (("nome", nome), ("cpf", cpf), ("data_nascimento", data_nasc)):
            if not valor or not valor.strip():
                raise RegraDeNegocioException("preenchimento obrigatório", campo)

        if not self.validar_formato_cpf(cpf):
            raise RegraDeNegocioException("formato inválido", "cpf")
        if not self.validar_data_nascimento(data_nasc):
            raise RegraDeNegocioException("formato inválido", "data_nascimento")

        visitante_existente = self.visitante_repo.buscar_por_cpf(cpf)
        if visitante_existente:
            raise RegraDeNegocioException("visitante já cadastrado na base de dados")

        return self.visitante_repo.salvar(nome, cpf, data_nasc)

    def buscar_visitante_por_cpf(self, cpf: str) -> Optional[Visitante]:
        if not self.validar_formato_cpf(cpf):
            raise RegraDeNegocioException("formato inválido")
        return self.visitante_repo.buscar_por_cpf(cpf)

    def buscar_visitante_por_id(self, id_visitante: int) -> Optional[Visitante]:
        return self.visitante_repo.buscar_por_id(id_visitante)

    def listar_unidades_ocupadas(self) -> Dict[str, Optional[str]]:
        if self.unidade_repo is not None:
            return self.unidade_repo.listar_ocupadas()
        return {
            unidade: self.morador_mock.simular_busca_responsavel(unidade)
            for unidade in sorted(self.unidade_mock.unidades_ocupadas)
        }

    def listar_notificacoes(self) -> List[Dict]:
        self._restaurar_notificacoes_pendentes()
        notificacoes = self.notificacao_mock.listar()
        for notificacao in notificacoes:
            self.verificar_tempo_limite(notificacao["id_visita"])
        return self.notificacao_mock.listar()

    def _restaurar_notificacoes_pendentes(self) -> None:
        # No app MySQL, reconstrói a simulação usando os dados persistidos
        # da visita, visitante e unidade, sem armazenar notificações no banco.
        if self.unidade_repo is None:
            return

        for visita in self.visita_repo.listar_todas():
            if visita.id_visita in self.notificacao_mock.notificacoes:
                continue

            visitante = self.visitante_repo.buscar_por_id(visita.id_visitante)
            if visitante is None:
                continue

            if self.unidade_repo is not None:
                morador = self.unidade_repo.buscar_responsavel(visita.id_unidade)
            else:
                morador = self.morador_mock.simular_busca_responsavel(
                    visita.id_unidade
                )

            status_resposta = {
                "Solicitada": "Pendente",
                "Autorizada": "Autorizada",
                "Entrada Recusada pelo Morador": "Negada",
                "Não Respondido": "Não Respondido",
                "Em Andamento": "Entrada Confirmada",
                "Ausente": "Ausente",
            }.get(visita.status_visita)

            if status_resposta is not None:
                self.notificacao_mock.restaurar_notificacao(
                    visita.id_visita,
                    visitante.nome_completo,
                    morador,
                    status_resposta,
                    visita.data_hora_solicitacao,
                )

    def listar_solicitacoes(self) -> List[Dict]:
        solicitacoes = []

        for notificacao in self.listar_notificacoes():
            id_visita = notificacao["id_visita"]
            visita = self.visita_repo.buscar_por_id(id_visita)

            if visita is None or visita.status_visita == "Ausente":
                continue

            solicitacoes.append({
                "id_visita": id_visita,
                "visitante": notificacao["visitante"],
                "morador": notificacao["morador"],
                "unidade": visita.id_unidade,
                "status": visita.status_visita,
                "segundos_restantes":
                    self.notificacao_mock.segundos_restantes(id_visita)
                    if visita.status_visita == "Solicitada" else None
            })

        return solicitacoes

    def vincular_visita_unidade(self, id_visitante: int, identificador_unidade: str) -> Dict:

        visitante = self.visitante_repo.buscar_por_id(id_visitante)

        if visitante is None:
            raise RegraDeNegocioException("visitante não encontrado")

        unidade_valida = (
            self.unidade_repo.validar_unidade_ocupada(identificador_unidade)
            if self.unidade_repo is not None
            else self.unidade_mock.validar_unidade_ocupada(identificador_unidade)
        )
        if not unidade_valida:
            raise RegraDeNegocioException("unidade inválida ou desocupada")

        if self.visita_repo.possui_visita_em_andamento(id_visitante):
            raise RegraDeNegocioException("visitante já possui visita em andamento")

        nova_visita = self.visita_repo.criar_visita(
            id_visitante, identificador_unidade
        )

        responsavel = (
            self.unidade_repo.buscar_responsavel(identificador_unidade)
            if self.unidade_repo is not None
            else self.morador_mock.simular_busca_responsavel(identificador_unidade)
        )

        notificacao = self.notificacao_mock.simular_disparo_alerta(
            nova_visita.id_visita,
            visitante.nome_completo,
            responsavel
        )

        return {
            "id_visita": nova_visita.id_visita,
            "status_visita": nova_visita.status_visita,
            "unidade": identificador_unidade,
            "morador_responsavel": responsavel,
            "data_hora_solicitacao": nova_visita.data_hora_solicitacao.strftime("%Y-%m-%d %H:%M:%S"),
            "evento_disparado": True,
            "notificacao": notificacao
        }

    def autorizar_entrada(self, id_visita: int) -> Dict:

        visita = self.visita_repo.buscar_por_id(id_visita)

        if visita is None:
            raise RegraDeNegocioException("visita não encontrada")

        if self.verificar_tempo_limite(id_visita) is not None:
            raise RegraDeNegocioException("tempo limite de resposta expirado")

        if visita.status_visita != "Solicitada":
            raise RegraDeNegocioException(
                "a visita não está aguardando autorização"
            )

        notificacao = self.notificacao_mock.simular_resposta_morador(
            id_visita, "Autorizada"
        )

        if notificacao is None:
            raise RegraDeNegocioException("notificação não encontrada")

        visita.status_visita = "Autorizada"
        self.visita_repo.atualizar(visita)

        return {
            "id_visita": id_visita,
            "status_visita": visita.status_visita,
            "alerta": "Entrada autorizada pelo morador",
            "tipo_alerta": "sucesso"
        }

    def negar_entrada(self, id_visita: int) -> Dict:

        visita = self.visita_repo.buscar_por_id(id_visita)

        if visita is None:
            raise RegraDeNegocioException("visita não encontrada")

        if self.verificar_tempo_limite(id_visita) is not None:
            raise RegraDeNegocioException(
                "tempo limite de resposta expirado"
            )

        if visita.status_visita != "Solicitada":
            raise RegraDeNegocioException(
                "a visita não está aguardando autorização"
            )

        notificacao = self.notificacao_mock.simular_resposta_morador(
            id_visita, "Negada"
        )

        if notificacao is None:
            raise RegraDeNegocioException("notificação não encontrada")

        visita.status_visita = "Entrada Recusada pelo Morador"
        self.visita_repo.atualizar(visita)

        return {
            "id_visita": id_visita,
            "status_visita": visita.status_visita,
            "alerta": "Entrada recusada pelo morador",
            "tipo_alerta": "critico"
        }

    def verificar_tempo_limite(self, id_visita: int) -> Optional[Dict]:

        visita = self.visita_repo.buscar_por_id(id_visita)

        if visita is None:
            raise RegraDeNegocioException("visita não encontrada")

        if visita.status_visita == "Solicitada":

            segundos = self.notificacao_mock.segundos_restantes(
                id_visita
            )

            if segundos is None:
                raise RegraDeNegocioException(
                    "notificação não encontrada"
                )

            if segundos == 0:
                visita.status_visita = "Não Respondido"
                self.visita_repo.atualizar(visita)

                self.notificacao_mock.simular_resposta_morador(
                    id_visita, "Não Respondido"
                )

        if visita.status_visita == "Não Respondido":
            return {
                "id_visita": id_visita,
                "status_visita": visita.status_visita,
                "alerta": "Sem resposta no aplicativo. Tentar via interfone",
                "tipo_alerta": "aviso"
            }

        return None

    def confirmar_entrada(self, id_visita: int) -> Dict:

        visita = self.visita_repo.buscar_por_id(id_visita)

        if visita is None:
            raise RegraDeNegocioException("visita não encontrada")

        if visita.status_visita != "Autorizada":
            raise RegraDeNegocioException(
                "a visita precisa estar autorizada"
            )

        visita.data_hora_entrada = datetime.now()
        visita.status_visita = "Em Andamento"
        self.visita_repo.atualizar(visita)

        return {
            "id_visita": id_visita,
            "status_visita": visita.status_visita,
            "data_hora_entrada": visita.data_hora_entrada.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "mensagem": "Entrada registrada com sucesso"
        }

    def listar_visitantes_presentes(self) -> List[Dict]:

        visitas = self.visita_repo.listar_visitas_em_andamento()

        presentes = []

        for visita in visitas:

            visitante = self.visitante_repo.buscar_por_id(
                visita.id_visitante
            )

            tempo_decorrido = datetime.now() - visita.data_hora_entrada

            segundos = max(0, int(tempo_decorrido.total_seconds()))

            horas, resto = divmod(segundos, 3600)
            minutos, segundos = divmod(resto, 60)

            presentes.append({
                "id_visita": visita.id_visita,
                "nome": visitante.nome_completo,
                "cpf": visitante.documento,
                "unidade": visita.id_unidade,
                "horario_chegada": visita.data_hora_entrada.strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                "tempo_decorrido": f"{horas:02d}:{minutos:02d}:{segundos:02d}"
            })

        return presentes

    def registrar_saida(self, id_visita: int) -> Dict:

        visita = self.visita_repo.buscar_por_id(id_visita)

        if visita is None:
            raise RegraDeNegocioException("visita não encontrada")

        if visita.status_visita != "Em Andamento":
            raise RegraDeNegocioException(
                "visitante não está presente no condomínio"
            )

        visita.data_hora_saida = datetime.now()
        visita.status_visita = "Ausente"
        self.visita_repo.atualizar(visita)

        return {
            "id_visita": id_visita,
            "status_visita": visita.status_visita,
            "data_hora_saida": visita.data_hora_saida.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "mensagem": "Saída registrada com sucesso"
        }
