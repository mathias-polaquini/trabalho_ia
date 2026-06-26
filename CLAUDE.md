# CLAUDE.md — MVP Multi-Agente de Vistos

Guia para o Claude Code trabalhar neste repositório. Implementação executável
(Entregas 4 e 5) da documentação acadêmica em `docs/` (neste repositório).

## O que é

Sistema multi-agente que revisa pedidos de visto (MVP, escopo **US / B1-B2**),
com **humano no loop obrigatório**. Cinco agentes coordenados por um
orquestrador simples em Python:

| ID | Agente                     | Ferramenta no MVP                          |
|----|----------------------------|--------------------------------------------|
| A1 | Buscador de Regras         | RAG local (regras + dicas YouTube). Sem web search. |
| A2 | Analisador de Perfil       | LLM sobre o dossiê JSON (mock de OCR)      |
| A3 | Avaliador de Elegibilidade | LLM (checagens) + **score determinístico em Python** |
| A4 | Revisor de Documentos      | checklist determinístico (sem LLM)         |
| A5 | Comunicador ao Cliente     | LLM (mensagem cordial, sem vazar JSON)     |

- **Entrega 4 (RAG):** `src/rag/` indexa `data/rules/*.md` + `data/youtube/*.txt`
  no Chroma (chunks de 512 tokens, embeddings `nomic-embed-text` via Ollama);
  A1 consulta com filtro por país/visto/categoria.
- **Entrega 5 (MCP):** `src/server.py` expõe 8 tools + 3 resources via FastMCP (stdio).

## Stack

**Ollama local** (llama3.2:1b raciocínio+triagem — leve p/ CPU/8 GB; alternativas
llama3.2 3b / phi3 / mistral) — sem chave, sem custo · ChromaDB + `nomic-embed-text` (embeddings via
Ollama) · chunking por tokens com tiktoken · Pydantic v2 · youtube-transcript-api
· FastMCP · rich (CLI) · pytest. **Sem** web search, LangGraph/LangChain, OCR
real, Postgres/S3 — tudo mock/local (markdown-first vira python-first aqui).

> O RAG agora depende do Ollama (embeddings `nomic-embed-text`): rode
> `ollama pull nomic-embed-text` antes de `build_index.py`.

## Como rodar

```bash
.venv/Scripts/python -m pip install -r requirements.txt
ollama pull llama3.2:1b                                  # LLM leve (CPU/8 GB)
ollama pull nomic-embed-text                             # embeddings do RAG
.venv/Scripts/python scripts/build_index.py             # popula data/chroma/
.venv/Scripts/python main.py --dossie D-12345 --pais US --tipo B2   # CLI (rich)
.venv/Scripts/python src/server.py                      # servidor MCP (stdio)
pytest -q
```

> Venv padrão do Windows usa `Scripts/`. Em Linux/macOS troque por `.venv/bin/`.

Conectar o MCP ao Claude Code:
`claude mcp add visto-mvp -- .venv/Scripts/python src/server.py`

## Convenções

- **Idioma:** pt-BR em código, comentários e dados.
- **Contrato de saída:** cada agente devolve JSON validado por Pydantic
  (`src/schemas.py`). Saída fora do schema é retentada (até 2x) e depois → humano
  (`src/llm.py`).
- **Auditoria:** toda chamada LLM e transição gera linha JSON Lines em
  `data/audit.jsonl` com `ts, dossie_id, agente, evento, input_hash, output,
  duracao_ms, modelo, custo_usd`. PII (CPF, passaporte, CEP) é mascarada
  (`src/audit.py`).
- **Gates humanos (hard):** `veredito=analise_humana`, `score<60`,
  `confianca<0.7`, regra oficial não localizada, cliente solicitou revisão
  (`src/orchestrator.py`).
- **Tabela de pesos do score:** vive em `data/rules/US-B1.md` / `US-B2.md` (não
  existia nos docs originais — foi definida aqui). O A3 lê os pesos do RAG.

## Extensibilidade

- Novo país/visto: adicione `data/rules/<PAIS>-<TIPO>.md` (com frontmatter e
  tabela de pesos) e rode `build_index.py`.
- Novos canais: edite `data/youtube/_channels.json` e rode `collect_youtube.py`.

## Subagente docs-expert

Quando tiver **dúvida de domínio** (contrato de um agente, fórmula do score,
gates, formato do caso Joana), invoque o subagente `docs-expert`
(`.claude/agents/docs-expert.md`) — ele carrega `docs/**` e responde com
a citação literal. Use-o antes de inventar regra de negócio.

## Limites do MVP (não fazer sem pedido explícito)

OCR real, tradução juramentada, submissão ao consulado, vistos de imigração,
interface web, OAuth no MCP, deploy em cloud, LangGraph.
