# MVP Multi-Agente de Revisão de Vistos

Implementação executável das **Entregas 4 (RAG) e 5 (Servidor MCP)** do projeto
acadêmico de IA Generativa. Cinco agentes LLM especializados (A1–A5) coordenados
por um orquestrador, com **humano no loop obrigatório**.

> Escopo do MVP: **Estados Unidos, vistos B1 (negócios) e B2 (turismo)**.
> Extensível a outros países/vistos. A documentação conceitual completa está em
> `docs/`.

## Arquitetura

```
                 ┌──────────────── orquestrador (src/orchestrator.py) ───────────────┐
 dossiê JSON ──► │  A1 Regras (RAG)   A2 Perfil (LLM)                                 │
 (data/dossiers) │        │                 │                                          │
                 │        └──► A4 Documentos (checklist)                               │
                 │                 └──────────► A3 Avaliação (LLM + score Python)      │
                 │                                     │                               │
                 │                            ┌── gate humano ──┐                      │
                 │                            ▼                 ▼                       │
                 │                       fila_ana          aprovado/reprovado          │
                 │                            └──────► A5 Comunicação (LLM) ──────────►│ mensagem
                 └────────────────────────────────────────────────────────────────────┘
                                   trilha de auditoria → data/audit.jsonl
```

- **A1** só usa RAG local (regras pré-curadas em `data/rules/` + dicas de YouTube
  em `data/youtube/`). Sem web search.
- **A3** pede ao LLM checagens regra×perfil e calcula o **score em Python**
  (determinístico) a partir da tabela de pesos das regras.
- **A4** é um checklist determinístico (sem LLM).

## Pré-requisitos

- **Python 3.12** (verificado nesta máquina). Cria-se uma venv local em `.venv/`.
- **Ollama** rodando localmente com dois modelos: `ollama pull llama3.2:1b` (LLM
  leve, ideal p/ CPU/8 GB) e `ollama pull nomic-embed-text` (embeddings do RAG).
  Sem chave de API e sem custo — tudo local.

## Setup e execução

> Comandos para **Windows** (venv usa `Scripts/`). Em Linux/macOS troque
> `.venv/Scripts/python` por `.venv/bin/python`.

```bash
# 1. criar a venv (Python 3.12) e instalar dependências
py -3.12 -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
cp .env.example .env          # opcional: há defaults para tudo

# 2. instalar o Ollama e baixar os modelos (local, sem custo)
ollama pull llama3.2:1b         # LLM leve (CPU/8 GB)
ollama pull nomic-embed-text    # embeddings do RAG

# (opcional) baixar transcrições reais dos canais da whitelist
.venv/Scripts/python scripts/collect_youtube.py

# 3. Entrega 4 — construir o índice RAG
.venv/Scripts/python scripts/build_index.py

# 4. rodar o caso Joana ponta a ponta via CLI (argparse + rich)
.venv/Scripts/python main.py --dossie D-12345 --pais US --tipo B2

# 5. Entrega 5 — servidor MCP (stdio)
.venv/Scripts/python src/server.py
```

Conectar ao Claude Code como servidor MCP:

```bash
claude mcp add visto-mvp -- .venv/Scripts/python src/server.py
```

## Tools MCP expostas

| Tool                    | Agente | Retorno                                            |
|-------------------------|--------|----------------------------------------------------|
| `buscar_regras`         | A1     | requisitos, documentos_obrigatorios, fontes, dicas |
| `coletar_dicas_youtube` | YT     | arquivos de transcrição coletados                  |
| `analisar_perfil`       | A2     | perfil estruturado                                 |
| `revisar_documentos`    | A4     | status de cada documento                           |
| `avaliar_elegibilidade` | A3     | score, veredito, motivos, pendências, confiança    |
| `comunicar_cliente`     | A5     | mensagem, próximos_passos, idioma                  |
| `executar_fluxo`        | Orq.   | estado final + gate humano                         |
| `consultar_historico`   | Orq.   | eventos de auditoria do dossiê                     |

## Resources MCP expostos

| Resource (URI)               | Retorno                                  |
|------------------------------|------------------------------------------|
| `regras://{pais}/{tipo}`     | markdown bruto das regras oficiais       |
| `dossie://{dossie_id}`       | dossiê mock (JSON)                       |
| `auditoria://{dossie_id}`    | trilha de auditoria (JSON Lines)         |

## Testes

```bash
pytest -q
```

`test_rag` e os testes que exigem embeddings/Ollama são pulados automaticamente
se as dependências não estiverem disponíveis.

## Estrutura

```
main.py      CLI (argparse + rich) — roda o fluxo e formata o resultado
data/        regras (RAG), dossiês mock, transcrições YouTube, índice chroma, audit.jsonl
src/         config, schemas, llm, audit, store, rag/, sources/, agents/, orchestrator, server
scripts/     build_index, collect_youtube, run_demo
tests/       schemas, score do A3, youtube (mock), rag, tools MCP
```
# trabalho_ia
