# 02. Segurança e Human-in-the-Loop

> Entrega 3 — guardrails, PII e gates de decisão humana

## 1. Por que humano no loop

Decisões de visto têm **alto impacto** na vida do solicitante. Mesmo
um modelo muito bom pode:

- Interpretar mal uma regra nova
- Trocar país de destino por similaridade
- Não perceber um sinal humano que só o analista reconhece
  (ex.: cliente prestes a se casar, viagem a trabalho urgente)

Por isso, **nenhum agente fecha um pedido sozinho**. A decisão final
sempre é da Ana (analista sênior).

## 2. Gates de humano (regras duras)

| Condição                                     | Quem entra   |
|----------------------------------------------|--------------|
| `veredito = analise_humana`                  | Ana          |
| `score < 60`                                 | Ana (urgente)|
| `confianca < 0.7`                            | Ana          |
| Regra oficial não localizada                 | Ana          |
| Cliente solicitou revisão                    | Ana          |
| País não suportado na v1                     | Ana + Bruno  |

## 3. Privacidade e PII

- **Mascaramento** de CPF, passaporte e endereço em todos os logs
- **Criptografia at-rest** dos PDFs originais (S3 + KMS)
- **Criptografia in-transit** (TLS 1.3)
- **Retenção** de dossiês: 5 anos (regulamentação local) →
  expurgo automático
- **Sem uso de dados em treinamento** — opt-out explícito nos
  contratos com fornecedores de LLM

## 4. Guardrails de LLM

| Risco                          | Mitigação                                   |
|--------------------------------|---------------------------------------------|
| Alucinação de regra            | A1 só consulta fontes oficiais + data       |
| Saída fora de schema           | Validação Pydantic + retry com T baixa      |
| Prompt injection via dossiê    | Sanitização + system prompt blindado        |
| Vazamento de prompt interno    | A5 nunca expõe o JSON do A3 ao cliente      |
| Custo descontrolado            | Limite de tokens por chamada + alerta        |

## 5. Auditoria

- Toda chamada a LLM é logada (prompt + output + custo)
- Toda decisão de aprovação tem **trilha de evidências**
  (quais regras foram checadas, quais documentos)
- Logs são imutáveis (write-once no S3)
- Ana pode **reverter** qualquer decisão tomada pelo sistema
