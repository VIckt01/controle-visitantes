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