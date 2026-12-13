"""Schemas de entrada e saída das rotas da API."""
from datetime import datetime
from typing import List

from pydantic import BaseModel, Field

TAMANHO_MAXIMO_TEXTO = 60


class ChamadoSchema(BaseModel):
    """Dados de um chamado no momento da abertura."""

    canal_contato: str = Field(..., min_length=1, max_length=TAMANHO_MAXIMO_TEXTO, examples=["Telefone"])
    local: str = Field(..., min_length=1, max_length=TAMANHO_MAXIMO_TEXTO, examples=["Local 143"])
    categoria: str = Field(..., min_length=1, max_length=TAMANHO_MAXIMO_TEXTO, examples=["Categoria 55"])
    subcategoria: str = Field(..., min_length=1, max_length=TAMANHO_MAXIMO_TEXTO, examples=["Subcategoria 170"])
    grupo_atendimento: str = Field(..., min_length=1, max_length=TAMANHO_MAXIMO_TEXTO, examples=["Grupo 56"])
    impacto: int = Field(..., ge=1, le=3, description="1 = alto, 2 = médio, 3 = baixo", examples=[2])
    urgencia: int = Field(..., ge=1, le=3, description="1 = alta, 2 = média, 3 = baixa", examples=[2])
    data_abertura: datetime = Field(..., description="Data e hora de abertura do chamado",
                                    examples=["2026-12-07T09:30:00"])


class PredicaoSchema(BaseModel):
    """Resultado da predição para um chamado."""

    estourou_sla: bool = Field(..., description="True se o modelo prevê estouro do SLA")
    resultado: str = Field(..., examples=["Risco de estourar o SLA"])


class OpcoesSchema(BaseModel):
    """Valores aceitos em cada atributo categórico do chamado."""

    canal_contato: List[str]
    local: List[str]
    categoria: List[str]
    subcategoria: List[str]
    grupo_atendimento: List[str]


class ErroSchema(BaseModel):
    """Mensagem de erro devolvida pela API."""

    mensagem: str
