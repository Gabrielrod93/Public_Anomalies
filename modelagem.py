from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

COLUNAS_MODELO = [
    "valor",
    "log_valor",
    "z_robusto_valor_global",
    "desvio_orgao",
    "z_orgao",
    "freq_fornecedor",
    "mes",
    "dia_semana",
]


@dataclass
class ResultadoPontuacao:
    df_resultado: pd.DataFrame


def _get_X(df: pd.DataFrame) -> np.ndarray:
    return df[COLUNAS_MODELO].fillna(0.0).astype(float).to_numpy()


def treinar_isolation_forest(df_features: pd.DataFrame, random_state: int = 42) -> IsolationForest:
    X = _get_X(df_features)
    model = IsolationForest(n_estimators=300, contamination="auto", random_state=random_state, n_jobs=-1)
    model.fit(X)
    return model


def pontuar_anomalias(df_features: pd.DataFrame, modelo: IsolationForest) -> ResultadoPontuacao:
    X = _get_X(df_features)
    score_iforest = -modelo.score_samples(X)
    score_robusto = np.abs(df_features["z_robusto_valor_global"].to_numpy())

    norm_if = (score_iforest - score_iforest.mean()) / (score_iforest.std() if score_iforest.std() else 1.0)
    norm_rb = (score_robusto - score_robusto.mean()) / (score_robusto.std() if score_robusto.std() else 1.0)
    score_final = 0.7 * norm_if + 0.3 * norm_rb

    out = df_features.copy()
    out["score_iforest"] = score_iforest
    out["score_robusto"] = score_robusto
    out["score_final"] = score_final
    out["is_anomalia"] = score_final > np.quantile(score_final, 0.95)
    return ResultadoPontuacao(df_resultado=out)
