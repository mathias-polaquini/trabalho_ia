# 02. Referências e Ferramentas

> Anexo 2 — fontes oficiais e ferramentas citadas na documentação

## Modelos de Linguagem (LLM)

| Modelo              | Uso no projeto                                |
|---------------------|-----------------------------------------------|
| Claude Sonnet 4.6   | Raciocínio, A3 (avaliação), prompts críticos  |
| Claude Haiku 4.5    | Triagem, A5 (resposta), tarefas simples       |
| Embeddings (futuro) | Busca semântica em regras e documentos       |

## Orquestração e Frameworks

- **LangGraph** — state machine por dossiê, controle fino de fluxo
- **CrewAI** — alternativa mais simples para até 3 agentes
- **Pydantic** (Python) ou **Zod** (Node) — validação de schema JSON
- **Tesseract / Google Document AI** — OCR de PDFs e imagens

## Armazenamento

- **PostgreSQL** — metadados dos dossiês
- **S3** — PDFs originais, com criptografia KMS
- **Redis** — cache de regras por país (TTL 24h)
- **OpenSearch** — busca em logs de auditoria

## Observabilidade

- **JSON Lines** — logs estruturados por chamada
- **Langfuse** — tracing de chamadas LLM
- **Grafana + Prometheus** — métricas de latência, custo, retry

## Segurança

- **KMS** (AWS / GCP) — criptografia at-rest
- **Vault** — segredos (API keys, tokens de consulado)
- **OPA (Open Policy Agent)** — gates de human-in-the-loop

## Apresentação

- **PptxGenJS 4.0.1** — geração do PPTX via Node
- **pptx-to-pdf 0.1.3** — conversão para PDF

## Inspiração e padrões

- Anthropic — *Building Effective Agents* (out/2024)
- LangChain — *Multi-Agent Collaboration* patterns
- OpenAI — *Evals* methodology para medição de concordância
  agente × humano
