"""Ingere data/rules/ + data/youtube/ no índice Chroma (Entrega 4).

Uso:
    .venv/Scripts/python scripts/build_index.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.rag import indexer  # noqa: E402


def main() -> int:
    print("Construindo índice RAG (regras + dicas)...")
    n = indexer.construir_indice()
    print(f"OK — {n} chunks indexados em data/chroma/")
    return 0 if n > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
