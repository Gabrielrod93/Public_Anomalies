from __future__ import annotations

import re
import unicodedata

import pandas as pd

COLUNAS_OBRIGATORIAS = ["orgao", "fornecedor", "valor", "data_pagamento", "modalidade"]

ALIAS_COLUNAS = {
    "orgao": [
        "orgao",
        "orgao_nome",
        "nome_orgao",
        "orgao_superior",
        "orgao_vinculado",
        "unidade_gestora",
    ],
    "fornecedor": [
        "fornecedor",
        "nome_fornecedor",
        "favorecido",
        "favorecido_nome",
        "credor",
        "credor_nome",
        "beneficiario",
        "vencedor",
        "nome_vencedor",
        "fornecedor_vencedor",
        "responsavel_pela_licitacao",
    ],
    "valor": [
        "valor",
        "valor_pago",
        "valor_liquido",
        "valor_empenhado",
        "valor_despesa",
        "valor_estimado",
        "valor_global",
        "valor_homologado",
        "valor_total",
    ],
    "data_pagamento": [
        "data_pagamento",
        "data_pagto",
        "data",
        "data_emissao",
        "data_lancamento",
        "data_e_hora_de_abertura",
        "data_abertura",
    ],
    "modalidade": [
        "modalidade",
        "modalidade_licitacao",
        "modalidade_compra",
        "tipo_licitacao",
    ],
}


def _normalizar_nome_coluna(coluna: str) -> str:
    texto = unicodedata.normalize("NFKD", str(coluna)).encode("ascii", "ignore").decode("ascii")
    texto = texto.strip().lower()
    texto = re.sub(r"[^a-z0-9]+", "_", texto)
    texto = re.sub(r"_+", "_", texto).strip("_")
    return texto


def _normalizar_texto_valor(valor: object) -> str:
    texto = unicodedata.normalize("NFKD", str(valor)).encode("ascii", "ignore").decode("ascii")
    return texto.strip().upper()


def _detectar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    mapa_normalizado: dict[str, str] = {}
    for col in df.columns:
        mapa_normalizado[_normalizar_nome_coluna(col)] = col

    renomear: dict[str, str] = {}
    for canonica, aliases in ALIAS_COLUNAS.items():
        for alias in aliases:
            original = mapa_normalizado.get(alias)
            if original is not None:
                renomear[original] = canonica
                break

    out = df.rename(columns=renomear).copy()
    if "modalidade" not in out.columns:
        out["modalidade"] = "NAO_INFORMADA"
    return out


def _parse_valor(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")

    as_str = series.astype(str).str.strip()
    as_str = as_str.str.replace(r"R\$", "", regex=True)
    as_str = as_str.str.replace(" ", "", regex=False)
    as_str = as_str.str.replace(".", "", regex=False)
    as_str = as_str.str.replace(",", ".", regex=False)
    return pd.to_numeric(as_str, errors="coerce")


def _parse_data(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series, errors="coerce", dayfirst=True)
    faltantes = parsed.isna()
    if faltantes.any():
        parsed.loc[faltantes] = pd.to_datetime(series.loc[faltantes], errors="coerce", dayfirst=False)
    return parsed


def limpar_dados(df: pd.DataFrame) -> pd.DataFrame:
    df = _detectar_colunas(df)
    faltantes = [c for c in COLUNAS_OBRIGATORIAS if c not in df.columns]
    if faltantes:
        raise ValueError(f"Colunas obrigatorias ausentes: {faltantes}")

    clean = df.copy()
    clean["orgao"] = clean["orgao"].map(_normalizar_texto_valor)
    clean["fornecedor"] = clean["fornecedor"].map(_normalizar_texto_valor)
    clean["modalidade"] = clean["modalidade"].map(_normalizar_texto_valor)

    clean["valor"] = _parse_valor(clean["valor"])
    clean["data_pagamento"] = _parse_data(clean["data_pagamento"])

    clean = clean.dropna(subset=["valor", "data_pagamento"])
    clean = clean[clean["valor"] >= 0]
    return clean.reset_index(drop=True)
