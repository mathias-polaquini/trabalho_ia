"""A3 — Avaliador de Elegibilidade.

Cruza REGRAS (A1) × PERFIL (A2) × DOCUMENTOS (A4). O LLM local (Ollama) produz uma
lista estruturada de checagens (atendida / nao_atendida / nao_verificavel) com
peso e flag bloqueante extraídos da tabela de pesos das regras. O SCORE e o
VEREDITO são calculados em Python (determinístico). O A3 nunca decide sozinho em
faixa ambígua — devolve analise_humana.
"""

from __future__ import annotations

import json

from src import audit, config, llm
from src.rag import retriever
from src.schemas import (
    AvaliacaoLLM,
    DocumentosOut,
    ParecerOut,
    PerfilOut,
    RegrasOut,
    Veredito,
)

SYSTEM = """Você é AgenteAvaliador. Recebe REGRAS (com tabela de pesos), PERFIL e
DOCUMENTOS. Para cada regra da tabela de pesos, devolva uma checagem:
- status: "atendida" se o perfil/documentos satisfazem; "nao_atendida" se violam;
  "nao_verificavel" se faltam dados para checar.
- peso e bloqueante: copie EXATAMENTE da tabela de pesos das regras.
- nota: justificativa curta citando a evidência.
Liste também 'motivos' (frases curtas para a analista). Não calcule score."""


def _calcular(av: AvaliacaoLLM, pendencias_docs: list[str]) -> ParecerOut:
    score = 100
    bloqueio = False
    pendencias = list(pendencias_docs)
    nao_verif = 0

    for c in av.checagens:
        if c.status == "nao_atendida":
            score -= c.peso
            if c.bloqueante:
                bloqueio = True
        elif c.status == "nao_verificavel":
            nao_verif += 1
            pendencias.append(c.nota or c.regra)

    score = max(0, min(100, score))

    total = max(1, len(av.checagens))
    confianca = 0.95 - 0.15 * (nao_verif / total)
    if pendencias_docs:
        confianca -= 0.1
    confianca = round(max(0.0, min(1.0, confianca)), 2)

    # Gates (docs/03-prompts/A3 + hard gates do CLAUDE.md).
    if bloqueio:
        veredito = Veredito.REPROVADO
    elif score >= 80 and confianca >= 0.9 and not pendencias:
        veredito = Veredito.APROVADO
    else:
        veredito = Veredito.ANALISE_HUMANA

    return ParecerOut(score=score, veredito=veredito, motivos=av.motivos,
                      pendencias=pendencias, confianca=confianca)


def avaliar_elegibilidade(
    pais: str,
    tipo_visto: str,
    regras: RegrasOut,
    perfil: PerfilOut,
    documentos: DocumentosOut,
    dossie_id: str = "-",
) -> ParecerOut:
    # Recupera a tabela de pesos (regra oficial) para o LLM copiar pesos/bloqueante.
    chunks = retriever.retrieve(
        f"tabela de pesos do score visto {tipo_visto} {pais}",
        pais=pais, tipo_visto=tipo_visto, categoria=config.CAT_REGRA, k=config.TOP_K_PADRAO,
    )
    contexto_pesos = "\n".join(c["text"] for c in chunks)

    pendencias_docs = [
        d.doc for d in documentos.documentos if d.presente is False or d.presente == "ilegivel"
    ]

    user = (
        f"País: {pais} | Tipo: {tipo_visto}\n\n"
        f"=== REGRAS (tabela de pesos) ===\n{contexto_pesos}\n\n"
        f"=== REQUISITOS (A1) ===\n{json.dumps(regras.model_dump(), ensure_ascii=False)}\n\n"
        f"=== PERFIL (A2) ===\n{json.dumps(perfil.model_dump(), ensure_ascii=False)}\n\n"
        f"=== DOCUMENTOS (A4) ===\n{json.dumps(documentos.model_dump(), ensure_ascii=False)}"
    )

    avaliacao = llm.chamar_json(
        system=SYSTEM, user=user, modelo_saida=AvaliacaoLLM,
        dossie_id=dossie_id, agente="A3", modelo=config.MODELO_RACIOCINIO,
    )
    parecer = _calcular(avaliacao, pendencias_docs)
    audit.registrar(dossie_id=dossie_id, agente="A3", evento="avaliacao",
                    output=parecer.model_dump())
    return parecer
