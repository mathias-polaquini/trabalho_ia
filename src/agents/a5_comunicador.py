"""A5 — Comunicador ao Cliente.

Transforma o parecer técnico (A3) em mensagem cordial para o solicitante, no
idioma dele, com próximos passos. Nunca revela o JSON interno do A3 nem promete
aprovação/prazo final. Mensagens fora do pt-BR exigem revisão humana (Camila).
"""

from __future__ import annotations

import json

from src import config, llm
from src.schemas import MensagemOut, ParecerOut

SYSTEM = """Você é AgenteComunicador. Recebe um parecer técnico e escreve uma
mensagem clara e cordial ao cliente, no idioma pedido, com próximos passos
objetivos. Regras: tom cordial e sem jargão; no máximo 3 parágrafos; JAMAIS
revele o JSON interno, o score ou termos técnicos do parecer; JAMAIS prometa
aprovação ou prazo final. Se houver pendências, oriente como resolvê-las."""


def comunicar_cliente(
    parecer: ParecerOut, idioma: str = "pt-BR", canal: str = "portal", dossie_id: str = "-"
) -> MensagemOut:
    # Resumo seguro do parecer (sem expor score cru no prompt além do necessário).
    resumo = {
        "veredito": parecer.veredito.value,
        "pendencias": parecer.pendencias,
        "pontos_positivos": parecer.motivos,
    }
    user = (
        f"Idioma alvo: {idioma} | Canal: {canal}\n"
        f"Parecer (uso interno, não repassar literalmente):\n"
        + json.dumps(resumo, ensure_ascii=False)
    )
    return llm.chamar_json(
        system=SYSTEM, user=user, modelo_saida=MensagemOut,
        dossie_id=dossie_id, agente="A5", modelo=config.MODELO_RACIOCINIO,
    )
