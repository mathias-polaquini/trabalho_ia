"""A4 — Revisor de Documentos.

Confere, para cada documento exigido pelo A1, se foi enviado, está presente e
(quando aplicável) dentro da validade. No MVP é determinístico (sem LLM): cruza
a lista de obrigatórios com os documentos do dossiê. Roda em paralelo com A1/A2.
"""

from __future__ import annotations

import re

from src import audit, store
from src.schemas import DocStatus, DocumentosOut


def _validade(texto: str) -> str | None:
    """date_parse simplificado: extrai validade no formato YYYY-MM."""
    m = re.search(r"[Vv]alidade:\s*(\d{4})-(\d{2})", texto)
    if m:
        return f"{m.group(1)}-{m.group(2)}"
    return None


def revisar_documentos(
    dossie_id: str, documentos_obrigatorios: list[str], data_volta: str | None = None
) -> DocumentosOut:
    dossie = store.carregar_dossie(dossie_id)
    enviados = {d.get("tipo"): d for d in dossie.get("documentos", [])}
    data_volta = data_volta or dossie.get("viagem", {}).get("volta")

    resultado: list[DocStatus] = []
    for exigido in documentos_obrigatorios:
        doc = enviados.get(exigido)
        if not doc:
            resultado.append(DocStatus(doc=exigido, presente=False,
                                       observacao="solicitar ao candidato"))
            continue

        validade = _validade(doc.get("texto_extraido", ""))
        valido = True
        obs = ""
        if exigido == "passaporte" and validade and data_volta:
            # Passaporte deve cobrir a estadia (regra simplificada).
            valido = validade >= data_volta[:7]
            if not valido:
                obs = "passaporte pode vencer antes do fim da estadia"
        resultado.append(DocStatus(doc=exigido, presente=True, valido=valido,
                                   validade=validade, observacao=obs))

    saida = DocumentosOut(documentos=resultado)
    audit.registrar(dossie_id=dossie_id, agente="A4", evento="revisao_documentos",
                    output=saida.model_dump(),
                    input_hash=audit.hash_input(documentos_obrigatorios))
    return saida
