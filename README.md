# Previsão de estouro de SLA em chamados de TI

MVP da disciplina **Engenharia de Sistemas de Software Inteligentes** (Pós-graduação em Engenharia de Software, PUC-Rio).

O projeto treina um modelo de machine learning que, **no momento da abertura de um chamado**, prevê se ele vai
**estourar o SLA**, e disponibiliza esse modelo em uma aplicação full stack simples.

- **Dataset:** [Incident management process enriched event log](https://archive.ics.uci.edu/dataset/498/incident+management+process+enriched+event+log)
  (UCI), log real e anonimizado de quase 25 mil chamados de uma ferramenta ServiceNow.
- **Modelo final:** SVM (kernel RBF) em um pipeline do Scikit-Learn. No conjunto de teste: F1 de 0,62, recall de
  67% e acurácia de 70% (piso de 63%).

## Vídeo de apresentação

Assista no YouTube: <https://youtu.be/gjpJapWeANE> (2min28s)

O mesmo vídeo está no repositório, em [video/apresentacao_mvp.mp4](video/apresentacao_mvp.mp4).

## Estrutura

```
notebook/MVP_SLA_Chamados.ipynb   notebook (Colab) com todo o processo de criação do modelo
dados/incident_event_log.zip      dataset original da UCI, lido pelo notebook via URL raw
video/apresentacao_mvp.mp4        vídeo de apresentação
api/                              back-end Flask que carrega o modelo e expõe a predição
  app.py                          rotas da API
  preditor.py                     carga do modelo e predição
  schemas.py                      validação de entrada e saída
  ml/modelo_sla_chamados.pkl      modelo exportado pelo notebook
  ml/chamados_teste.csv           conjunto de teste (holdout) exportado pelo notebook
  ml/opcoes_formulario.json       valores dos campos de seleção, exportados pelo notebook
  tests/test_modelo.py            teste de desempenho do modelo (PyTest)
  tests/test_api.py               testes das rotas
front/                            front-end (HTML, CSS e JavaScript puros)
```

## Notebook

[Abrir o notebook no Google Colab](https://colab.research.google.com/github/ph-souzaa/mvp-sla-chamados/blob/main/notebook/MVP_SLA_Chamados.ipynb)
e usar **Ambiente de execução > Executar tudo**. O dataset é lido da URL raw deste repositório, sem configuração. A execução completa leva alguns minutos, a maior parte
na otimização do SVM.

## Como executar a aplicação

Requer Python 3.9 ou superior.

**1. Back-end**

```bash
cd api
python3 -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
flask run --port 29580
```

A documentação (Swagger) fica em <http://127.0.0.1:29580/openapi>.

**2. Front-end**

Com o back-end rodando, abra o arquivo `front/index.html` no navegador. Preencha os dados do chamado e clique em
**Prever**: o resultado aparece logo abaixo do formulário.

> O front-end chama a API em `http://127.0.0.1:29580`. Para usar outra porta, altere a constante `URL_API` em
> `front/scripts.js`.

## Rotas da API

| Método | Rota | Descrição |
|---|---|---|
| GET | `/opcoes` | valores de cada campo de seleção, do mais frequente para o menos frequente |
| POST | `/predicao` | recebe os dados de abertura do chamado e devolve a predição |

Exemplo:

```bash
curl -X POST http://127.0.0.1:29580/predicao -H "Content-Type: application/json" -d '{
  "canal_contato": "Telefone", "local": "Local 143", "categoria": "Categoria 23",
  "subcategoria": "Subcategoria 3", "grupo_atendimento": "Grupo 20",
  "impacto": 2, "urgencia": 1, "data_abertura": "2026-12-02T14:00:00"
}'
```

```json
{"estourou_sla": true, "resultado": "Risco de estourar o SLA"}
```

## Teste automatizado do modelo

```bash
cd api
pytest -v
```

`tests/test_modelo.py` carrega o modelo de `api/ml` e o avalia no conjunto de teste. O teste falha se o modelo não
atingir os requisitos mínimos abaixo (classe positiva = chamado que estourou o SLA), o que impede a implantação de
um modelo substituto com desempenho inferior.

| Métrica | Mínimo exigido | Modelo atual |
|---|---|---|
| F1 | 0,58 | 0,62 |
| Recall | 0,60 | 0,67 |
| Precisão | 0,52 | 0,58 |
| Acurácia | 0,66 | 0,70 |

## Substituindo o modelo

1. Execute o notebook e baixe `modelo_sla_chamados.pkl`, `chamados_teste.csv` e `opcoes_formulario.json`.
2. Copie os três arquivos para `api/ml/`.
3. Rode `pytest`. Só implante se todos os testes passarem.

O modelo deste repositório foi exportado com **scikit-learn 1.6.1**, a mesma versão fixada em
`api/requirements.txt`. Ao exportar um novo modelo com outra versão, ajuste a versão no `requirements.txt`.

## Segurança e privacidade

A reflexão completa sobre anonimização, minimização de dados e segurança da aplicação está na seção 12 do notebook.
Em resumo: o dataset é pseudonimizado na origem, identificadores de pessoas não entram no modelo, a data de
abertura é generalizada para hora e dia da semana, e a API valida todas as entradas.
