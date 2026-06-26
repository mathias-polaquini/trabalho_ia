# 02. Os Cinco Agentes

> Entrega 2 — função, entrada, saída e próximo passo de cada agente

## A1 — Buscador de Regras

| Campo        | Descrição                                                                  |
|--------------|----------------------------------------------------------------------------|
| Função       | Recupera e resume requisitos vigentes do país de destino                   |
| Entrada      | País, tipo de visto, data da consulta                                      |
| Ferramentas  | `web_search` (restrito a domínios `.gov.*` e sites consulares), `fetch`    |
| Saída (JSON) | `requisitos[]`, `documentos_obrigatorios[]`, `fontes[url, data_publicacao]` |
| Próximo      | Alimenta A3 (avaliação) e A4 (checklist de docs)                           |
| Persona-alvo | Ana                                                                        |

## A2 — Analisador de Perfil

| Campo        | Descrição                                                                  |
|--------------|----------------------------------------------------------------------------|
| Função       | Extrai e estrutura dados do candidato a partir do dossiê                  |
| Entrada      | Dossiê (PDF, imagem, texto)                                               |
| Ferramentas  | `ocr_pdf`, `extract_text`, `summarize_fields`                              |
| Saída (JSON) | `pessoais`, `financeiro`, `lacos`, `viagens`, `flags_risco[]`              |
| Próximo      | Alimenta A3 (avaliação) e A4 (validação documental)                        |
| Persona-alvo | Bruno                                                                     |

## A3 — Avaliador de Elegibilidade

| Campo        | Descrição                                                                  |
|--------------|----------------------------------------------------------------------------|
| Função       | Cruza regras (A1) com perfil (A2) e gera parecer                          |
| Entrada      | Saídas de A1 + A2                                                         |
| Ferramentas  | `reason` (LLM Sonnet), `score` (cálculo)                                  |
| Saída (JSON) | `score`, `veredito`, `motivos[]`, `pendencias[]`, `confianca`              |
| Próximo      | **Humano (Ana)** se score<60 ou confianca<0.7                             |
| Persona-alvo | Ana                                                                        |

## A4 — Revisor de Documentos

| Campo        | Descrição                                                                  |
|--------------|----------------------------------------------------------------------------|
| Função       | Confere presença, validade e legibilidade de cada documento exigido        |
| Entrada      | Checklist do A1 + arquivos do candidato                                    |
| Ferramentas  | `ocr_pdf`, `date_parse`, `file_metadata`                                   |
| Saída (JSON) | por doc: `presente`, `valido`, `validade`, `observacao`                   |
| Próximo      | A3 (nota os faltantes) e A5 (pede ao cliente)                              |
| Persona-alvo | Bruno                                                                     |

## A5 — Comunicador ao Cliente

| Campo        | Descrição                                                                  |
|--------------|----------------------------------------------------------------------------|
| Função       | Traduz o parecer em mensagens claras, no idioma do solicitante             |
| Entrada      | Saída do A3 + dados de contato                                            |
| Ferramentas  | `translate`, `compose_message`                                             |
| Saída (JSON) | `mensagem_cliente`, `proximos_passos[]`, `idioma`                          |
| Próximo      | Atendente (Camila) revisa e envia                                          |
| Persona-alvo | Camila                                                                     |

## Diagrama simplificado

```
       A1 ──────►┐
                 ▼
                A3 ────► Humano (Ana) ────► A5 ────► Cliente
       A2 ──────►┤                                    ▲
                 └────► A4 ────► atualiza dossiê ─────┘
```
