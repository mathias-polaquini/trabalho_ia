"""Wrapper do youtube-transcript-api com whitelist de canais.

Baixa legendas pt-BR de vídeos listados em data/youtube/_channels.json e salva
como data/youtube/US-<tipo>-dicas-<slug>.txt com cabeçalho de metadata. Essas
transcrições são depois indexadas no Chroma como `categoria=dica_youtube`.
"""

from __future__ import annotations

import json
import re

from src import config


def carregar_whitelist() -> dict:
    caminho = config.YOUTUBE_DIR / "_channels.json"
    if not caminho.exists():
        return {"canais": []}
    return json.loads(caminho.read_text(encoding="utf-8"))


def _slug(texto: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")
    return s[:40] or "video"


def _baixar_transcricao(video_id: str, langs: tuple[str, ...]) -> str:
    """Isola a dependência do youtube-transcript-api (import tardio para testes)."""
    from youtube_transcript_api import YouTubeTranscriptApi

    trechos = YouTubeTranscriptApi.get_transcript(video_id, languages=list(langs))
    return " ".join(t["text"] for t in trechos)


def coletar_transcricoes(lang: str = "pt") -> list[str]:
    """Percorre a whitelist, baixa transcrições e grava os .txt. Retorna a lista
    de arquivos criados. Vídeos com `video_id` placeholder são ignorados."""
    wl = carregar_whitelist()
    langs = (lang, "pt-BR", "pt")
    criados: list[str] = []

    for canal in wl.get("canais", []):
        if not canal.get("confiavel", False):
            continue
        for video in canal.get("videos", []):
            vid = video.get("video_id", "")
            if not vid or vid.startswith("SUBSTITUA"):
                continue  # placeholder — nada a baixar
            tipo = video.get("tipo_visto", "B2")
            try:
                texto = _baixar_transcricao(vid, langs)
            except Exception as exc:  # transcrição indisponível, vídeo privado etc.
                print(f"[youtube] falha em {vid}: {exc}")
                continue

            nome = f"{config.PAIS_PADRAO}-{tipo}-dicas-{_slug(canal.get('nome', vid))}.txt"
            destino = config.YOUTUBE_DIR / nome
            cabecalho = (
                f"# fonte: youtube\n"
                f"# canal: {canal.get('nome', '')}\n"
                f"# url: https://www.youtube.com/watch?v={vid}\n"
                f"# tipo_visto: {tipo}\n"
                f"# pais: {config.PAIS_PADRAO}\n"
            )
            destino.write_text(cabecalho + "\n" + texto, encoding="utf-8")
            criados.append(str(destino))
            print(f"[youtube] salvo {destino}")

    return criados
