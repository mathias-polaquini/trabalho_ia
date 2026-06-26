"""Testa o registro das tools MCP (in-process) e uma tool sem LLM."""

import asyncio

import pytest

pytest.importorskip("mcp")

from src import server  # noqa: E402

TOOLS_ESPERADAS = {
    "buscar_regras",
    "coletar_dicas_youtube",
    "analisar_perfil",
    "revisar_documentos",
    "avaliar_elegibilidade",
    "comunicar_cliente",
    "executar_fluxo",
    "consultar_historico",
}


def test_oito_tools_registradas():
    tools = asyncio.run(server.mcp.list_tools())
    nomes = {t.name for t in tools}
    assert TOOLS_ESPERADAS <= nomes


def test_consultar_historico_sem_eventos():
    # Tool determinística, não chama LLM: dossiê inexistente -> lista vazia.
    out = server.consultar_historico("D-INEXISTENTE-XYZ")
    assert out["dossie_id"] == "D-INEXISTENTE-XYZ"
    assert out["eventos"] == []
