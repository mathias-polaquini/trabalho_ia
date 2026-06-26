# 01. Cenário-Problema

> Entrega 1 — definição do problema e da indústria-alvo

## 1.1 Contexto da indústria

A indústria de **consultoria de imigração e vistos** atende pessoas
físicas e jurídicas que precisam obter autorização de entrada em
outros países. Cada pedido exige:

- Conhecimento atualizado das **regras do país de destino** (que mudam
  com frequência, em fontes dispersas: sites de consulados, diários
  oficiais, portais governamentais)
- Análise cuidadosa do **perfil do candidato** (documentos pessoais,
  relatórios financeiros, laços familiares, histórico de viagem)
- Cruzamento das duas frentes para emitir um **parecer** (aprovado,
  reprovado ou reanálise)

## 1.2 Dor principal

O trabalho é:

- **Repetitivo** — boa parte é leitura e extração de dados estruturados
  de PDFs
- **Volumoso** — analistas de uma consultoria média cuidam de 30+ pedidos
  por semana
- **Frágil** — uma regra interpretada errado ou um documento passado
  em branco vira atraso, recurso ou negação

## 1.3 Por que multi-agente

Um único LLM fazendo tudo perde qualidade rapidamente. A divisão em
agentes especializados permite:

- Cada agente usar **prompts e ferramentas próprios** (busca oficial,
  OCR, validação de schema, etc.)
- **Validação cruzada** entre o que um agente extrai e o que o outro
  verifica
- Substituir ou atualizar um agente **sem retreinar o sistema todo**
- Colocar **humano no loop** apenas nos pontos de decisão críticos

## 1.4 Resumo executivo

| Aspecto             | Descrição                                                |
|---------------------|----------------------------------------------------------|
| Indústria           | Consultoria de imigração e vistos                        |
| Persona primária    | Analista de visto (pleno e sênior)                       |
| Persona secundária  | Atendente ao cliente                                     |
| Foco da IA          | Triagem, extração, validação e cruzamento                |
| Decisão final       | Humana (analista sênior)                                 |
| Volume esperado     | 30+ pedidos por analista por semana                       |
