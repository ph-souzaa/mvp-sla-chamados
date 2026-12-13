"""Testes das rotas da API."""
import pytest

from app import app

CHAMADO_VALIDO = {
    "canal_contato": "Telefone",
    "local": "Local 143",
    "categoria": "Categoria 55",
    "subcategoria": "Subcategoria 170",
    "grupo_atendimento": "Grupo 56",
    "impacto": 2,
    "urgencia": 2,
    "data_abertura": "2026-12-07T09:30:00",
}


@pytest.fixture
def cliente():
    return app.test_client()


def test_predicao_devolve_resultado(cliente):
    resposta = cliente.post("/predicao", json=CHAMADO_VALIDO)

    assert resposta.status_code == 200
    corpo = resposta.get_json()
    assert isinstance(corpo["estourou_sla"], bool)
    assert corpo["resultado"]


def test_predicao_rejeita_impacto_invalido(cliente):
    resposta = cliente.post("/predicao", json={**CHAMADO_VALIDO, "impacto": 9})

    assert resposta.status_code == 422


def test_opcoes_lista_valores_dos_campos(cliente):
    resposta = cliente.get("/opcoes")

    assert resposta.status_code == 200
    assert resposta.get_json()["canal_contato"][0] == "Telefone"
