#!/usr/bin/env python
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Executa pipeline completo com dados reais do Portal")
    p.add_argument("--token", required=True, help="Token da API")
    p.add_argument("--ano", type=int, required=True)
    p.add_argument("--mes", type=int, required=True)
    p.add_argument("--paginas", type=int, default=10)
    p.add_argument("--tamanho-pagina", type=int, default=100)
    p.add_argument("--top-k", type=int, default=100)
    return p.parse_args()


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def main() -> None:
    args = parse_args()
    py = sys.executable
    root = Path(__file__).resolve().parents[1]

    raw = root / "data" / "raw" / "despesas_portal.csv"
    processed = root / "data" / "processed" / "despesas_processadas.csv"
    model = root / "models" / "isolation_forest.joblib"
    ranking = root / "reports" / "ranking_anomalias.csv"

    run(
        [
            py,
            str(root / "scripts" / "fetch_portal_data.py"),
            "--token",
            args.token,
            "--ano",
            str(args.ano),
            "--mes",
            str(args.mes),
            "--paginas",
            str(args.paginas),
            "--tamanho-pagina",
            str(args.tamanho_pagina),
            "--output",
            str(raw),
        ]
    )

    run(
        [
            py,
            str(root / "scripts" / "train.py"),
            "--input",
            str(raw),
            "--model-output",
            str(model),
            "--processed-output",
            str(processed),
        ]
    )

    run(
        [
            py,
            str(root / "scripts" / "infer.py"),
            "--input",
            str(processed),
            "--model",
            str(model),
            "--output",
            str(ranking),
            "--top-k",
            str(args.top_k),
        ]
    )

    print("Pipeline completo finalizado com sucesso.")
    print(f"Ranking gerado em: {ranking}")


if __name__ == "__main__":
    main()
