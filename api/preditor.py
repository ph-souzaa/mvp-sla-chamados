"""Carga do modelo de machine learning e predição de estouro de SLA."""
import json
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Dict, List

import joblib
import pandas as pd

PASTA_ML = Path(__file__).parent / "ml"
CAMINHO_MODELO = PASTA_ML / "modelo_sla_chamados.pkl"
CAMINHO_OPCOES = PASTA_ML / "opcoes_formulario.json"

COLUNAS_CATEGORICAS = ["canal_contato", "local", "categoria", "subcategoria", "grupo_atendimento"]
COLUNAS_NUMERICAS = ["impacto", "urgencia", "hora_abertura", "dia_semana"]
COLUNAS_MODELO = COLUNAS_CATEGORICAS + COLUNAS_NUMERICAS


@lru_cache(maxsize=1)
def carregar_modelo(caminho: Path = CAMINHO_MODELO):
    """Carrega o pipeline treinado do disco (uma única vez por processo)."""
    return joblib.load(caminho)


def montar_atributos(chamado: Dict, data_abertura: datetime) -> pd.DataFrame:
    """Converte os dados de um chamado para o formato de colunas usado no treino."""
    atributos = dict(chamado)
    atributos["hora_abertura"] = data_abertura.hour
    atributos["dia_semana"] = data_abertura.weekday()
    return pd.DataFrame([atributos])[COLUNAS_MODELO]


def prever_estouro(modelo, chamado: Dict, data_abertura: datetime) -> bool:
    """Informa se o modelo prevê que o chamado vai estourar o SLA."""
    atributos = montar_atributos(chamado, data_abertura)
    return bool(modelo.predict(atributos)[0] == 1)


@lru_cache(maxsize=1)
def listar_opcoes(caminho: Path = CAMINHO_OPCOES) -> Dict[str, List[str]]:
    """Lista os valores de cada atributo categórico, do mais frequente para o menos frequente."""
    with open(caminho, encoding="utf-8") as arquivo:
        return json.load(arquivo)
