# 03. Personas e Tarefas

> Entrega 1 — três personas, **quatro tarefas** cada

## Persona 1 — Ana (Analista Sênior)

**Perfil:** 5+ anos de experiência em consultoria de imigração. Valida
pareceres, lida com casos de exceção e bate o martelo final em
situações ambíguas.

| # | Tarefa                                                              |
|---|---------------------------------------------------------------------|
| 1 | Revisar pareceres gerados pelo agente avaliador e aprovar/rejeitar  |
| 2 | Aprofundar casos ambíguos com busca em fontes oficiais              |
| 3 | Atualizar o catálogo de regras por país quando há mudanças          |
| 4 | Gerar relatório executivo final para o cliente                      |

**Como a IA ajuda:** automatiza a pesquisa em fontes e entrega um
parecer com motivos; Ana só entra quando o caso é ambíguo ou de
alto risco.

---

## Persona 2 — Bruno (Analista Pleno)

**Perfil:** 2–4 anos de experiência. Faz a triagem inicial e acompanha
30+ pedidos por semana.

| # | Tarefa                                                                 |
|---|------------------------------------------------------------------------|
| 1 | Triar pedidos novos e organizar a fila por país e urgência             |
| 2 | Anexar e conferir documentos do candidato no dossiê                    |
| 3 | Validar a extração de dados feita pelo agente de perfil                |
| 4 | Encaminhar parecer preliminar ao sênior para revisão                   |

**Como a IA ajuda:** automatiza a extração de dados e a validação
documental; Bruno só confere exceções.

---

## Persona 3 — Camila (Atendente ao Cliente)

**Perfil:** ponto de contato com o solicitante. Cuida do onboarding,
tira dúvidas e acompanha o status.

| # | Tarefa                                                              |
|---|---------------------------------------------------------------------|
| 1 | Coletar documentos do candidato e checar completude                |
| 2 | Tirar dúvidas sobre requisitos do país de destino                   |
| 3 | Comunicar o status do pedido ao solicitante                        |
| 4 | Solicitar informações adicionais quando apontado pelo agente        |

**Como a IA ajuda:** gera respostas em linguagem natural sobre
status, prazos e pendências, no idioma do cliente.

---

## Mapa persona × agente

| Tarefa da persona | Agente que apoia                          |
|-------------------|-------------------------------------------|
| Ana 1, 2, 3       | A1 (regras), A3 (avaliação)               |
| Bruno 1, 2, 3     | A2 (perfil), A4 (documentos)              |
| Camila 1, 2, 3, 4 | A5 (comunicação)                          |
| Todos             | Orquestrador (estado, logs, audit trail)  |
