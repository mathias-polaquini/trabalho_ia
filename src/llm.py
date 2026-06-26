"""Wrapper do Ollama (LLM 100% local) com saída JSON validada por Pydantic.

Tudo roda localmente via Ollama — sem custo e sem chave de API. Usamos o
parâmetro `format` do Ollama passando o JSON Schema do modelo Pydantic, o que
força o modelo a devolver JSON aderente ao contrato.

Política de retry (docs/04-orquestracao/01-fluxo.md): saída fora do schema é
retentada (com temperatura reduzida); após MAX_RETRIES_SCHEMA falhas, levanta
SchemaError para o orquestrador empurrar o caso para análise humana.
"""

from __future__ import annotations

import json
import time
from typing import TypeVar

import ollama
from pydantic import BaseModel, ValidationError

from src import audit, config

T = TypeVar("T", bound=BaseModel)


class SchemaError(RuntimeError):
    """Saída do LLM não respeitou o schema após todas as tentativas."""


_cliente: ollama.Client | None = None


def _client() -> ollama.Client:
    global _cliente
    if _cliente is None:
        _cliente = ollama.Client(host=config.OLLAMA_HOST)
    return _cliente


def _extrair_json(texto: str) -> dict:
    """Com format=schema o Ollama já devolve JSON puro, mas toleramos cercas."""
    t = texto.strip()
    if t.startswith("```"):
        t = t.strip("`")
        if t.lstrip().lower().startswith("json"):
            t = t.lstrip()[4:]
    ini, fim = t.find("{"), t.rfind("}")
    if ini == -1 or fim == -1:
        raise ValueError("nenhum objeto JSON encontrado na resposta")
    return json.loads(t[ini : fim + 1])


def chamar_json(
    *,
    system: str,
    user: str,
    modelo_saida: type[T],
    dossie_id: str,
    agente: str,
    modelo: str = config.MODELO_RACIOCINIO,
    max_tokens: int = 2000,
) -> T:
    """Chama o LLM local, valida a saída contra `modelo_saida` e audita."""
    schema = modelo_saida.model_json_schema()
    erro_anterior = ""
    inicio = time.time()

    for tentativa in range(config.MAX_RETRIES_SCHEMA + 1):
        conteudo = user
        if erro_anterior:
            conteudo += (
                f"\n\nA tentativa anterior falhou na validação: {erro_anterior}. Corrija."
            )
        # Temperatura cai após a 1ª falha (docs: retry com T reduzida).
        temperatura = 0.2 if tentativa else 0.4
        resp = _client().chat(
            model=modelo,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": conteudo},
            ],
            format=schema,  # JSON Schema -> saída estruturada garantida pelo Ollama
            options={"temperature": temperatura, "num_predict": max_tokens},
        )
        texto = resp["message"]["content"]
        try:
            obj = modelo_saida.model_validate(_extrair_json(texto))
        except (ValidationError, ValueError) as exc:
            erro_anterior = str(exc)[:300]
            continue

        dur = int((time.time() - inicio) * 1000)
        in_tok = resp.get("prompt_eval_count", 0)
        out_tok = resp.get("eval_count", 0)
        audit.registrar(
            dossie_id=dossie_id,
            agente=agente,
            evento="chamada_llm",
            output=obj.model_dump(),
            input_hash=audit.hash_input({"system": system, "user": user}),
            duracao_ms=dur,
            modelo=modelo,
            custo=audit.custo_usd(modelo, in_tok, out_tok),
        )
        return obj

    raise SchemaError(
        f"{agente}: saída fora do schema após {config.MAX_RETRIES_SCHEMA + 1} tentativas "
        f"({erro_anterior})"
    )
