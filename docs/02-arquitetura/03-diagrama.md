# 03. Diagrama de Integrações

> Entrega 2 — como o dossiê trafega e quais sistemas externos entram

```
                ┌─────────────────────────────────────┐
                │         DOSSIÊ DO CANDIDATO         │
                │ (Postgres + S3 para PDFs originais) │
                └─────────────────┬───────────────────┘
                                  │ leitura/escrita
                                  ▼
            ┌─────────────────────────────────────────────┐
            │              ORQUESTRADOR                    │
            │  - state machine por dossiê                  │
            │  - fila de execução (LangGraph)              │
            │  - retry + backoff exponencial               │
            │  - log de auditoria (JSON Lines)              │
            └────┬──────┬──────┬──────┬──────┬─────────────┘
                 │      │      │      │      │
                 ▼      ▼      ▼      ▼      ▼
               A1     A2     A3     A4     A5
                │      │      │      │      │
                ▼      ▼      ▼      ▼      ▼
   fontes    OCR/LLM  raciocínio OCR/LLM  tradução
   oficiais  extrator  c/ schema  revisão  LLM
```

## 4.1 Fluxo de dados por etapa

1. **Coleta (Camila)** — dossiê é criado; orquestrador dispara A1 e A2
   em paralelo
2. **Extração (A2, A4)** — em paralelo, A4 já vai conferindo os docs
3. **Avaliação (A3)** — recebe A1 + A2, gera parecer com score
4. **Decisão (Ana)** — se score≥60 e confianca≥0.7, Ana só valida;
   se não, ela reanalisa manualmente
5. **Comunicação (A5)** — parecer vira mensagem para Camila enviar
6. **Fechamento (Bruno/Camila)** — dossiê arquivado, log completo

## 4.2 Sistemas externos (entram em quais agentes)

| Sistema externo        | Usado por | Para quê                              |
|------------------------|-----------|---------------------------------------|
| Sites `.gov` consulares| A1        | Regras vigentes                       |
| OCR (Tesseract/Cloud)  | A2, A4    | PDFs e imagens                        |
| Postgres + S3          | Todos     | Dossiê e armazenamento de originais   |
| Slack/email interno    | A3 → Ana  | Notificar reanálise humana            |
| WhatsApp/e-mail cliente| A5 → Camila | Envio da resposta ao cliente        |
