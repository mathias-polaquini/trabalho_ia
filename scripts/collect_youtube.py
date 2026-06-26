"""Baixa transcrições dos canais da whitelist (Entrega 4 — mini-treino).

Edite data/youtube/_channels.json com canais/vídeos reais antes de rodar.

Uso:
    .venv/Scripts/python scripts/collect_youtube.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.sources import youtube  # noqa: E402


def main() -> int:
    print("Coletando transcrições da whitelist...")
    arquivos = youtube.coletar_transcricoes()
    if not arquivos:
        print("Nenhuma transcrição baixada (preencha video_ids reais em "
              "data/youtube/_channels.json). As transcrições de exemplo já "
              "existentes continuam valendo para o índice.")
    else:
        for a in arquivos:
            print(" -", a)
    print("Lembre-se de rodar scripts/build_index.py para reindexar.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
