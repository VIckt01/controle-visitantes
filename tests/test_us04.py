import unittest
from datetime import date, timedelta
from unittest.mock import patch
from src.facade import PortariaFacade, RegraDeNegocioException


class TestUS041(unittest.TestCase):

    def setUp(self):
        self.facade = PortariaFacade()

    def test_cadastro_valido(self):
        visitante = self.facade.cadastrar_visitante(
            "Maria Silva",
            "12345678909",
            "1998-05-20"
        )

        self.assertEqual(visitante.nome_completo, "Maria Silva")
        self.assertEqual(visitante.documento, "12345678909")
        self.assertEqual(visitante.data_nascimento, "1998-05-20")

    def test_nome_vazio(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException, "preenchimento obrigatório"
        ):
            self.facade.cadastrar_visitante(
                "", "12345678909", "1998-05-20"
            )

    def test_cpf_vazio(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException, "preenchimento obrigatório"
        ):
            self.facade.cadastrar_visitante(
                "Maria Silva", "", "1998-05-20"
            )

    def test_data_vazia(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException, "preenchimento obrigatório"
        ):
            self.facade.cadastrar_visitante(
                "Maria Silva", "12345678909", ""
            )

    def test_cpf_tamanho_invalido(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException, "formato inválido"
        ):
            self.facade.cadastrar_visitante(
                "Maria Silva", "12345", "1998-05-20"
            )

    def test_cpf_repetido(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException, "formato inválido"
        ):
            self.facade.cadastrar_visitante(
                "Maria Silva", "11111111111", "1998-05-20"
            )

    def test_data_inexistente(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException, "formato inválido"
        ):
            self.facade.cadastrar_visitante(
                "Maria Silva", "12345678909", "2020-02-31"
            )

    def test_data_futura(self):
        amanha = (date.today() + timedelta(days=1)).isoformat()

        with self.assertRaisesRegex(
            RegraDeNegocioException, "formato inválido"
        ):
            self.facade.cadastrar_visitante(
                "Maria Silva", "12345678909", amanha
            )
class TestUS042(unittest.TestCase):

    def setUp(self):
        self.facade = PortariaFacade()

        self.visitante = self.facade.cadastrar_visitante(
            "Maria Silva",
            "12345678909",
            "1998-05-20"
        )

    def test_busca_cpf_existente(self):
        resultado = self.facade.buscar_visitante_por_cpf(
            "12345678909"
        )

        self.assertEqual(resultado.id_visitante,
                         self.visitante.id_visitante)
        self.assertEqual(resultado.nome_completo, "Maria Silva")
        self.assertEqual(resultado.documento, "12345678909")
        self.assertEqual(resultado.data_nascimento, "1998-05-20")

    def test_busca_cpf_formatado(self):
        resultado = self.facade.buscar_visitante_por_cpf(
            "123.456.789-09"
        )

        self.assertEqual(resultado.id_visitante,
                         self.visitante.id_visitante)

    def test_busca_cpf_inexistente(self):
        resultado = self.facade.buscar_visitante_por_cpf(
            "52998224725"
        )

        self.assertIsNone(resultado)

    def test_busca_cpf_invalido(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException, "formato inválido"
        ):
            self.facade.buscar_visitante_por_cpf("12345")

    def test_cadastro_duplicado(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException, "visitante já cadastrado"
        ):
            self.facade.cadastrar_visitante(
                "Outra Pessoa",
                "12345678909",
                "2000-01-01"
            )

        resultado = self.facade.buscar_visitante_por_cpf(
            "12345678909"
        )

        self.assertEqual(resultado.nome_completo, "Maria Silva")

    def test_cadastro_duplicado_formatado(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException, "visitante já cadastrado"
        ):
            self.facade.cadastrar_visitante(
                "Outra Pessoa",
                "123.456.789-09",
                "2000-01-01"
            )

class TestUS043(unittest.TestCase):

    def setUp(self):
        self.facade = PortariaFacade()

        self.visitante = self.facade.cadastrar_visitante(
            "Maria Silva",
            "12345678909",
            "1998-05-20"
        )

    def test_unidade_valida(self):
        with patch("src.mocks.choice", return_value="Sem Resposta"):
            resultado = self.facade.vincular_visita_unidade(
                self.visitante.id_visitante,
                "Bloco A - 101"
            )

        self.assertEqual(resultado["unidade"], "Bloco A - 101")
        self.assertEqual(resultado["status_visita"], "Solicitada")

    def test_morador_responsavel(self):
        resultado = self.facade.vincular_visita_unidade(
            self.visitante.id_visitante,
            "Bloco A - 102"
        )

        self.assertEqual(
            resultado["morador_responsavel"],
            "Ana Souza"
        )

    def test_unidade_invalida(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException,
            "unidade inválida ou desocupada"
        ):
            self.facade.vincular_visita_unidade(
                self.visitante.id_visitante,
                "Bloco Z - 999"
            )

    def test_solicitacao_duplicada(self):
        self.facade.vincular_visita_unidade(
            self.visitante.id_visitante,
            "Bloco A - 101"
        )

        with self.assertRaisesRegex(
            RegraDeNegocioException,
            "visitante já possui visita em andamento"
        ):
            self.facade.vincular_visita_unidade(
                self.visitante.id_visitante,
                "Bloco A - 102"
            )

    def test_visita_simultanea(self):
        resultado = self.facade.vincular_visita_unidade(
            self.visitante.id_visitante,
            "Bloco A - 101"
        )

        visita = self.facade.visita_repo.buscar_por_id(
            resultado["id_visita"]
        )
        visita.status_visita = "Autorizada"
        self.facade.visita_repo.atualizar(visita)
        self.facade.confirmar_entrada(resultado["id_visita"])

        with self.assertRaisesRegex(
            RegraDeNegocioException,
            "visitante já possui visita em andamento"
        ):
            self.facade.vincular_visita_unidade(
                self.visitante.id_visitante,
                "Bloco A - 102"
            )

    def test_data_hora_solicitacao(self):
        from datetime import datetime

        antes = datetime.now()

        resultado = self.facade.vincular_visita_unidade(
            self.visitante.id_visitante,
            "Bloco A - 101"
        )

        depois = datetime.now()

        visita = self.facade.visita_repo.buscar_por_id(
            resultado["id_visita"]
        )

        self.assertIsNotNone(visita.data_hora_solicitacao)

        self.assertGreaterEqual(
            visita.data_hora_solicitacao, antes
        )

        self.assertLessEqual(
            visita.data_hora_solicitacao, depois
        )

    def test_disparo_notificacao(self):
        resultado = self.facade.vincular_visita_unidade(
            self.visitante.id_visitante,
            "Bloco A - 101"
        )

        self.assertTrue(resultado["evento_disparado"])

        notificacao = self.facade.notificacao_mock.notificacoes.get(
            resultado["id_visita"]
        )

        self.assertIsNotNone(notificacao)
        self.assertEqual(notificacao["visitante"], "Maria Silva")
        self.assertEqual(notificacao["morador"], "Carlos Silva")

    def test_visitante_inexistente(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException,
            "visitante não encontrado"
        ):
            self.facade.vincular_visita_unidade(
                999,
                "Bloco A - 101"
            )

class TestUS04CasosLimite(unittest.TestCase):

    def setUp(self):
        self.facade = PortariaFacade()

    def test_nome_apenas_espacos(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException,
            "preenchimento obrigatório"
        ):
            self.facade.cadastrar_visitante(
                "   ", "12345678909", "1998-05-20"
            )

    def test_cpf_com_letras(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException,
            "formato inválido"
        ):
            self.facade.cadastrar_visitante(
                "Maria Silva",
                "ABC12345678909",
                "1998-05-20"
            )

    def test_cpf_com_excesso_de_digitos(self):
        with self.assertRaisesRegex(
            RegraDeNegocioException,
            "formato inválido"
        ):
            self.facade.cadastrar_visitante(
                "Maria Silva",
                "123456789090",
                "1998-05-20"
            )

    def test_data_valida_ano_bissexto(self):
        visitante = self.facade.cadastrar_visitante(
            "Maria Silva",
            "12345678909",
            "2000-02-29"
        )

        self.assertEqual(
            visitante.data_nascimento, "2000-02-29"
        )

    def test_cadastro_invalido_nao_salvo(self):
        with self.assertRaises(RegraDeNegocioException):
            self.facade.cadastrar_visitante(
                "Maria Silva",
                "12345678909",
                "2020-02-31"
            )

        self.assertIsNone(
            self.facade.buscar_visitante_por_cpf("12345678909")
        )

if __name__ == "__main__":
    unittest.main()
