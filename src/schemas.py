"""Contratos de saída (Pydantic v2) de cada agente A1–A5.

Reflete fielmente os JSON Schemas dos docs (docs/03-prompts/*). Saída de LLM
fora do schema é retentada pelo wrapper de LLM (até MAX_RETRIES_SCHEMA) e,
persistindo a falha, o caso vai para análise humana.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


# --- A1 — Buscador de Regras ------------------------------------------------
class Fonte(BaseModel):
    url: str
    data: str  # ISO 8601 (YYYY-MM-DD) — data de publicação da regra


class RegrasOut(BaseModel):
    pais: str
    tipo_visto: str
    requisitos: list[str]
    documentos_obrigatorios: list[str]
    fontes: list[Fonte] = Field(default_factory=list)
    # Dicas extraídas das transcrições do YouTube (contexto humano, peso menor).
    dicas: list[str] = Field(default_factory=list)
    status: Literal["ok", "regra_nao_localizada"] = "ok"


# --- A2 — Analisador de Perfil ----------------------------------------------
class FlagRisco(BaseModel):
    tipo: str
    evidencia: str


class PerfilOut(BaseModel):
    pessoais: dict = Field(default_factory=dict)
    financeiro: dict = Field(default_factory=dict)
    lacos: list[dict] = Field(default_factory=list)
    viagens: list[dict] = Field(default_factory=list)
    flags_risco: list[FlagRisco] = Field(default_factory=list)


# --- A4 — Revisor de Documentos ---------------------------------------------
class DocStatus(BaseModel):
    doc: str
    presente: bool | Literal["ilegivel"]
    valido: bool | None = None
    validade: str | None = None
    observacao: str = ""


class DocumentosOut(BaseModel):
    documentos: list[DocStatus] = Field(default_factory=list)


# --- A3 — Avaliador de Elegibilidade ----------------------------------------
class Veredito(str, Enum):
    APROVADO = "aprovado"
    REPROVADO = "reprovado"
    ANALISE_HUMANA = "analise_humana"


class ChecagemRegra(BaseModel):
    """Item estruturado que o LLM devolve; o score é calculado em Python."""

    regra: str
    status: Literal["atendida", "nao_atendida", "nao_verificavel"]
    peso: int = Field(ge=0, le=100)
    bloqueante: bool = False
    nota: str = ""


class AvaliacaoLLM(BaseModel):
    """Saída crua do LLM do A3 — vira ParecerOut após o cálculo do score."""

    checagens: list[ChecagemRegra]
    motivos: list[str] = Field(default_factory=list)


class ParecerOut(BaseModel):
    score: int = Field(ge=0, le=100)
    veredito: Veredito
    motivos: list[str] = Field(default_factory=list)
    pendencias: list[str] = Field(default_factory=list)
    confianca: float = Field(ge=0.0, le=1.0)


# --- A5 — Comunicador ao Cliente --------------------------------------------
class MensagemOut(BaseModel):
    idioma: str = "pt-BR"
    mensagem: str
    proximos_passos: list[str] = Field(default_factory=list)
