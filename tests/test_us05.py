import unittest
from pathlib import Path
from unittest.mock import patch

from src.facade import PortariaFacade, RegraDeNegocioException


class TestUS05(unittest.TestCase):
    def setUp(self):
        self.facade = PortariaFacade()
        visitante = self.facade.cadastrar_visitante(
            "Maria Silva", "12345678909", "1998-05-20"
        )
        resultado = self.facade.vincular_visita_unidade(
            visitante.id_visitante, "Bloco A - 101"
        )
        self.id_visita = resultado["id_visita"]

    def test_us051_ac1_notificacao_contem_visitante_morador_e_opcoes(self):
        notificacao = self.facade.notificacao_mock.notificacoes[self.id_visita]

        self.assertEqual(notificacao["visitante"], "Maria Silva")
        self.assertEqual(notificacao["morador"], "Carlos Silva")
        self.assertEqual(notificacao["opcoes"], ["Autorizar", "Negar"])

        raiz_projeto = Path(__file__).resolve().parents[1]
        painel_morador = (raiz_projeto / "templates/morador.html").read_text(
            encoding="utf-8"
        )
        painel_portaria = (raiz_projeto / "templates/portaria.html").read_text(
            encoding="utf-8"
        )
        self.assertIn("{{ n.visitante }}", painel_morador)
        self.assertIn('value="autorizar"', painel_morador)
        self.assertIn('value="negar"', painel_morador)
        self.assertIn("background:green;color:white;", painel_morador)
        self.assertIn("background:red;color:white;", painel_morador)
        self.assertIn('alerta.style.color = "green"', painel_portaria)
        self.assertIn('alerta.style.color = "red"', painel_portaria)

    def test_us051_ac2_autorizacao_atualiza_status_e_alerta(self):
        resultado = self.facade.autorizar_entrada(self.id_visita)
        visita = self.facade.visita_repo.buscar_por_id(self.id_visita)
        notificacao = self.facade.notificacao_mock.notificacoes[self.id_visita]

        self.assertEqual(visita.status_visita, "Autorizada")
        self.assertEqual(resultado["status_visita"], "Autorizada")
        self.assertEqual(resultado["alerta"], "Entrada autorizada pelo morador")
        self.assertEqual(resultado["tipo_alerta"], "sucesso")
        self.assertEqual(notificacao["status_resposta"], "Autorizada")

    def test_us051_ac3_recusa_atualiza_status_e_alerta(self):
        resultado = self.facade.negar_entrada(self.id_visita)
        visita = self.facade.visita_repo.buscar_por_id(self.id_visita)
        notificacao = self.facade.notificacao_mock.notificacoes[self.id_visita]

        self.assertEqual(
            visita.status_visita,
            "Entrada Recusada pelo Morador",
        )
        self.assertEqual(
            resultado["alerta"],
            "Entrada recusada pelo morador",
        )
        self.assertEqual(resultado["tipo_alerta"], "critico")
        self.assertEqual(notificacao["status_resposta"], "Negada")

    def test_us051_resposta_duplicada_e_bloqueada(self):
        self.facade.negar_entrada(self.id_visita)

        with self.assertRaisesRegex(
            RegraDeNegocioException,
            "a visita não está aguardando autorização",
        ):
            self.facade.autorizar_entrada(self.id_visita)

    def test_us052_ac1_contagem_inicia_em_tres_minutos(self):
        facade = PortariaFacade()
        visitante = facade.cadastrar_visitante(
            "Maria Silva", "12345678909", "1998-05-20"
        )

        with patch("src.mocks.monotonic", side_effect=[100.0, 100.0]):
            resultado = facade.vincular_visita_unidade(
                visitante.id_visitante, "Bloco A - 101"
            )
            restantes = facade.notificacao_mock.segundos_restantes(
                resultado["id_visita"]
            )

        self.assertEqual(restantes, 180)

    def test_us052_ac1_contagem_regressiva_diminui(self):
        facade = PortariaFacade()
        visitante = facade.cadastrar_visitante(
            "Maria Silva", "12345678909", "1998-05-20"
        )

        with patch("src.mocks.monotonic", side_effect=[200.0, 200.0, 201.0]):
            resultado = facade.vincular_visita_unidade(
                visitante.id_visitante, "Bloco A - 101"
            )
            id_visita = resultado["id_visita"]
            no_inicio = facade.notificacao_mock.segundos_restantes(id_visita)
            depois_de_um_segundo = facade.notificacao_mock.segundos_restantes(
                id_visita
            )

        self.assertEqual(no_inicio, 180)
        self.assertEqual(depois_de_um_segundo, 179)

    def test_us052_ac2_timeout_atualiza_status_e_instrucao(self):
        with patch.object(
            self.facade.notificacao_mock,
            "segundos_restantes",
            return_value=0,
        ):
            resultado = self.facade.verificar_tempo_limite(self.id_visita)

        visita = self.facade.visita_repo.buscar_por_id(self.id_visita)
        notificacao = self.facade.notificacao_mock.notificacoes[self.id_visita]
        self.assertEqual(visita.status_visita, "Não Respondido")
        self.assertEqual(notificacao["status_resposta"], "Não Respondido")
        self.assertEqual(
            resultado["alerta"],
            "Sem resposta no aplicativo. Tentar via interfone",
        )

    def test_us052_resposta_apos_timeout_e_bloqueada(self):
        with patch.object(
            self.facade.notificacao_mock,
            "segundos_restantes",
            return_value=0,
        ):
            with self.assertRaisesRegex(
                RegraDeNegocioException,
                "tempo limite de resposta expirado",
            ):
                self.facade.autorizar_entrada(self.id_visita)

        visita = self.facade.visita_repo.buscar_por_id(self.id_visita)
        self.assertEqual(visita.status_visita, "Não Respondido")


if __name__ == "__main__":
    unittest.main()
