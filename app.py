from flask import Flask, render_template, request, jsonify
from src.facade import PortariaFacade, RegraDeNegocioException

app = Flask(__name__)

facade = PortariaFacade()


@app.route("/", methods=["GET", "POST"])
def inicio():

    mensagem = None
    erros_cadastro = {}
    dados_cadastro = {}
    visitante = None

    unidades = {
        unidade: facade.morador_mock.simular_busca_responsavel(unidade)
        for unidade in sorted(facade.unidade_mock.unidades_ocupadas)
    }

    if request.method == "POST":

        acao = request.form.get("acao")

        try:
            if acao == "cadastrar":

                dados_cadastro = request.form.to_dict()
                visitante = facade.cadastrar_visitante(
                    request.form.get("nome", ""),
                    request.form.get("cpf", ""),
                    request.form.get("data_nascimento", "")
                )

                mensagem = "Visitante cadastrado com sucesso!"
                dados_cadastro = {}

            elif acao == "buscar":

                visitante = facade.buscar_visitante_por_cpf(
                    request.form.get("cpf", "")
                )

                if visitante:
                    mensagem = "Visitante encontrado!"
                else:
                    mensagem = "Visitante não encontrado."

            elif acao == "vincular":

                id_visitante = request.form.get(
                    "id_visitante", type=int
                )

                unidade = request.form.get("unidade", "")

                visitante = facade.visitante_repo.buscar_por_id(
                    id_visitante
                )

                resultado = facade.vincular_visita_unidade(
                    id_visitante, unidade
                )

                mensagem = (
                    "Solicitação enviada com sucesso para "
                    + resultado["morador_responsavel"]
                )

        except RegraDeNegocioException as erro:
            mensagem = str(erro)
            if acao == "cadastrar" and erro.campo:
                erros_cadastro[erro.campo] = str(erro)

    return render_template(
        "portaria.html",
        mensagem=mensagem,
        visitante=visitante,
        unidades=unidades,
        erros_cadastro=erros_cadastro,
        dados_cadastro=dados_cadastro
    )

@app.route("/morador", methods=["GET", "POST"])
def painel_morador():

    mensagem = None

    if request.method == "POST":

        id_visita = request.form.get("id_visita", type=int)
        acao = request.form.get("acao")

        try:
            if acao == "autorizar":
                resultado = facade.autorizar_entrada(id_visita)
                mensagem = resultado["alerta"]

            elif acao == "negar":
                resultado = facade.negar_entrada(id_visita)
                mensagem = resultado["alerta"]

        except RegraDeNegocioException as erro:
            mensagem = str(erro)

    notificacoes = list(
        facade.notificacao_mock.notificacoes.values()
    )

    for notificacao in notificacoes:
        facade.verificar_tempo_limite(notificacao["id_visita"])

    return render_template(
        "morador.html",
        notificacoes=notificacoes,
        mensagem=mensagem
    )

@app.route("/api/solicitacoes")
def listar_solicitacoes():

    solicitacoes = []

    for notificacao in list(
        facade.notificacao_mock.notificacoes.values()
    ):

        id_visita = notificacao["id_visita"]

        facade.verificar_tempo_limite(id_visita)

        visita = facade.visita_repo.buscar_por_id(id_visita)
        
        if visita.status_visita == "Ausente":
            continue

        solicitacoes.append({
            "id_visita": id_visita,
            "visitante": notificacao["visitante"],
            "morador": notificacao["morador"],
            "unidade": visita.id_unidade,
            "status": visita.status_visita,
            "segundos_restantes":
                facade.notificacao_mock.segundos_restantes(
                    id_visita
                ) if visita.status_visita == "Solicitada" else None
        })

    return jsonify(solicitacoes)

@app.route("/api/confirmar-entrada/<int:id_visita>", methods=["POST"])
def confirmar_entrada(id_visita):

    try:
        resultado = facade.confirmar_entrada(id_visita)
        return jsonify(resultado)

    except RegraDeNegocioException as erro:
        return jsonify({"erro": str(erro)}), 400

@app.route("/api/visitantes-presentes")
def visitantes_presentes():

    return jsonify(
        facade.listar_visitantes_presentes()
    )

@app.route("/api/registrar-saida/<int:id_visita>", methods=["POST"])
def registrar_saida(id_visita):

    try:
        resultado = facade.registrar_saida(id_visita)
        return jsonify(resultado)

    except RegraDeNegocioException as erro:
        return jsonify({"erro": str(erro)}), 400

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
