from __future__ import annotations

import pandas as pd


def _explicar(row: pd.Series) -> str:
    motivos = []
    if row.get("z_robusto_valor_global", 0) > 3:
        motivos.append("valor muito acima da mediana historica")
    if row.get("z_orgao", 0) > 2:
        motivos.append("fora do padrao do orgao")
    if row.get("freq_fornecedor", 0) <= 2:
        motivos.append("fornecedor pouco recorrente")
    if not motivos:
        motivos.append("combinacao atipica de sinais")
    return "; ".join(motivos)


def gerar_ranking(df_pontuado: pd.DataFrame, top_k: int = 100) -> pd.DataFrame:
    ranking = df_pontuado.sort_values("score_final", ascending=False).copy()
    ranking["explicacao"] = ranking.apply(_explicar, axis=1)
    cols = [
        "orgao",
        "fornecedor",
        "modalidade",
        "data_pagamento",
        "valor",
        "score_final",
        "score_iforest",
        "score_robusto",
        "explicacao",
        "is_anomalia",
    ]
    return ranking[cols].head(top_k).reset_index(drop=True)
