"""A2 — Analisador de Perfil.

Recebe o dossiê (texto já pré-extraído no JSON mock — no produto seria OCR) e
devolve PerfilOut estruturado. Não infere o que não está nos documentos; campos
ausentes ficam como "ausente". Toda flag de risco exige evidência.
"""

from __future__ import annotations

import json

from src import config, llm, store
from src.schemas import PerfilOut

SYSTEM = """Você é AgenteAnalisadorDePerfil. Recebe um dossiê com o texto já
extraído dos documentos. Extraia: pessoais (nome, idade, nacionalidade),
financeiro (renda, patrimônio, emprego), lacos (familiares no país de origem),
viagens (histórico) e flags_risco (cada uma com evidência citando o arquivo).
Se um campo não estiver nos documentos, marque "ausente". Não invente nada."""


def analisar_perfil(dossie_id: str) -> PerfilOut:
    dossie = store.carregar_dossie(dossie_id)
    user = "Dossiê (JSON):\n" + json.dumps(dossie, ensure_ascii=False, indent=2)
    return llm.chamar_json(
        system=SYSTEM, user=user, modelo_saida=PerfilOut,
        dossie_id=dossie_id, agente="A2", modelo=config.MODELO_RACIOCINIO,
    )
