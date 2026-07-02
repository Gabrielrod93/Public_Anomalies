from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Anomalias em Gastos", layout="wide")

st.title("Deteccao de Anomalias em Gastos Publicos")
st.caption("Pipeline de portfolio: Isolation Forest + explicacao estatistica")

ranking_path = Path("reports/ranking_anomalias.csv")
if not ranking_path.exists():
    st.warning("Arquivo reports/ranking_anomalias.csv nao encontrado. Rode train e infer primeiro.")
    st.stop()

df = pd.read_csv(ranking_path, parse_dates=["data_pagamento"])

c1, c2, c3 = st.columns(3)
c1.metric("Registros", len(df))
c2.metric("Score maximo", f"{df['score_final'].max():.2f}")
c3.metric("Score medio", f"{df['score_final'].mean():.2f}")

st.subheader("Top suspeitas")
st.dataframe(df.head(50), use_container_width=True)

st.subheader("Distribuicao de score")
st.bar_chart(df["score_final"].head(100))
