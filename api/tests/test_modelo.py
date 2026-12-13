"""Teste de desempenho do modelo embarcado.

Garante que o modelo em api/ml atende aos requisitos mínimos de desempenho no conjunto
de teste (holdout). Se o arquivo do modelo for substituído por um modelo pior, este
teste falha e a implantação deve ser barrada.

Requisitos (classe positiva = chamado que estourou o SLA):
- F1 >= 0,58: equilíbrio mínimo entre encontrar estouros e não gerar alarmes falsos;
- recall >= 0,60: o modelo deve apontar ao menos 6 em cada 10 chamados que estouram;
- precisão >= 0,52: mais da metade dos alertas emitidos deve se confirmar;
- acurácia >= 0,66: acima do piso de 0,634 obtido ao prever sempre "dentro do SLA".
"""
import pytest
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

REQUISITOS = [
    ("F1", f1_score, 0.58),
    ("recall", recall_score, 0.60),
    ("precisão", precision_score, 0.52),
    ("acurácia", accuracy_score, 0.66),
]


@pytest.fixture(scope="module")
def previsoes(modelo, dados_teste):
    """Previsões do modelo para os chamados do conjunto de teste."""
    atributos, _ = dados_teste
    return modelo.predict(atributos)


@pytest.mark.parametrize("nome, metrica, minimo", REQUISITOS, ids=[r[0] for r in REQUISITOS])
def test_modelo_atende_requisito_de_desempenho(nome, metrica, minimo, previsoes, dados_teste):
    _, classes_reais = dados_teste

    valor = metrica(classes_reais, previsoes)

    assert valor >= minimo, f"{nome} de {valor:.3f} está abaixo do mínimo exigido ({minimo:.2f})"


def test_modelo_preve_as_duas_classes(previsoes):
    assert set(previsoes) == {0, 1}, "O modelo deveria prever tanto chamados no prazo quanto estouros"
