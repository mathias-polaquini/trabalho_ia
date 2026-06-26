"""Valida os contratos Pydantic dos agentes (espelho dos JSON Schemas dos docs)."""

import pytest
from pydantic import ValidationError

from src.schemas import (
    DocumentosOut,
    MensagemOut,
    ParecerOut,
    PerfilOut,
    RegrasOut,
    Veredito,
)


def test_regras_out_minimo():
    r = RegrasOut(pais="US", tipo_visto="B2", requisitos=["passaporte válido"],
                  documentos_obrigatorios=["passaporte"])
    assert r.status == "ok"
    assert r.dicas == []


def test_parecer_score_limites():
    with pytest.raises(ValidationError):
        ParecerOut(score=140, veredito=Veredito.APROVADO, confianca=0.9)
    with pytest.raises(ValidationError):
        ParecerOut(score=50, veredito=Veredito.ANALISE_HUMANA, confianca=1.5)


def test_parecer_veredito_enum():
    p = ParecerOut(score=78, veredito="analise_humana", confianca=0.72)
    assert p.veredito == Veredito.ANALISE_HUMANA


def test_perfil_e_documentos_default():
    assert PerfilOut().flags_risco == []
    assert DocumentosOut().documentos == []


def test_mensagem_default_idioma():
    m = MensagemOut(mensagem="Olá!")
    assert m.idioma == "pt-BR"
