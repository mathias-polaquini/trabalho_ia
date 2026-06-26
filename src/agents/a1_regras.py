"""A1 — Buscador de Regras.

No MVP, A1 consulta APENAS o RAG local (sem web search): regras oficiais
pré-curadas + dicas de YouTube. Um LLM sintetiza o contexto recuperado no
contrato RegrasOut. Se nenhuma regra oficial for localizada, devolve
status=regra_nao_localizada (gate humano).
"""

from __future__ import annotations

from src import config, llm
from src.rag import retriever
from src.schemas import RegrasOut

SYSTEM = """Você é AgenteBuscadorDeRegras, especialista em requisitos de vistos.
Use APENAS o CONTEXTO fornecido (regras oficiais pré-curadas + dicas de canais).
Não invente regras. Separe claramente:
- requisitos e documentos_obrigatorios -> SOMENTE das regras oficiais;
- dicas -> SOMENTE das dicas de YouTube (contexto humano de apoio).
Registre as fontes oficiais (url e data) presentes no contexto."""


def buscar_regras(
    pais: str = config.PAIS_PADRAO,
    tipo_visto: str = "B2",
    query: str | None = None,
    dossie_id: str = "-",
) -> RegrasOut:
    consulta = query or f"requisitos e documentos do visto {tipo_visto} para {pais}"

    regras = retriever.retrieve(consulta, pais=pais, tipo_visto=tipo_visto,
                                categoria=config.CAT_REGRA, k=config.TOP_K_PADRAO)
    dicas = retriever.retrieve(consulta, pais=pais, tipo_visto=tipo_visto,
                               categoria=config.CAT_DICA, k=config.TOP_K_PADRAO)

    if not regras:
        return RegrasOut(pais=pais, tipo_visto=tipo_visto, requisitos=[],
                         documentos_obrigatorios=[], status="regra_nao_localizada")

    ctx_regras = "\n\n".join(f"[{c['source']}] {c['text']}" for c in regras)
    ctx_dicas = "\n\n".join(f"[{c['source']}] {c['text']}" for c in dicas) or "(sem dicas)"
    user = (
        f"País: {pais} | Tipo de visto: {tipo_visto}\n\n"
        f"=== REGRAS OFICIAIS (contexto) ===\n{ctx_regras}\n\n"
        f"=== DICAS DE YOUTUBE (contexto) ===\n{ctx_dicas}"
    )
    return llm.chamar_json(
        system=SYSTEM, user=user, modelo_saida=RegrasOut,
        dossie_id=dossie_id, agente="A1", modelo=config.MODELO_RACIOCINIO,
    )
