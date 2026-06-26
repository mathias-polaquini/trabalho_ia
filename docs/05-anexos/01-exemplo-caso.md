# 01. Caso de Uso — Ponta a Ponta

> Anexo 1 — caso de uso completo, mostrando todos os agentes em ação

## Cenário

**Cliente:** Joana Silva, 34 anos, brasileira, casada, sem filhos.
**Pedido:** visto de turismo para o **Japão**, viagem de 15 dias em
agosto de 2026, ida a Tóquio e Quioto.

## Etapas

### 1. Abertura (Camila)

Camila abre o pedido e cria o dossiê `D-12345`. Joana envia:

- Passaporte (validade 2028-01)
- CPF e RG
- 3 contracheques
- Carta do empregador
- Extrato bancário dos últimos 3 meses
- Reserva de hotel
- Passagem de ida (ida em 12/08, volta em 27/08)

### 2. A1 — Buscador de Regras

**Entrada:** `pais=JP, tipo_visto=turismo, data=2026-06-11`

**Saída:**
```json
{
  "pais": "JP",
  "tipo_visto": "turismo",
  "requisitos": [
    "Passaporte válido por toda a estadia",
    "Comprovante de hospedagem",
    "Comprovante financeiro (¥/dia)",
    "Itinerário de viagem"
  ],
  "documentos_obrigatorios": [
    "formulario_visa_application",
    "foto_3x4",
    "passagem_de_volta"
  ],
  "fontes": [
    { "url": "https://www.moj.go.jp/isa/...", "data": "2025-11-20" }
  ]
}
```

### 3. A2 — Analisador de Perfil

**Entrada:** dossiê completo

**Saída:**
```json
{
  "pessoais": { "nome": "Joana Silva", "idade": 34,
                "nacionalidade": "BR" },
  "financeiro": { "renda_mensal": "BRL 12.000",
                  "patrimonio_estimado": "BRL 85.000",
                  "emprego": "estável há 3 anos" },
  "lacos": [ { "tipo": "conjuge", "pais": "BR" } ],
  "viagens": [ { "pais": "AR", "ano": 2024 } ],
  "flags_risco": []
}
```

### 4. A4 — Revisor de Documentos

**Saída:**
```json
[
  { "doc": "passaporte",        "presente": true,  "valido": true,
    "validade": "2028-01" },
  { "doc": "passagem_de_volta", "presente": true,  "valido": true,
    "validade": "2026-08-27" },
  { "doc": "foto_3x4",          "presente": false,
    "observacao": "solicitar ao candidato" }
]
```

→ A5 já é acionado em paralelo para pedir a foto faltante.

### 5. A3 — Avaliador de Elegibilidade

**Saída:**
```json
{
  "score": 78,
  "veredito": "analise_humana",
  "motivos": [
    "renda acima do mínimo exigido",
    "laços familiares no Brasil demonstrados",
    "histórico de viagem limpo"
  ],
  "pendencias": [ "foto_3x4 não anexada" ],
  "confianca": 0.72
}
```

### 6. Ana (humana no loop)

Ana vê: score 78, confiança 0.72, foto pendente. Decide:

> "Parecer coerente. Aguardar foto e liberar aprovação."

Após Joana enviar a foto, A4 confirma e A3 muda o veredito para
`aprovado`.

### 7. A5 — Comunicador

**Saída (pt-BR):**
```json
{
  "idioma": "pt-BR",
  "mensagem": "Oi, Joana! Sua análise foi concluída e seu pedido de visto de turismo para o Japão foi aprovado. Em até 2 dias úteis você receberá as instruções finais para retirada do passaporte com o visto.",
  "proximos_passos": [
    "Aguardar contato do consulado em 2 dias úteis",
    "Levar o passaporte original na data marcada"
  ]
}
```

Camila revisa, ajusta um tom, e envia.
