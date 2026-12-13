"""API que serve o modelo de previsão de estouro de SLA em chamados de TI."""
from flask import redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag

from preditor import COLUNAS_CATEGORICAS, carregar_modelo, listar_opcoes, prever_estouro
from schemas import ChamadoSchema, ErroSchema, OpcoesSchema, PredicaoSchema

RESULTADO_ESTOURO = "Risco de estourar o SLA"
RESULTADO_NO_PRAZO = "Deve ser resolvido dentro do SLA"

info = Info(title="API de previsão de SLA de chamados", version="1.0.0")
app = OpenAPI(__name__, info=info)
CORS(app)

home_tag = Tag(name="Documentação", description="Documentação da API (Swagger, Redoc ou RapiDoc)")
predicao_tag = Tag(name="Predição", description="Previsão de estouro de SLA de um chamado")


@app.get("/", tags=[home_tag])
def home():
    """Redireciona para a documentação da API."""
    return redirect("/openapi")


@app.get("/opcoes", tags=[predicao_tag], responses={200: OpcoesSchema})
def obter_opcoes():
    """Lista os valores de cada atributo categórico do chamado, do mais frequente para o menos frequente."""
    return listar_opcoes(), 200


@app.post("/predicao", tags=[predicao_tag], responses={200: PredicaoSchema, 400: ErroSchema})
def prever(body: ChamadoSchema):
    """Prevê se um chamado vai estourar o SLA a partir dos dados da abertura."""
    chamado = body.model_dump(include=set(COLUNAS_CATEGORICAS) | {"impacto", "urgencia"})
    try:
        estourou = prever_estouro(carregar_modelo(), chamado, body.data_abertura)
    except Exception:  # erro inesperado do modelo: não expor detalhes internos ao cliente
        app.logger.exception("Falha ao executar a predição")
        return {"mensagem": "Não foi possível realizar a predição."}, 400

    resultado = RESULTADO_ESTOURO if estourou else RESULTADO_NO_PRAZO
    return {"estourou_sla": estourou, "resultado": resultado}, 200
