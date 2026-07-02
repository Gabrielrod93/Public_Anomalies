#!/usr/bin/env python
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import joblib

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from transparencia_anomalias.ingestao import carregar_dados_csv
from transparencia_anomalias.limpeza import limpar_dados
from transparencia_anomalias.features import gerar_features
from transparencia_anomalias.modelagem import treinar_isolation_forest


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--model-output", required=True)
    p.add_argument("--processed-output", required=True)
    p.add_argument("--max-rows", type=int, default=None)
    p.add_argument("--sep", default=None)
    p.add_argument("--encoding", default=None)
    return p.parse_args()


def main() -> None:
    args = parse_args()
    df = carregar_dados_csv(
        args.input,
        max_rows=args.max_rows,
        sep=args.sep,
        encoding=args.encoding,
    )
    df = limpar_dados(df)
    df = gerar_features(df)
    model = treinar_isolation_forest(df)

    Path(args.model_output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.processed_output).parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, args.model_output)
    df.to_csv(args.processed_output, index=False)

    print(f"Modelo salvo em: {args.model_output}")
    print(f"Dados processados em: {args.processed_output}")


if __name__ == "__main__":
    main()
