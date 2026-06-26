"""Acesso a dossiês mock (JSON local). No MVP substitui Postgres + S3."""

from __future__ import annotations

import json

from src import config


def carregar_dossie(dossie_id: str) -> dict:
    """Carrega o dossiê pelo id (ex.: 'D-12345' -> data/dossiers/D-12345-*.json)."""
    candidatos = sorted(config.DOSSIERS_DIR.glob(f"{dossie_id}*.json"))
    if not candidatos:
        raise FileNotFoundError(f"dossiê {dossie_id} não encontrado em {config.DOSSIERS_DIR}")
    return json.loads(candidatos[0].read_text(encoding="utf-8"))
