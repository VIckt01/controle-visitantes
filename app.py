from flask import Flask, render_template, request, jsonify
from src.facade import PortariaFacade, RegraDeNegocioException

app = Flask(__name__)

facade = PortariaFacade.com_mysql()


@app.route("/", methods=["GET", "POST"])
def inicio():

    mensagem = None
    erros_cadastro = {}
    dados_cadastro = {}
    visitante = None

    unidades = facade.listar_unidades_ocupadas()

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

                visitante = facade.buscar_visitante_por_id(id_visitante)

                resultado = facade.vincular_visita_unidade(
                    id_visitante, unidade
                )

                if resultado["status_visita"] == "Autorizada":
                    mensagem = "Notificação simulada: entrada autorizada."
                elif resultado["status_visita"] == "Negada":
                    mensagem = "Notificação simulada: entrada negada."
                else:
                    mensagem = (
                        "Notificação enviada; aguardando resposta por até "
                        "180 segundos."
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

@app.route("/api/solicitacoes")
def listar_solicitacoes():

    return jsonify(facade.listar_solicitacoes())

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
