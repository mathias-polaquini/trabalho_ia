"""Testa o cálculo determinístico de score/veredito do A3 (sem LLM)."""

from src.agents.a3_avaliador import _calcular
from src.schemas import AvaliacaoLLM, ChecagemRegra, Veredito


def _av(checagens):
    return AvaliacaoLLM(checagens=checagens, motivos=["ok"])


def test_aprovado_seco():
    av = _av([
        ChecagemRegra(regra="passaporte", status="atendida", peso=30, bloqueante=True),
        ChecagemRegra(regra="financeiro", status="atendida", peso=25),
        ChecagemRegra(regra="vinculo", status="atendida", peso=20),
        ChecagemRegra(regra="proposito", status="atendida", peso=15),
        ChecagemRegra(regra="historico", status="atendida", peso=10),
    ])
    p = _calcular(av, pendencias_docs=[])
    assert p.score == 100
    assert p.confianca >= 0.9
    assert p.veredito == Veredito.APROVADO


def test_bloqueante_reprova():
    av = _av([
        ChecagemRegra(regra="passaporte", status="nao_atendida", peso=30, bloqueante=True),
        ChecagemRegra(regra="financeiro", status="atendida", peso=25),
    ])
    p = _calcular(av, pendencias_docs=[])
    assert p.veredito == Veredito.REPROVADO
    assert p.score == 70


def test_nao_verificavel_vira_humano():
    av = _av([
        ChecagemRegra(regra="passaporte", status="atendida", peso=30, bloqueante=True),
        ChecagemRegra(regra="financeiro", status="nao_verificavel", peso=25,
                      nota="renda ausente"),
    ])
    p = _calcular(av, pendencias_docs=[])
    assert "renda ausente" in p.pendencias
    assert p.confianca < 0.9
    assert p.veredito == Veredito.ANALISE_HUMANA


def test_pendencia_de_documento_segura_para_humano():
    av = _av([
        ChecagemRegra(regra="passaporte", status="atendida", peso=30, bloqueante=True),
        ChecagemRegra(regra="financeiro", status="atendida", peso=25),
        ChecagemRegra(regra="vinculo", status="atendida", peso=20),
        ChecagemRegra(regra="proposito", status="atendida", peso=15),
        ChecagemRegra(regra="historico", status="atendida", peso=10),
    ])
    p = _calcular(av, pendencias_docs=["foto_5x5"])
    assert p.score == 100
    assert "foto_5x5" in p.pendencias
    # Score alto, mas pendência de doc impede aprovação seca.
    assert p.veredito == Veredito.ANALISE_HUMANA
