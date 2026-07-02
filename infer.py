#!/usr/bin/env python
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from transparencia_anomalias.modelagem import pontuar_anomalias
from transparencia_anomalias.relatorios import gerar_ranking


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--top-k", type=int, default=100)
    return p.parse_args()


def main() -> None:
    args = parse_args()
    df = pd.read_csv(args.input, parse_dates=["data_pagamento"])
    model = joblib.load(args.model)
    pontuado = pontuar_anomalias(df, model).df_resultado
    ranking = gerar_ranking(pontuado, top_k=args.top_k)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    ranking.to_csv(args.output, index=False)
    print(f"Ranking salvo em: {args.output}")


if __name__ == "__main__":
    main()
