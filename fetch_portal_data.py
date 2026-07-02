#!/usr/bin/env python
from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from transparencia_anomalias.portal_transparencia import ColetaConfig, coletar_despesas


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Coleta despesas da API do Portal da Transparencia")
    p.add_argument("--token", required=True, help="Token da API do Portal da Transparencia")
    p.add_argument("--ano", type=int, required=True)
    p.add_argument("--mes", type=int, required=True)
    p.add_argument("--paginas", type=int, default=10)
    p.add_argument("--tamanho-pagina", type=int, default=100)
    p.add_argument("--output", default="data/raw/despesas_portal.csv")
    return p.parse_args()


def main() -> None:
    args = parse_args()

    cfg = ColetaConfig(token=args.token)
    df = coletar_despesas(
        config=cfg,
        ano=args.ano,
        mes=args.mes,
        paginas=args.paginas,
        tamanho_pagina=args.tamanho_pagina,
    )

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)

    print(f"Coleta concluida. Registros: {len(df)}")
    print(f"Arquivo salvo em: {output}")


if __name__ == "__main__":
    main()
