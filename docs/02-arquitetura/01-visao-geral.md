# 01. Visão Geral da Arquitetura

> Entrega 2 — como o sistema é montado

## 1.1 Filosofia

- **Especialização**: cada agente tem uma função única e ferramentas
  dedicadas
- **Composição**: agentes simples combinados entregam um sistema
  complexo
- **Observabilidade**: cada transição é logada (audit trail completo)
- **Humano no loop**: decisões finais são sempre de um analista

## 1.2 Componentes principais

```
+-----------------------------------------------------------+
|                   DOSSIÊ DO CANDIDATO                     |
|   (dados pessoais, documentos, histórico de mensagens)    |
+----------------------------+------------------------------+
                             |
                             v
+-----------------------------------------------------------+
|                  ORQUESTRADOR (LangGraph)                 |
|  - roteia tarefas                                         |
|  - agrega resultados                                      |
|  - mantém estado do dossiê                                |
|  - decide quando acionar humano                           |
+--+--------+----------+-----------+-----------+------------+
   |        |          |           |           |
   v        v          v           v           v
+------+ +-------+ +---------+ +---------+ +---------+
|  A1  | |  A2   | |   A3    | |   A4    | |   A5    |
|REGRA-| |PERFIL | |AVALIADOR| | REVISOR | |COMUNICA-|
|  S   | |       | |         | |  DE DOCS| |  DOR    |
+--+---+ +---+---+ +----+----+ +----+----+ +----+----+
   |         |          |           |            |
   v         v          v           v            v
 fontes   OCR/JSON   score +     checklist   mensagem
 oficiais extracao   veredito   docs         ao cliente
```

## 1.3 Stack proposta

| Camada              | Tecnologia sugerida                  |
|---------------------|--------------------------------------|
| LLM principal       | Claude Sonnet 4.6 (foco + JSON)      |
| LLM barato/tarefas  | Claude Haiku 4.5 (classificação)     |
| Orquestração        | LangGraph ou CrewAI                  |
| Validação de schema | Pydantic (Python) ou Zod (Node)      |
| Banco de dossiês    | Postgres + S3 para PDFs              |
| Auditoria           | Log estruturado em JSON Lines         |
| Front-end cliente   | Chat em Next.js (não incluso na v1)   |

## 1.4 Princípios de design

1. **Falha explícita** — se uma fonte oficial não responde, o caso
   vai para "reanálise humana", nunca é autoaprovado
2. **Schema em toda saída** — cada agente devolve JSON validável; saída
   fora do contrato é rejeitada e retentada
3. **Ferramentas isoladas** — um agente não tem acesso às ferramentas
   dos outros
4. **Custo sob controle** — Haiku para triagem, Sonnet para
   raciocínio, cache de regras por país
