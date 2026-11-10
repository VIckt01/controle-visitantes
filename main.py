from src.facade import PortariaFacade, RegraDeNegocioException


if __name__ == "__main__":
    facade = PortariaFacade()

    print("--- TESTE DE CADASTRO E BUSCA DE VISITANTE (US-04.1 e US-04.2) ---")
    try:
        vis1 = facade.cadastrar_visitante("Maria Silva", "12345678909", "1998-05-20")
        print(f"Sucesso! Visitante cadastrado: ID {vis1.id_visitante} - {vis1.nome_completo}")
    except RegraDeNegocioException as e:
        print(f"Erro de negócio: {e}")

    try:
        busca = facade.buscar_visitante_por_cpf("12345678909")
        print(f"Busca por CPF realizada com sucesso: {busca.nome_completo}")
    except RegraDeNegocioException as e:
        print(f"Erro de negócio: {e}")

    print("\n--- TESTE DE VINCULAÇÃO À UNIDADE (US-04.3) ---")
    try:
        resultado = facade.vincular_visita_unidade(vis1.id_visitante, "Bloco A - 101")
        print(f"Visita vinculada com sucesso: {resultado}")
    except RegraDeNegocioException as e:
        print(f"Erro de negócio: {e}")

    print("\n--- TESTE DE TENTATIVA DE DUPLICIDADE (US-04.2 - AC2) ---")
    try:
        facade.cadastrar_visitante("Outro Nome", "12345678909", "2000-01-01")
    except RegraDeNegocioException as e:
        print(f"Bloqueio correto funcionou: {e}")
