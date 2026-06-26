# Estado do MVP — entrega final (2026-06-25)

O MVP (Entregas 4 RAG + 5 MCP) está **implementado e verificado ponta a ponta**
nesta máquina, rodando LLM **100% local via Ollama** (sem Claude, sem chave, sem
custo). Pipeline completo (A1→A2→A4→A3→gate→A5), RAG indexado e servidor MCP
conectado ao Claude Code.

> Esta máquina (`C:\Users\mathi\mpv-IA`) usa **Python 3.12.7** (a `.venv/` foi
> criada com `py -3.12`, wheels cp312). Handoffs anteriores citavam 3.13/3.14 —
> aqui é **3.12**. O Ollama instalado é a versão 0.30.10.

## ✅ Pronto e verificado nesta máquina

| Etapa | Status |
|---|---|
| Código completo (agentes A1–A5, RAG, orquestrador, servidor MCP) | ✅ |
| Regras pré-curadas (`data/rules/US-B1.md`, `US-B2.md`) com tabela de pesos | ✅ |
| Dossiê mock do caso Joana (`data/dossiers/D-12345-joana.json`) | ✅ |
| `.venv` (Python 3.12.7) + `pip install -r requirements.txt` | ✅ (wheels cp312) |
| Modelos Ollama baixados (`llama3.2:1b`, `nomic-embed-text`) | ✅ |
| Índice RAG construído (`scripts/build_index.py`) | ✅ 6 chunks em `data/chroma/` |
| `pytest -q` | ✅ **18 passam** (~20s) |
| Demo CLI ponta a ponta (`main.py`, caso Joana US-B2) | ✅ pipeline completo |
| Servidor MCP (`src/server.py`) + `claude mcp add visto-mvp` | ✅ **Connected** (8 tools + 3 resources) |

## ⚙️ Como rodar (do zero, nesta máquina)

```bash
cd /c/Users/mathi/mpv-IA
# 1. criar a venv com o Python 3.12 instalado e instalar dependências:
py -3.12 -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
# 2. instalar o Ollama (https://ollama.com) e baixar os modelos:
ollama pull llama3.2:1b         # LLM leve (CPU/8 GB)
ollama pull nomic-embed-text    # embeddings do RAG
# 3. indexar o RAG:
.venv/Scripts/python scripts/build_index.py
# 4. demo ponta a ponta (CLI com rich):
.venv/Scripts/python main.py --dossie D-12345 --pais US --tipo B2
# 5. testes:
.venv/Scripts/python -m pytest -q
# 6. servidor MCP (stdio) + registro no Claude Code:
.venv/Scripts/python src/server.py
claude mcp add visto-mvp -- .venv/Scripts/python src/server.py
```

O default já é o `llama3.2:1b` (leve p/ CPU/8 GB). Máquina mais forte? Exporte
`VISTO_MODELO_RACIOCINIO=llama3.2` (3b) ou `phi3` para melhor qualidade.

> No Claude Code, as tools do `visto-mvp` só aparecem em `/mcp` **após reiniciar**
> a sessão (servidores MCP são carregados no início da sessão).

## 🛠️ Correção aplicada nesta verificação

`src/server.py` não rodava via `python src/server.py`: o diretório do script
(`src/`) entrava no `sys.path` no lugar da raiz e os `from src import ...`
falhavam com `ModuleNotFoundError: No module named 'src'`. Adicionado o bootstrap
de `sys.path` (mesmo padrão do `build_index.py`). Sem essa correção a Entrega 5
não subia em máquina limpa. (Também: `main.py` passou a normalizar o enum
`Veredito` para `.value` no painel do parecer — Python 3.12 imprimia o repr.)

## ⚠️ Avisos honestos

- **Sem GPU** torna a inferência lenta em CPU. Modelos menores (`llama3.2:1b`,
  `phi3`) são bem mais rápidos que os maiores. Com GPU fica em segundos.
- **Qualidade depende do tamanho do modelo.** Modelos pequenos erram alguns juízos
  (ex.: marcar regra bloqueante indevidamente, ou A1 setar `regra_nao_localizada`
  tendo contexto). Modelos maiores melhoram os vereditos sem mudar uma linha de
  código. O **score em si é determinístico** (calculado em Python no A3).
- `data/audit.jsonl` é só log (reescreve a cada `run_demo`). Apague para começar
  limpo (`rm data/audit.jsonl`).
- Encoding: no **console do Windows** os acentos podem sair embaralhados (`N�o`);
  nos arquivos (`audit.jsonl`, saídas dos agentes) está UTF-8 correto. A CLI roda
  bem com `PYTHONUTF8=1`.

## 📌 Resultado verificado nesta máquina (llama3.2:1b)

O demo do caso Joana (US-B2) fechou o pipeline completo, caindo no gate humano:
`veredito=analise_humana · confianca≈0.83 · necessita_humano=True →
estado_final=fila_ana`, com 3 gates disparados e mensagem A5 cordial em pt-BR.
O **score varia entre execuções** (ex.: 0–40) porque o LLM 1b é não-determinístico
nos booleanos que alimentam o A3; o cálculo do score em si é determinístico. Em
modelos maiores os vereditos ficam mais estáveis e próximos do esperado.

## 🧭 Decisões-chave (contexto)

- **LLM local (Ollama), sem Claude** — wrapper único em `src/llm.py` usa
  `format=<JSON Schema do Pydantic>` para saída estruturada. Trocar de modelo =
  variável de ambiente, nada de código.
- **Sem web search** — A1 usa só RAG local (regras pré-curadas + dicas YouTube).
- **Escopo:** US, vistos B1 e B2. Extensível (novo país = `data/rules/<X>.md` +
  `build_index.py`).
- **Tabela de pesos do score** (que não existia nos docs originais) foi definida
  em `data/rules/US-B1.md` / `US-B2.md`; o A3 lê os pesos via RAG.
- Documentação conceitual original em `docs/`. Dúvida de domínio → subagente
  `docs-expert` (`.claude/agents/docs-expert.md`).
