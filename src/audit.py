"""Trilha de auditoria em JSON Lines (docs/04-orquestracao/01-fluxo.md).

Cada chamada LLM e cada transição relevante gera uma linha imutável em
data/audit.jsonl com ts, dossie_id, agente, evento, input_hash, output,
duracao_ms, modelo e custo_usd. PII (CPF, passaporte, endereço) é mascarada.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone

from src import config

# LLM roda local via Ollama -> custo_usd = 0. Tabela mantida para o caso de
# futuramente plugar um provedor pago; modelos locais ficam fora dela (custo 0).
PRECOS_USD: dict[str, tuple[float, float]] = {}

_PII_PATTERNS = [
    (re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"), "[CPF]"),            # CPF
    (re.compile(r"\b[A-Z]{2}\d{6,9}\b"), "[PASSAPORTE]"),                  # passaporte
    (re.compile(r"\b\d{5}-?\d{3}\b"), "[CEP]"),                            # CEP/endereço
]


def mascarar_pii(texto: str) -> str:
    for padrao, sub in _PII_PATTERNS:
        texto = padrao.sub(sub, texto)
    return texto


def hash_input(dados) -> str:
    bruto = json.dumps(dados, sort_keys=True, ensure_ascii=False, default=str)
    return "sha256:" + hashlib.sha256(bruto.encode("utf-8")).hexdigest()[:16]


def custo_usd(modelo: str, in_tokens: int, out_tokens: int) -> float:
    p_in, p_out = PRECOS_USD.get(modelo, (0.0, 0.0))
    return round(in_tokens / 1_000_000 * p_in + out_tokens / 1_000_000 * p_out, 6)


def registrar(
    *,
    dossie_id: str,
    agente: str,
    evento: str,
    output,
    input_hash: str = "",
    duracao_ms: int = 0,
    modelo: str = "",
    custo: float = 0.0,
) -> dict:
    """Escreve uma linha de auditoria e retorna o registro."""
    saida_mascarada = json.loads(mascarar_pii(json.dumps(output, ensure_ascii=False, default=str)))
    registro = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dossie_id": dossie_id,
        "agente": agente,
        "evento": evento,
        "input_hash": input_hash,
        "output": saida_mascarada,
        "duracao_ms": duracao_ms,
        "modelo": modelo,
        "custo_usd": custo,
    }
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    with config.AUDIT_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(registro, ensure_ascii=False) + "\n")
    return registro


def historico(dossie_id: str) -> list[dict]:
    """Lê todas as linhas de auditoria de um dossiê."""
    if not config.AUDIT_LOG.exists():
        return []
    eventos = []
    for linha in config.AUDIT_LOG.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        reg = json.loads(linha)
        if reg.get("dossie_id") == dossie_id:
            eventos.append(reg)
    return eventos
