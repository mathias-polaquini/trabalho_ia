"""Roda o caso Joana ponta a ponta (A1→A2→A4→A3→A5).

Uso:
    .venv/Scripts/python scripts/run_demo.py --dossie D-12345 --pais US --tipo B2
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.orchestrator import executar_fluxo  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Demo ponta a ponta do MVP de vistos")
    ap.add_argument("--dossie", default="D-12345")
    ap.add_argument("--pais", default="US")
    ap.add_argument("--tipo", default="B2")
    ap.add_argument("--force-human", action="store_true")
    args = ap.parse_args()

    estado = executar_fluxo(
        args.dossie, args.pais, args.tipo, force_human=args.force_human
    )

    parecer = estado["parecer"]
    print("\n=== PARECER (A3) ===")
    print(f"score={parecer['score']} veredito={parecer['veredito']} "
          f"confianca={parecer['confianca']}")
    print("motivos:", parecer["motivos"])
    print("pendencias:", parecer["pendencias"])
    print(f"\nnecessita_humano: {estado['necessita_humano']} "
          f"({', '.join(estado['motivos_gate']) or 'nenhum gate'})")
    print(f"estado_final: {estado['estado_final']}")
    print("\n=== MENSAGEM AO CLIENTE (A5) ===")
    print(json.dumps(estado["mensagem"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
