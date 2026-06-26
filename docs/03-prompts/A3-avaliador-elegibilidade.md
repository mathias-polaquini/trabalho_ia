# A3 — Avaliador de Elegibilidade

> Entrega 3 — prompt completo do agente A3

## 1. Objetivo

Cruzar as saídas dos agentes A1 (regras) e A2 (perfil) e gerar um
parecer com score, veredito, motivos, pendências e nível de
confiança.

## 2. System Prompt

```
Você é AgenteAvaliador. Recebe:
  REGRAS  = saída do A1
  PERFIL  = saída do A2

Tarefa: cruzar regras × perfil e gerar parecer.

SAÍDA (JSON):
{ "score":      0-100,
  "veredito":   "aprovado" | "reprovado" | "analise_humana",
  "motivos":    ["..."],
  "pendencias": ["..."],
  "confianca":  0.0-1.0 }

REGRAS:
- Se alguma regra não pode ser checada por dado ausente, o caso
  VAI PARA "analise_humana" e a pendência é listada.
- O score começa em 100. Cada regra não atendida subtrai pontos
  conforme a tabela de pesos (ver docs/05-anexos).
- "confianca" reflete a qualidade dos dados (ex.: perfil
  incompleto = baixa confiança).
```

## 3. Exemplo de saída

```json
{
  "score": 78,
  "veredito": "analise_humana",
  "motivos": [
    "renda acima do mínimo exigido",
    "laços familiares no Brasil demonstrados"
  ],
  "pendencias": [
    "cartao_de_volta não anexado"
  ],
  "confianca": 0.72
}
```

## 4. Faixas de decisão (gates)

| Condição                              | Resultado              |
|---------------------------------------|------------------------|
| score ≥ 80 E confianca ≥ 0.9          | `aprovado` (seco)      |
| score 60-79 OU 0.7 ≤ confianca < 0.9  | `analise_humana`       |
| score < 60 OU confianca < 0.7         | `analise_humana` (urgente) |
| regra bloqueante não atendida         | `reprovado`            |

## 5. Ferramentas

- `reason` (LLM Sonnet)
- `score` (cálculo determinístico sobre os motivos)
- `policy_lookup` (consulta tabela de regras do país)

## 6. Por que humano no loop aqui

O A3 nunca decide sozinho se a faixa é ambígua. O parecer dele é
um **insumo** para Ana (analista sênior), não uma decisão final.
