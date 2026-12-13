/* Front-end da previsão de SLA: preenche o formulário e consulta a API. */

const URL_API = "http://127.0.0.1:29580";
const CAMPOS_COM_OPCOES = ["canal_contato", "local", "categoria", "subcategoria", "grupo_atendimento"];

const formulario = document.getElementById("form-chamado");
const botao = document.getElementById("botao-prever");
const painelResultado = document.getElementById("resultado");

/* Exibe o painel de resultado. O texto entra por textContent, nunca como HTML. */
function mostrarResultado(tipo, titulo, descricao) {
  painelResultado.className = `resultado resultado--${tipo}`;
  painelResultado.replaceChildren();

  const elementoTitulo = document.createElement("h2");
  elementoTitulo.textContent = titulo;
  const elementoDescricao = document.createElement("p");
  elementoDescricao.textContent = descricao;

  painelResultado.append(elementoTitulo, elementoDescricao);
  painelResultado.hidden = false;
}

/* Preenche um <select> com a lista de valores recebida da API. */
function preencherSelect(idCampo, valores) {
  const select = document.getElementById(idCampo);
  const opcoes = valores.map((valor) => new Option(valor, valor));
  select.replaceChildren(...opcoes);
}

/* Devolve a data e hora atuais no formato aceito por <input type="datetime-local">. */
function dataHoraAtual() {
  const agora = new Date();
  agora.setMinutes(agora.getMinutes() - agora.getTimezoneOffset());
  return agora.toISOString().slice(0, 16);
}

/* Busca na API os valores que o modelo conhece para cada campo de seleção. */
async function carregarOpcoes() {
  try {
    const resposta = await fetch(`${URL_API}/opcoes`);
    if (!resposta.ok) throw new Error(`status ${resposta.status}`);
    const opcoes = await resposta.json();
    CAMPOS_COM_OPCOES.forEach((campo) => preencherSelect(campo, opcoes[campo]));
  } catch (erro) {
    console.error(erro);
    mostrarResultado("erro", "API indisponível",
      `Não foi possível carregar as opções. Verifique se o back-end está rodando em ${URL_API}.`);
  }
}

/* Lê o formulário e monta o corpo esperado pela rota /predicao. */
function lerChamado() {
  const dados = Object.fromEntries(new FormData(formulario));
  return {
    ...dados,
    impacto: Number(dados.impacto),
    urgencia: Number(dados.urgencia),
    data_abertura: `${dados.data_abertura}:00`,
  };
}

/* Envia o chamado para a API e exibe a predição. */
async function prever(evento) {
  evento.preventDefault();
  if (!formulario.reportValidity()) return;

  botao.disabled = true;
  try {
    const resposta = await fetch(`${URL_API}/predicao`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(lerChamado()),
    });
    if (!resposta.ok) throw new Error(`status ${resposta.status}`);

    const predicao = await resposta.json();
    if (predicao.estourou_sla) {
      mostrarResultado("risco", predicao.resultado,
        "O modelo prevê que este chamado não será resolvido no prazo. Vale priorizar ou escalar.");
    } else {
      mostrarResultado("ok", predicao.resultado,
        "O modelo prevê que este chamado será resolvido no prazo combinado.");
    }
  } catch (erro) {
    console.error(erro);
    mostrarResultado("erro", "Não foi possível prever", "Confira os dados informados e tente novamente.");
  } finally {
    botao.disabled = false;
  }
}

document.getElementById("data_abertura").value = dataHoraAtual();
formulario.addEventListener("submit", prever);
carregarOpcoes();
