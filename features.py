from __future__ import annotations

import numpy as np
import pandas as pd


def _robust_zscore(series: pd.Series) -> pd.Series:
    med = series.median()
    mad = np.median(np.abs(series - med))
    if mad == 0:
        return pd.Series(np.zeros(len(series)), index=series.index)
    return 0.6745 * (series - med) / mad


def gerar_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["ano"] = out["data_pagamento"].dt.year
    out["mes"] = out["data_pagamento"].dt.month
    out["dia_semana"] = out["data_pagamento"].dt.dayofweek
    out["log_valor"] = np.log1p(out["valor"])
    out["z_robusto_valor_global"] = _robust_zscore(out["valor"]).astype(float)

    media_orgao = out.groupby("orgao")["valor"].transform("mean")
    std_orgao = out.groupby("orgao")["valor"].transform("std").fillna(0.0)
    out["desvio_orgao"] = out["valor"] - media_orgao
    out["z_orgao"] = np.where(std_orgao > 0, out["desvio_orgao"] / std_orgao, 0.0)

    out["freq_fornecedor"] = out.groupby("fornecedor")["fornecedor"].transform("count").astype(float)
    return out
