# Roteiro de demonstração — checklist do professor

Passo a passo de terminal para evidenciar cada critério na entrega. Comandos para
**Windows** (`.venv/Scripts/python`); em Linux/macOS troque por `.venv/bin/python`.

---

## 0. Pré-requisitos (uma vez)

```bash
py -3.12 -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
ollama pull llama3.2:1b         # LLM leve (CPU/8 GB)
ollama pull nomic-embed-text    # embeddings do RAG
.venv/Scripts/python scripts/build_index.py     # constrói o índice (Entrega 4)
```

Confirme os modelos locais:

```bash
ollama list                     # deve listar llama3.2:1b e nomic-embed-text
```

> **Evidência item 3 (modelo local Ollama):** `ollama list` mostra os modelos
> rodando localmente; não há chave de API em lugar nenhum (custo zero).

---

## 1. Dois+ agentes com papéis distintos  → critério 1

```bash
ls src/agents
```

Aponte os 5 agentes e seus papéis (cada um com prompt/contrato próprio):

| Arquivo | Agente | Papel |
|---|---|---|
| `a1_regras.py` | A1 | Buscador de Regras (RAG) |
| `a2_perfil.py` | A2 | Analisador de Perfil (LLM) |
| `a3_avaliador.py` | A3 | Avaliador de Elegibilidade (LLM + score em Python) |
| `a4_documentos.py` | A4 | Revisor de Documentos (checklist determinístico) |
| `a5_comunicador.py` | A5 | Comunicador ao Cliente (LLM) |

> **Evidência:** 5 papéis distintos e justificados (supera o mínimo de 2).

---

## 2. Pipeline RAG + vector store  → critérios 5 e 6

Mostre o índice sendo construído (ingestão → embedding) e uma busca real:

```bash
.venv/Scripts/python scripts/build_index.py
```

```bash
.venv/Scripts/python -c "from src.rag import retriever; [print(round(c['score'],3), '|', c['source'], '|', c['text'][:70]) for c in retriever.retrieve('documentos obrigatorios visto turismo', pais='US', tipo_visto='B2', categoria='regra_oficial', k=3)]"
```

> **Evidência item 5 (pipeline RAG):** ingestão (`build_index`), embedding
> (nomic-embed-text), busca (retorno acima com score de similaridade), resposta
> (o A1 sintetiza isso — ver passo 4).
> **Evidência item 6 (vector store):** ChromaDB em `data/chroma/` com embeddings
> reais; a busca filtra por país/visto/categoria.

---

## 3. LLM integrado + CLI demonstrável  → critérios 2 e 8

Rode o fluxo completo pela CLI (argparse + rich):

```bash
.venv/Scripts/python main.py --dossie D-12345 --pais US --tipo B2
```

A saída mostra, em painéis formatados:
- tabela de **documentos** (A4),
- **parecer** com score/veredito/confiança (A3 — **decisão** via LLM + score em Python),
- **gate humano** (orquestrador),
- **mensagem ao cliente** (A5 — **geração** via LLM).

Demonstre também o gate humano forçado:

```bash
.venv/Scripts/python main.py --dossie D-12345 --force-human
```

> **Evidência item 2 (LLM em decisão/geração):** A3 decide (checagens→score) e A5
> gera a mensagem.
> **Evidência item 8 (CLI testável):** fluxo inteiro demonstrável no terminal.

---

## 4. MCP com tools e resources  → critérios 4 e 7

Liste tools e resources registrados e exercite um resource (in-process):

```bash
.venv/Scripts/python -c "import asyncio; from src import server; print('TOOLS:', sorted(t.name for t in asyncio.run(server.mcp.list_tools()))); print('RESOURCES:', sorted(r.uriTemplate for r in asyncio.run(server.mcp.list_resource_templates())))"
```

```bash
.venv/Scripts/python -c "from src import server; print(server.recurso_regras('US','B2')[:300])"
```

Tool determinística + trilha de auditoria (depois de rodar o passo 3):

```bash
.venv/Scripts/python -c "from src import server; h=server.consultar_historico('D-12345'); print('eventos:', len(h['eventos']))"
```

Demonstração "de verdade" plugando no Claude Code:

```bash
.venv/Scripts/python src/server.py                                  # sobe o servidor (stdio)
claude mcp add visto-mvp -- .venv/Scripts/python src/server.py      # registra
# no Claude Code: /mcp  → lista 8 tools + 3 resources
```

> **Evidência item 4 (MCP tool + resource):** 8 tools + 3 resources (supera o
> mínimo de 1 + 1).
> **Evidência item 7 (≥3 tools funcionais):** 8 tools; as determinísticas rodam
> isoladas e o `executar_fluxo` exercita todas via os agentes.

---

## 5. Testes (prova de robustez)

```bash
.venv/Scripts/python -m pytest -q
```

> Com o Ollama ativo, os testes de RAG também rodam (deixam de pular). Os demais
> validam schemas, score determinístico do A3, fonte YouTube (mock) e o registro
> das tools MCP.

---

## Mapa rápido critério → comando

| Critério | Comando-chave |
|---|---|
| 1. ≥2 agentes distintos | `ls src/agents` |
| 2. LLM em decisão/geração | `main.py ...` (painéis A3 e A5) |
| 3. Modelo local Ollama | `ollama list` |
| 4. MCP tool + resource | listagem in-process / `/mcp` no Claude Code |
| 5. Pipeline RAG | `build_index.py` + `retriever.retrieve(...)` |
| 6. Vector store + embeddings | `data/chroma/` + busca com score |
| 7. ≥3 tools funcionais | listagem de 8 tools + `executar_fluxo` |
| 8. CLI testável | `main.py --dossie D-12345` |
