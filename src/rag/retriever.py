"""Consulta o índice Chroma com filtros por país, tipo de visto e categoria.

categoria ∈ {"regra_oficial", "dica_youtube"} permite buscar só regras, só
dicas, ou misto (categoria=None).
"""

from __future__ import annotations

from src import config
from src.rag import indexer


def _monta_filtro(pais: str, tipo_visto: str | None, categoria: str | None) -> dict:
    clausulas = [{"pais": pais}]
    if tipo_visto:
        clausulas.append({"tipo_visto": tipo_visto})
    if categoria:
        clausulas.append({"categoria": categoria})
    if len(clausulas) == 1:
        return clausulas[0]
    return {"$and": clausulas}


def retrieve(
    query: str,
    pais: str = config.PAIS_PADRAO,
    tipo_visto: str | None = None,
    categoria: str | None = None,
    k: int = config.TOP_K_PADRAO,
) -> list[dict]:
    """Retorna top-k chunks: [{text, source, categoria, score}]."""
    col = indexer.get_collection()
    res = col.query(
        query_texts=[query],
        n_results=k,
        where=_monta_filtro(pais, tipo_visto, categoria),
    )
    saida: list[dict] = []
    documentos = res.get("documents") or [[]]
    metadados = res.get("metadatas") or [[]]
    distancias = res.get("distances") or [[]]
    for texto, meta, dist in zip(documentos[0], metadados[0], distancias[0]):
        saida.append(
            {
                "text": texto,
                "source": meta.get("source", ""),
                "categoria": meta.get("categoria", ""),
                "score": 1.0 - float(dist),  # distância → similaridade aproximada
            }
        )
    return saida
