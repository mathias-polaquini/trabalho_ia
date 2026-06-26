"""Orquestrador — coordena A1–A5, aplica os gates humanos e registra auditoria.

Fluxo (docs/04-orquestracao/01-fluxo.md): A1 (regras) e A2 (perfil) em paralelo;
A4 (documentos) após A1 entregar a lista de obrigatórios; A3 (avaliação) após
A1+A2+A4; gate humano; A5 (comunicação). No MVP roda sequencialmente — a ordem
de dependência é a mesma de um grafo paralelo.

Gates humanos (hard, do CLAUDE.md): veredito=analise_humana, score<60,
confianca<0.7, regra oficial não localizada, cliente solicitou revisão.
"""

from __future__ import annotations

from src import audit, config
from src.agents import (
    a1_regras,
    a2_perfil,
    a3_avaliador,
    a4_documentos,
    a5_comunicador,
)
from src.schemas import Veredito


def _gate_humano(regras, parecer, force_human: bool) -> tuple[bool, list[str]]:
    motivos: list[str] = []
    if force_human:
        motivos.append("cliente solicitou revisão")
    if regras.status == "regra_nao_localizada":
        motivos.append("regra oficial não localizada")
    if parecer.veredito == Veredito.ANALISE_HUMANA:
        motivos.append("veredito do A3 = analise_humana")
    if parecer.score < config.SCORE_MINIMO:
        motivos.append(f"score < {config.SCORE_MINIMO}")
    if parecer.confianca < config.CONFIANCA_MINIMA:
        motivos.append(f"confianca < {config.CONFIANCA_MINIMA}")
    return (len(motivos) > 0, motivos)


def executar_fluxo(
    dossie_id: str,
    pais: str = config.PAIS_PADRAO,
    tipo_visto: str = "B2",
    *,
    force_human: bool = False,
    idioma: str = "pt-BR",
) -> dict:
    """Roda A1→A2→A4→A3→(gate)→A5 e devolve o estado final."""
    audit.registrar(dossie_id=dossie_id, agente="orquestrador", evento="inicio",
                    output={"pais": pais, "tipo_visto": tipo_visto})

    # A1 e A2 (conceitualmente paralelos).
    regras = a1_regras.buscar_regras(pais=pais, tipo_visto=tipo_visto, dossie_id=dossie_id)
    perfil = a2_perfil.analisar_perfil(dossie_id)

    # A4 depende da lista de obrigatórios do A1.
    documentos = a4_documentos.revisar_documentos(
        dossie_id, regras.documentos_obrigatorios
    )

    # A3 cruza tudo.
    parecer = a3_avaliador.avaliar_elegibilidade(
        pais, tipo_visto, regras, perfil, documentos, dossie_id=dossie_id
    )

    necessita_humano, motivos_gate = _gate_humano(regras, parecer, force_human)
    audit.registrar(dossie_id=dossie_id, agente="orquestrador", evento="gate_humano",
                    output={"necessita_humano": necessita_humano, "motivos": motivos_gate})

    # A5 comunica em qualquer caso (Camila revisa antes de enviar).
    mensagem = a5_comunicador.comunicar_cliente(parecer, idioma=idioma, dossie_id=dossie_id)

    estado = {
        "dossie_id": dossie_id,
        "pais": pais,
        "tipo_visto": tipo_visto,
        "regras": regras.model_dump(),
        "perfil": perfil.model_dump(),
        "documentos": documentos.model_dump(),
        "parecer": parecer.model_dump(),
        "necessita_humano": necessita_humano,
        "motivos_gate": motivos_gate,
        "mensagem": mensagem.model_dump(),
        "estado_final": "fila_ana" if necessita_humano else parecer.veredito.value,
    }
    audit.registrar(dossie_id=dossie_id, agente="orquestrador", evento="fim",
                    output={"estado_final": estado["estado_final"]})
    return estado
