"""Testa o RAG ponta a ponta (indexação + recuperação com filtros).

Pulado automaticamente se chromadb / tiktoken não estiverem instalados ou se o
Ollama não estiver acessível — os embeddings usam nomic-embed-text via Ollama
(`ollama pull nomic-embed-text`).
"""

import pytest

pytest.importorskip("chromadb")
pytest.importorskip("tiktoken")

from src import config  # noqa: E402
from src.rag import indexer, retriever  # noqa: E402


def _ollama_disponivel() -> bool:
    try:
        import ollama

        ollama.Client(host=config.OLLAMA_HOST).list()
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not _ollama_disponivel(),
    reason="Ollama indisponível; RAG usa embeddings nomic-embed-text via Ollama",
)


@pytest.fixture(scope="module")
def indice():
    try:
        n = indexer.construir_indice()
    except Exception as exc:  # ex.: modelo nomic-embed-text não baixado
        pytest.skip(f"indexação falhou (Ollama/nomic-embed-text?): {exc}")
    assert n > 0
    return n


def test_indice_tem_chunks(indice):
    assert indice > 0


def test_retrieve_regra_oficial(indice):
    res = retriever.retrieve(
        "documentos obrigatórios do visto de turismo",
        pais="US", tipo_visto="B2", categoria=config.CAT_REGRA, k=3,
    )
    assert res, "deveria recuperar ao menos um chunk de regra"
    assert all(c["categoria"] == config.CAT_REGRA for c in res)


def test_retrieve_dica_youtube(indice):
    res = retriever.retrieve(
        "como passar na entrevista",
        pais="US", tipo_visto="B2", categoria=config.CAT_DICA, k=3,
    )
    assert res
    assert all(c["categoria"] == config.CAT_DICA for c in res)
