from datetime import datetime
from typing import Dict, List, Optional
from src.models import Visitante, Visita


class VisitanteRepository:
    def __init__(self):
        self._visitantes_db: Dict[str, Visitante] = {}
        self._counter = 1

    def buscar_por_cpf(self, cpf: str) -> Optional[Visitante]:
        cpf_limpo = Visitante.limpar_cpf(cpf)
        return self._visitantes_db.get(cpf_limpo)

    def buscar_por_id(self, id_visitante: int) -> Optional[Visitante]:
        for visitante in self._visitantes_db.values():
            if visitante.id_visitante == id_visitante:
                return visitante

        return None

    def salvar(self, nome: str, cpf: str, data_nasc: str) -> Visitante:
        cpf_limpo = Visitante.limpar_cpf(cpf)
        novo_visitante = Visitante(
            id_visitante=self._counter,
            nome_completo=nome,
            documento=cpf_limpo,
            data_nascimento=data_nasc
        )
        self._visitantes_db[cpf_limpo] = novo_visitante
        self._counter += 1
        return novo_visitante


class VisitaRepository:
    def __init__(self):
        self._visitas_db: List[Visita] = []
        self._counter = 1

    def possui_visita_em_andamento(self, id_visitante: int) -> bool:
        for visita in self._visitas_db:
            if visita.id_visitante == id_visitante and visita.status_visita in ["Solicitada", "Autorizada", "Em Andamento"]:
                return True
        return False

    def criar_visita(self, id_visitante: int, id_unidade: str) -> Visita:
        nova_visita = Visita(
            id_visita=self._counter,
            id_visitante=id_visitante,
            id_unidade=id_unidade
        )
        self._visitas_db.append(nova_visita)
        self._counter += 1
        return nova_visita
    
    def buscar_por_id(self, id_visita: int) -> Optional[Visita]:
        for visita in self._visitas_db:
            if visita.id_visita == id_visita:
                return visita

        return None

    def listar_visitas_em_andamento(self) -> List[Visita]:
        return [
            visita
            for visita in self._visitas_db
            if visita.status_visita == "Em Andamento"
        ]

    def listar_todas(self) -> List[Visita]:
        return list(self._visitas_db)

    def atualizar(self, visita: Visita) -> None:
        # Os objetos ficam em memória; as alterações já estão no repositório.
        return None


class MySQLVisitanteRepository:
    def __init__(self, database):
        self.database = database

    @staticmethod
    def _converter(linha):
        if linha is None:
            return None
        data = linha["data_nascimento"]
        return Visitante(
            linha["id_visitante"],
            linha["nome_completo"],
            linha["documento"],
            data.isoformat() if hasattr(data, "isoformat") else str(data),
        )

    def buscar_por_cpf(self, cpf: str) -> Optional[Visitante]:
        cpf_limpo = Visitante.limpar_cpf(cpf)
        with self.database.connection() as conexao:
            cursor = conexao.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM visitante WHERE documento = %s",
                (cpf_limpo,),
            )
            return self._converter(cursor.fetchone())

    def buscar_por_id(self, id_visitante: int) -> Optional[Visitante]:
        with self.database.connection() as conexao:
            cursor = conexao.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM visitante WHERE id_visitante = %s",
                (id_visitante,),
            )
            return self._converter(cursor.fetchone())

    def salvar(self, nome: str, cpf: str, data_nasc: str) -> Visitante:
        cpf_limpo = Visitante.limpar_cpf(cpf)
        with self.database.connection() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "INSERT INTO visitante (nome_completo, documento, data_nascimento) "
                "VALUES (%s, %s, %s)",
                (nome, cpf_limpo, data_nasc),
            )
            id_visitante = cursor.lastrowid
        return Visitante(id_visitante, nome, cpf_limpo, data_nasc)


class MySQLVisitaRepository:
    def __init__(self, database):
        self.database = database

    @staticmethod
    def _converter(linha):
        if linha is None:
            return None
        visita = Visita(
            linha["id_visita"],
            linha["id_visitante"],
            linha["id_unidade"],
            linha["data_hora_solicitacao"],
        )
        visita.data_hora_entrada = linha["data_hora_entrada"]
        visita.data_hora_saida = linha["data_hora_saida"]
        visita.status_visita = linha["status_visita"]
        return visita

    def possui_visita_em_andamento(self, id_visitante: int) -> bool:
        with self.database.connection() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT 1 FROM visita WHERE id_visitante = %s "
                "AND status_visita IN (%s, %s, %s) LIMIT 1",
                (id_visitante, "Solicitada", "Autorizada", "Em Andamento"),
            )
            return cursor.fetchone() is not None

    def criar_visita(self, id_visitante: int, id_unidade: str) -> Visita:
        solicitacao = datetime.now()
        with self.database.connection() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "INSERT INTO visita (id_visitante, id_unidade, "
                "data_hora_solicitacao, status_visita) "
                "VALUES (%s, %s, %s, %s)",
                (id_visitante, id_unidade, solicitacao, "Solicitada"),
            )
            id_visita = cursor.lastrowid
        return Visita(id_visita, id_visitante, id_unidade, solicitacao)

    def buscar_por_id(self, id_visita: int) -> Optional[Visita]:
        with self.database.connection() as conexao:
            cursor = conexao.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM visita WHERE id_visita = %s",
                (id_visita,),
            )
            return self._converter(cursor.fetchone())

    def listar_visitas_em_andamento(self) -> List[Visita]:
        with self.database.connection() as conexao:
            cursor = conexao.cursor(dictionary=True)
            cursor.execute(
                "SELECT * FROM visita WHERE status_visita = %s",
                ("Em Andamento",),
            )
            return [self._converter(linha) for linha in cursor.fetchall()]

    def listar_todas(self) -> List[Visita]:
        with self.database.connection() as conexao:
            cursor = conexao.cursor(dictionary=True)
            cursor.execute("SELECT * FROM visita ORDER BY id_visita")
            return [self._converter(linha) for linha in cursor.fetchall()]

    def atualizar(self, visita: Visita) -> None:
        with self.database.connection() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "UPDATE visita SET status_visita = %s, "
                "data_hora_entrada = %s, data_hora_saida = %s "
                "WHERE id_visita = %s",
                (
                    visita.status_visita,
                    visita.data_hora_entrada,
                    visita.data_hora_saida,
                    visita.id_visita,
                ),
            )


class MySQLUnidadeRepository:
    def __init__(self, database):
        self.database = database

    def listar_ocupadas(self) -> Dict[str, Optional[str]]:
        with self.database.connection() as conexao:
            cursor = conexao.cursor(dictionary=True)
            cursor.execute(
                "SELECT id_unidade, morador_responsavel FROM unidade "
                "WHERE ocupada = TRUE ORDER BY id_unidade"
            )
            return {
                linha["id_unidade"]: linha["morador_responsavel"]
                for linha in cursor.fetchall()
            }

    def validar_unidade_ocupada(self, identificador_unidade: str) -> bool:
        with self.database.connection() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT 1 FROM unidade WHERE id_unidade = %s "
                "AND ocupada = TRUE",
                (identificador_unidade,),
            )
            return cursor.fetchone() is not None

    def buscar_responsavel(self, identificador_unidade: str) -> Optional[str]:
        with self.database.connection() as conexao:
            cursor = conexao.cursor()
            cursor.execute(
                "SELECT morador_responsavel FROM unidade "
                "WHERE id_unidade = %s AND ocupada = TRUE",
                (identificador_unidade,),
            )
            linha = cursor.fetchone()
            return linha[0] if linha else None
