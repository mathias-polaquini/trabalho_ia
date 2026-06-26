---
pais: US
tipo_visto: B1
categoria: regra_oficial
fonte_url: https://travel.state.gov/content/travel/en/us-visas/business.html
fonte_data: 2025-10-01
---

# Estados Unidos — Visto B1 (negócios)

> Regras pré-curadas para o MVP. Material educacional — não substitui a
> orientação oficial do Departamento de Estado dos EUA.

## Requisitos vigentes

- Passaporte válido por pelo menos 6 meses além do período pretendido de estadia.
- Formulário DS-160 preenchido e enviado.
- Propósito de negócios admissível: reuniões, negociação de contratos,
  conferências, consultas com sócios. **Não autoriza emprego remunerado nos EUA.**
- Carta do empregador ou da empresa descrevendo o objetivo e a duração da viagem.
- Comprovação de que as despesas serão custeadas (pela empresa ou pelo viajante).
- Comprovação de vínculos com o país de residência e intenção de retorno.
- Entrevista consular agendada (taxa MRV paga).

## Documentos obrigatórios

- formulario_ds160
- foto_5x5
- passaporte
- comprovante_pagamento_taxa_mrv
- carta_empregador
- comprovante_vinculo_brasil

## Documentos recomendados (não bloqueantes)

- agenda_reunioes
- comprovante_financeiro

## Tabela de pesos do score (consumida pelo A3)

Score começa em 100. Cada regra **não atendida** subtrai o peso abaixo.
Regra `bloqueante` não atendida força veredito `reprovado`.

| Regra                                            | Peso | Bloqueante |
|--------------------------------------------------|------|------------|
| Passaporte válido (6+ meses)                     | 30   | sim        |
| Propósito de negócios admissível (não emprego)   | 25   | sim        |
| Carta do empregador / da empresa                 | 20   | não        |
| Vínculos fortes com o país de origem             | 15   | não        |
| Comprovação de custeio da viagem                 | 10   | não        |

## Notas para o A3

- "nao_verificavel" (dado ausente no perfil) **não** subtrai score, mas reduz a
  confiança e empurra o caso para `analise_humana`.
- Dicas de YouTube (`categoria: dica_youtube`) são contexto humano de peso
  menor: nunca derrubam o score sozinhas.
