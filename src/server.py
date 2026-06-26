"""Entrega 5 — Servidor MCP (FastMCP, transporte stdio).

Expõe as ferramentas dos 5 agentes + orquestrador como tools MCP consumíveis por
um cliente (ex.: Claude Code). Conecte com:

    claude mcp add visto-mvp -- .venv/Scripts/python src/server.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Permite rodar via `python src/server.py` (como documentado no README/CLAUDE.md
# e no `claude mcp add`): sem isto o diretório do script (src/) entra no sys.path
# no lugar da raiz do projeto e os `from src import ...` abaixo falham.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp.server.fastmcp import FastMCP  # noqa: E402

from src import audit, config, store  # noqa: E402
from src.agents import (  # noqa: E402
    a1_regras,
    a2_perfil,
    a3_avaliador,
    a4_documentos,
    a5_comunicador,
)
from src.orchestrator import executar_fluxo as _executar_fluxo  # noqa: E402
from src.schemas import ParecerOut  # noqa: E402
from src.sources import youtube  # noqa: E402

mcp = FastMCP("visto-mvp")


@mcp.tool()
def buscar_regras(pais: str = config.PAIS_PADRAO, tipo_visto: str = "B2",
                  query: str | None = None) -> dict:
    """A1 — requisitos, documentos obrigatórios e fontes via RAG (regras + dicas)."""
    return a1_regras.buscar_regras(pais=pais, tipo_visto=tipo_visto, query=query).model_dump()


@mcp.tool()
def coletar_dicas_youtube(lang: str = "pt") -> dict:
    """Baixa transcrições dos canais da whitelist (data/youtube/_channels.json)."""
    arquivos = youtube.coletar_transcricoes(lang=lang)
    return {"arquivos_criados": arquivos, "total": len(arquivos)}


@mcp.tool()
def analisar_perfil(dossie_id: str) -> dict:
    """A2 — extrai perfil estruturado (pessoais, financeiro, laços, riscos)."""
    return a2_perfil.analisar_perfil(dossie_id).model_dump()


@mcp.tool()
def revisar_documentos(dossie_id: str, pais: str = config.PAIS_PADRAO,
                       tipo_visto: str = "B2") -> dict:
    """A4 — checklist de documentos exigidos (lista vinda do A1) vs dossiê."""
    regras = a1_regras.buscar_regras(pais=pais, tipo_visto=tipo_visto, dossie_id=dossie_id)
    return a4_documentos.revisar_documentos(
        dossie_id, regras.documentos_obrigatorios
    ).model_dump()


@mcp.tool()
def avaliar_elegibilidade(dossie_id: str, pais: str = config.PAIS_PADRAO,
                          tipo_visto: str = "B2") -> dict:
    """A3 — score, veredito, motivos, pendências e confiança (roda A1+A2+A4 antes)."""
    regras = a1_regras.buscar_regras(pais=pais, tipo_visto=tipo_visto, dossie_id=dossie_id)
    perfil = a2_perfil.analisar_perfil(dossie_id)
    docs = a4_documentos.revisar_documentos(dossie_id, regras.documentos_obrigatorios)
    return a3_avaliador.avaliar_elegibilidade(
        pais, tipo_visto, regras, perfil, docs, dossie_id=dossie_id
    ).model_dump()


@mcp.tool()
def comunicar_cliente(parecer_json: dict, idioma: str = "pt-BR",
                      canal: str = "portal") -> dict:
    """A5 — transforma o parecer do A3 em mensagem cordial ao cliente."""
    parecer = ParecerOut.model_validate(parecer_json)
    return a5_comunicador.comunicar_cliente(parecer, idioma=idioma, canal=canal).model_dump()


@mcp.tool()
def executar_fluxo(dossie_id: str, pais: str = config.PAIS_PADRAO,
                   tipo_visto: str = "B2", force_human: bool = False) -> dict:
    """Orquestrador — roda A1→A2→A4→A3→gate→A5 e devolve o estado final + gate."""
    return _executar_fluxo(dossie_id, pais, tipo_visto, force_human=force_human)


@mcp.tool()
def consultar_historico(dossie_id: str) -> dict:
    """Lista os eventos de auditoria de um dossiê (data/audit.jsonl)."""
    return {"dossie_id": dossie_id, "eventos": audit.historico(dossie_id)}


# --- Resources MCP (dados padronizados, acessíveis por URI) -----------------
@mcp.resource("regras://{pais}/{tipo_visto}")
def recurso_regras(pais: str, tipo_visto: str) -> str:
    """Conteúdo bruto (markdown) das regras oficiais de um país/visto."""
    caminho = config.RULES_DIR / f"{pais}-{tipo_visto}.md"
    if not caminho.exists():
        return f"(sem regras cadastradas para {pais}-{tipo_visto})"
    return caminho.read_text(encoding="utf-8")


@mcp.resource("dossie://{dossie_id}")
def recurso_dossie(dossie_id: str) -> str:
    """Dossiê mock (JSON) de um solicitante."""
    return json.dumps(store.carregar_dossie(dossie_id), ensure_ascii=False, indent=2)


@mcp.resource("auditoria://{dossie_id}")
def recurso_auditoria(dossie_id: str) -> str:
    """Trilha de auditoria (JSON Lines) de um dossiê."""
    return json.dumps(audit.historico(dossie_id), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run()
