"""Indexador do RAG: lê regras (.md) e dicas do YouTube (.txt), faz chunking por
tokens (512), embeda com nomic-embed-text (via Ollama) e persiste no Chroma.

Cada chunk carrega metadata {source, categoria, pais, tipo_visto} para que o
retriever possa filtrar por regra oficial vs dica e por país/visto.
"""

from __future__ import annotations

import re
from pathlib import Path

import chromadb
import tiktoken
from chromadb.utils import embedding_functions

from src import config

# Tokenizador de referência para o chunking de 512 tokens (offline após o
# primeiro download do encoding). Não precisa ser o tokenizador exato do modelo
# de embeddings — serve como contador de tokens padronizado.
_ENC = tiktoken.get_encoding("cl100k_base")


def _chunk(texto: str, tam_tokens: int, overlap_tokens: int) -> list[str]:
    """Sliding window por TOKENS (tiktoken): janelas de ~tam_tokens tokens."""
    texto = texto.strip()
    if not texto:
        return []
    tokens = _ENC.encode(texto)
    passo = max(1, tam_tokens - overlap_tokens)
    chunks: list[str] = []
    for i in range(0, len(tokens), passo):
        janela = tokens[i : i + tam_tokens]
        if not janela:
            continue
        trecho = _ENC.decode(janela).strip()
        if trecho:
            chunks.append(trecho)
    return chunks


def _parse_frontmatter(conteudo: str) -> tuple[dict, str]:
    """Extrai frontmatter `--- key: value ---` de um .md de regras."""
    meta: dict = {}
    corpo = conteudo
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", conteudo, re.DOTALL)
    if m:
        for linha in m.group(1).splitlines():
            if ":" in linha:
                chave, _, valor = linha.partition(":")
                meta[chave.strip()] = valor.strip()
        corpo = m.group(2)
    return meta, corpo


def _parse_cabecalho_txt(conteudo: str) -> tuple[dict, str]:
    """Extrai metadata `# key: value` do topo de uma transcrição .txt."""
    meta: dict = {}
    corpo_linhas: list[str] = []
    for linha in conteudo.splitlines():
        m = re.match(r"^#\s*([a-z_]+):\s*(.*)$", linha.strip())
        if m and not corpo_linhas:
            meta[m.group(1)] = m.group(2).strip()
        elif linha.strip().startswith("#") and not corpo_linhas:
            continue  # comentário/aviso sem par chave:valor
        else:
            corpo_linhas.append(linha)
    return meta, "\n".join(corpo_linhas)


def _docs_das_regras() -> list[dict]:
    docs = []
    for caminho in sorted(config.RULES_DIR.glob("*.md")):
        meta, corpo = _parse_frontmatter(caminho.read_text(encoding="utf-8"))
        for i, ch in enumerate(_chunk(corpo, config.CHUNK_TOKENS, config.CHUNK_OVERLAP_TOKENS)):
            docs.append(
                {
                    "id": f"{caminho.stem}#{i}",
                    "texto": ch,
                    "metadata": {
                        "source": caminho.name,
                        "categoria": meta.get("categoria", config.CAT_REGRA),
                        "pais": meta.get("pais", config.PAIS_PADRAO),
                        "tipo_visto": meta.get("tipo_visto", ""),
                    },
                }
            )
    return docs


def _docs_das_dicas() -> list[dict]:
    docs = []
    for caminho in sorted(config.YOUTUBE_DIR.glob("*.txt")):
        meta, corpo = _parse_cabecalho_txt(caminho.read_text(encoding="utf-8"))
        for i, ch in enumerate(_chunk(corpo, config.CHUNK_TOKENS, config.CHUNK_OVERLAP_TOKENS)):
            docs.append(
                {
                    "id": f"{caminho.stem}#{i}",
                    "texto": ch,
                    "metadata": {
                        "source": caminho.name,
                        "categoria": config.CAT_DICA,
                        "pais": meta.get("pais", config.PAIS_PADRAO),
                        "tipo_visto": meta.get("tipo_visto", ""),
                    },
                }
            )
    return docs


def _collection():
    cliente = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
    # Embeddings via Ollama (nomic-embed-text). Exige Ollama rodando e o modelo
    # baixado (`ollama pull nomic-embed-text`).
    embed = embedding_functions.OllamaEmbeddingFunction(
        url=config.OLLAMA_HOST, model_name=config.EMBED_MODEL
    )
    return cliente.get_or_create_collection(
        name=config.CHROMA_COLLECTION, embedding_function=embed
    )


def construir_indice() -> int:
    """(Re)constrói o índice do zero e retorna a contagem de chunks."""
    config.CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    cliente = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
    # Recria a coleção para garantir idempotência.
    try:
        cliente.delete_collection(config.CHROMA_COLLECTION)
    except Exception:
        pass
    col = _collection()

    docs = _docs_das_regras() + _docs_das_dicas()
    if not docs:
        return 0
    col.add(
        ids=[d["id"] for d in docs],
        documents=[d["texto"] for d in docs],
        metadatas=[d["metadata"] for d in docs],
    )
    return len(docs)


def get_collection():
    """Abre a coleção persistida (para o retriever)."""
    return _collection()
