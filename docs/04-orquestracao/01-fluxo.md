# 01. Fluxo de Orquestração

> Entrega 3 — como os agentes conversam, em que ordem e quando humano entra

## 1. Passo a passo

1. **Camila** abre o pedido no portal → orquestrador cria o dossiê
2. **A1** (regras) e **A2** (perfil) disparam em **paralelo**
3. **A4** (revisor de documentos) inicia a varredura assim que os
   arquivos chegam
4. **A3** (avaliação) só roda depois que A1 e A2 terminaram
5. A3 classifica em `aprovado`, `reprovado` ou `analise_humana`
6. **Humano (Ana)** entra se:
   - `score < 60` **ou**
   - `confianca < 0.7` **ou**
   - regra bloqueante não foi checada
7. **A5** (comunicação) gera a mensagem para Camila enviar
8. Camila revisa (especialmente em outros idiomas) e envia
9. Dossiê arquivado com **audit trail completo**

## 2. Diagrama de estados do dossiê

```
[criado] ──► [coletando_docs] ──► [triagem]
                                        │
                            ┌───────────┼───────────┐
                            ▼           ▼           ▼
                        [extraindo]  [buscando]  [revisando]
                            (A2)        (A1)        (A4)
                            └─────┬─────┴─────┬─────┘
                                  ▼           ▼
                              [avaliando] (A3)
                                  │
                ┌─────────────────┼──────────────────┐
                ▼                 ▼                  ▼
            [aprovado]    [analise_humana]       [reprovado]
                │                 │
                ▼                 ▼
            [A5 msg]      [fila_ana] → [A5 msg]
                │                 │
                └────────┬────────┘
                         ▼
                    [encerrado]
```

## 3. Política de retry

| Falha                         | Ação                                       |
|-------------------------------|--------------------------------------------|
| Saída fora do JSON Schema     | Retry com mesma temperatura                |
| 2 falhas seguidas no schema   | Retry com temperatura reduzida (0.2)       |
| 3 falhas                      | Caso vai para `analise_humana`             |
| Timeout > 60s                 | Retry único, depois humano                 |
| Fonte oficial indisponível    | Marca `regra_nao_localizada` + humano      |

## 4. Logs e auditoria

Cada transição gera uma entrada JSON Lines:

```json
{
  "ts":         "2026-06-11T20:35:00Z",
  "dossie_id":  "D-12345",
  "agente":     "A3",
  "evento":     "avaliacao",
  "input_hash": "sha256:...",
  "output":     { "score": 78, "veredito": "analise_humana" },
  "duracao_ms": 4321,
  "modelo":     "claude-sonnet-4-6",
  "custo_usd":  0.012
}
```
