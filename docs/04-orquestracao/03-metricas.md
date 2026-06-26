# 03. Métricas de Sucesso

> Entrega 3 — KPIs e metas em 3 meses

## 1. Tabela de indicadores

| Indicador                                  | Meta (3 meses)     | Como medir                              |
|--------------------------------------------|--------------------|-----------------------------------------|
| Tempo médio por pedido                     | de 6h → 35 min     | timestamp abertura → fechamento         |
| Aderência ao checklist de documentos       | 82% → 97%          | A4 vs. checklist A1                     |
| Concordância agente × humano               | ≥ 90%              | parecer A3 vs. decisão final de Ana     |
| Aprovações corretamente sinalizadas        | ≥ 95%              | auditoria semanal de Ana                |
| Satisfação do cliente (NPS)                | +20 pontos         | pesquisa pós-pedido                     |
| Custo por análise (LLM + infra)            | -65%               | soma de tokens + tempo de computação    |
| Pedidos analisados por analista por semana | 30 → 70            | contagem por usuário                    |

## 2. Como medimos concordância agente × humano

A cada decisão final de Ana, o sistema compara:

- O que o A3 sugeriu (aprovado / reprovado / reanálise)
- O que Ana decidiu (aprovado / reprovado / reanálise)

Concordância = % de vezes que batem. Meta ≥ 90% em 3 meses.

Se a concordância cair, investigamos:

1. As regras do A1 estão atualizadas?
2. A qualidade dos dados do A2 caiu?
3. Ana está mais/menos criteriosa que o A3?

## 3. Métricas de saúde do sistema

| Sinal                       | Limite saudável |
|-----------------------------|-----------------|
| Taxa de retry por agente    | < 5%            |
| Latência P95 do A3          | < 8s            |
| Custo médio por dossiê      | < US$ 0,30      |
| Casos "regra_nao_localizada"| < 2%            |
| Logs de prompt injection    | monitorar       |

## 4. Quando a meta é considerada atingida

**Go/No-Go** após 3 meses para escalar para outros países:

- ≥ 4 dos 6 indicadores primários atingidos
- Concordância agente × humano ≥ 90%
- NPS não regrediu vs. baseline
- Nenhum incidente de privacidade no período
