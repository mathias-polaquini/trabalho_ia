---
pais: US
tipo_visto: B2
categoria: regra_oficial
fonte_url: https://travel.state.gov/content/travel/en/us-visas/tourism-visit/visitor.html
fonte_data: 2025-10-01
---

# Estados Unidos — Visto B2 (turismo / lazer / tratamento médico)

> Regras pré-curadas para o MVP. Material educacional — não substitui a
> orientação oficial do Departamento de Estado dos EUA.

## Requisitos vigentes

- Passaporte válido por pelo menos 6 meses além do período pretendido de estadia.
- Formulário DS-160 (Online Nonimmigrant Visa Application) preenchido e enviado.
- Comprovação de vínculos fortes com o país de residência (emprego, família,
  patrimônio) que demonstrem intenção de retornar.
- Comprovação financeira suficiente para custear toda a viagem (passagens,
  hospedagem, despesas) sem trabalhar nos EUA.
- Propósito da viagem claramente temporário: turismo, visita a familiares,
  tratamento médico ou eventos sociais.
- Entrevista consular agendada (CGI/MRV pago).

## Documentos obrigatórios

- formulario_ds160
- foto_5x5
- passaporte
- comprovante_pagamento_taxa_mrv
- comprovante_financeiro
- comprovante_vinculo_brasil

## Documentos recomendados (não bloqueantes)

- itinerario_viagem
- reserva_hospedagem
- carta_empregador

## Tabela de pesos do score (consumida pelo A3)

Score começa em 100. Cada regra **não atendida** subtrai o peso abaixo.
Regra `bloqueante` não atendida força veredito `reprovado`.

| Regra                                            | Peso | Bloqueante |
|--------------------------------------------------|------|------------|
| Passaporte válido (6+ meses)                     | 30   | sim        |
| Comprovação financeira suficiente                | 25   | não        |
| Vínculos fortes com o país de origem             | 20   | não        |
| Propósito temporário coerente                    | 15   | não        |
| Histórico de viagem / imigratório limpo          | 10   | não        |

## Notas para o A3

- "nao_verificavel" (dado ausente no perfil) **não** subtrai score, mas reduz a
  confiança e empurra o caso para `analise_humana`.
- Dicas de YouTube (`categoria: dica_youtube`) são contexto humano de peso
  menor: nunca derrubam o score sozinhas, apenas informam motivos/observações.
