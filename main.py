"""Interface CLI do MVP Multi-Agente de Vistos (argparse + rich).

Roda o fluxo completo (A1→A2→A4→A3→gate→A5) sobre um dossiê e apresenta o
resultado formatado no terminal.

Uso:
    .venv/Scripts/python main.py --dossie D-12345 --pais US --tipo B2
    .venv/Scripts/python main.py --dossie D-12345 --force-human

Requer Ollama rodando com o modelo baixado (ver README). Sem Ollama, o pipeline
LLM não roda.
"""

from __future__ import annotations

import argparse

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.orchestrator import executar_fluxo

console = Console()

_COR_VEREDITO = {
    "aprovado": "green",
    "reprovado": "red",
    "analise_humana": "yellow",
}


def _painel_documentos(documentos: list[dict]) -> Table:
    tabela = Table(title="Documentos (A4)", title_style="bold", expand=True)
    tabela.add_column("Documento")
    tabela.add_column("Presente")
    tabela.add_column("Válido")
    tabela.add_column("Validade")
    tabela.add_column("Observação")
    for d in documentos:
        presente = "✓" if d["presente"] is True else ("ilegível" if d["presente"] == "ilegivel" else "✗")
        valido = "—" if d.get("valido") is None else ("✓" if d["valido"] else "✗")
        tabela.add_row(
            d["doc"], presente, valido, d.get("validade") or "—", d.get("observacao") or "",
        )
    return tabela


def _painel_parecer(parecer: dict) -> Panel:
    # model_dump() mantém o enum como membro; em Python 3.12 a f-string de um
    # `str, Enum` imprime o repr (Veredito.ANALISE_HUMANA). Normaliza p/ o valor.
    veredito = getattr(parecer["veredito"], "value", parecer["veredito"])
    cor = _COR_VEREDITO.get(veredito, "white")
    linhas = [
        f"[bold]Score:[/bold] {parecer['score']}/100",
        f"[bold]Veredito:[/bold] [{cor}]{veredito}[/{cor}]",
        f"[bold]Confiança:[/bold] {parecer['confianca']}",
    ]
    if parecer.get("motivos"):
        linhas.append("\n[bold]Motivos:[/bold]")
        linhas += [f"  • {m}" for m in parecer["motivos"]]
    if parecer.get("pendencias"):
        linhas.append("\n[bold]Pendências:[/bold]")
        linhas += [f"  • {p}" for p in parecer["pendencias"]]
    return Panel("\n".join(linhas), title="Parecer (A3)", border_style=cor)


def _painel_mensagem(mensagem: dict) -> Panel:
    corpo = mensagem["mensagem"]
    if mensagem.get("proximos_passos"):
        corpo += "\n\n[bold]Próximos passos:[/bold]\n"
        corpo += "\n".join(f"  {i}. {p}" for i, p in enumerate(mensagem["proximos_passos"], 1))
    return Panel(corpo, title=f"Mensagem ao cliente (A5) — {mensagem.get('idioma', 'pt-BR')}",
                 border_style="cyan")


def main() -> int:
    ap = argparse.ArgumentParser(
        prog="main.py", description="MVP Multi-Agente de Revisão de Vistos (US / B1-B2)"
    )
    ap.add_argument("--dossie", default="D-12345", help="ID do dossiê (data/dossiers/)")
    ap.add_argument("--pais", default="US", help="País do visto (ex.: US)")
    ap.add_argument("--tipo", default="B2", help="Tipo de visto (B1 ou B2)")
    ap.add_argument("--idioma", default="pt-BR", help="Idioma da mensagem ao cliente")
    ap.add_argument("--force-human", action="store_true",
                    help="Força gate humano (cliente solicitou revisão)")
    args = ap.parse_args()

    console.rule(f"[bold]Análise do dossiê {args.dossie} — {args.pais} {args.tipo}")
    with console.status("Executando pipeline multiagente (A1→A2→A4→A3→A5)..."):
        estado = executar_fluxo(
            args.dossie, args.pais, args.tipo,
            force_human=args.force_human, idioma=args.idioma,
        )

    console.print(_painel_documentos(estado["documentos"]["documentos"]))
    console.print(_painel_parecer(estado["parecer"]))

    cor_gate = "yellow" if estado["necessita_humano"] else "green"
    gate_txt = (
        f"[{cor_gate}]necessita humano: {estado['necessita_humano']}[/{cor_gate}]\n"
        f"motivos: {', '.join(estado['motivos_gate']) or 'nenhum gate disparado'}\n"
        f"[bold]estado final:[/bold] {estado['estado_final']}"
    )
    console.print(Panel(gate_txt, title="Gate humano (orquestrador)", border_style=cor_gate))
    console.print(_painel_mensagem(estado["mensagem"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
