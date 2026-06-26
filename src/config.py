"""Caminhos, constantes e configuração de ambiente do MVP.

Centraliza tudo que depende de disco ou de variáveis de ambiente para que
agentes, RAG e servidor MCP não precisem recalcular paths.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# --- Diretórios -------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent
DATA_DIR = RAIZ / "data"
RULES_DIR = DATA_DIR / "rules"
DOSSIERS_DIR = DATA_DIR / "dossiers"
YOUTUBE_DIR = DATA_DIR / "youtube"
CHROMA_DIR = DATA_DIR / "chroma"
AUDIT_LOG = DATA_DIR / "audit.jsonl"

# --- Escopo de dados do MVP -------------------------------------------------
# País v1 (extensível: adicione regras em data/rules/ e rode build_index.py).
PAIS_PADRAO = "US"
TIPOS_VISTO = ("B1", "B2")  # B1 = negócios, B2 = turismo

# --- Modelos LLM (Ollama, 100% local e sem custo) ---------------------------
# Otimizado p/ máquina fraca (i5, gráfica integrada, 8 GB RAM, CPU-only):
# llama3.2:1b (o menor LLaMA 3.2, ~1.3 GB) para raciocínio E triagem.
# Máquina mais forte? Suba para llama3.2 (3b) ou phi3 via variável de ambiente.
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODELO_RACIOCINIO = os.getenv("VISTO_MODELO_RACIOCINIO", "llama3.2:1b")
MODELO_TRIAGEM = os.getenv("VISTO_MODELO_TRIAGEM", "llama3.2:1b")

# --- RAG --------------------------------------------------------------------
# Embeddings via Ollama (nomic-embed-text) — exige `ollama pull nomic-embed-text`.
EMBED_MODEL = os.getenv("VISTO_EMBED_MODEL", "nomic-embed-text")
CHROMA_COLLECTION = "vistos"
# Chunking por TOKENS (tiktoken cl100k_base como tokenizador de referência).
CHUNK_TOKENS = 512
CHUNK_OVERLAP_TOKENS = 64
TOP_K_PADRAO = 4

# Categorias de fonte indexadas no Chroma.
CAT_REGRA = "regra_oficial"
CAT_DICA = "dica_youtube"

# --- Política de retry / schema (docs/04-orquestracao/01-fluxo.md) ----------
MAX_RETRIES_SCHEMA = 2

# --- Gates humanos (hard gates do CLAUDE.md / docs) -------------------------
SCORE_MINIMO = 60
CONFIANCA_MINIMA = 0.7
