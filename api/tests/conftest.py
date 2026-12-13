"""Configuração compartilhada dos testes: caminho da API e fixtures."""
import sys
from pathlib import Path

import pandas as pd
import pytest

PASTA_API = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PASTA_API))

from preditor import carregar_modelo  # noqa: E402

CAMINHO_TESTE = PASTA_API / "ml" / "chamados_teste.csv"
ALVO = "estourou_sla"


@pytest.fixture(scope="session")
def modelo():
    """Modelo embarcado na aplicação."""
    return carregar_modelo()


@pytest.fixture(scope="session")
def dados_teste():
    """Conjunto de teste (holdout) exportado pelo notebook: atributos e classe real."""
    chamados = pd.read_csv(CAMINHO_TESTE)
    return chamados.drop(columns=ALVO), chamados[ALVO]
