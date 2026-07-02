import pandas as pd

from transparencia_anomalias.limpeza import limpar_dados
from transparencia_anomalias.features import gerar_features
from transparencia_anomalias.modelagem import treinar_isolation_forest, pontuar_anomalias
from transparencia_anomalias.relatorios import gerar_ranking


def test_pipeline_minimo():
    df = pd.DataFrame(
        {
            "orgao": ["A", "A", "B", "B", "C"],
            "fornecedor": ["X", "Y", "X", "Z", "W"],
            "valor": [100, 200, 150, 99999, 130],
            "data_pagamento": ["2025-01-01", "2025-01-02", "2025-01-03", "2025-01-04", "2025-01-05"],
            "modalidade": ["pregao", "pregao", "dispensa", "pregao", "dispensa"],
        }
    )

    clean = limpar_dados(df)
    feat = gerar_features(clean)
    model = treinar_isolation_forest(feat, random_state=0)
    pontuado = pontuar_anomalias(feat, model).df_resultado
    ranking = gerar_ranking(pontuado, top_k=3)

    assert len(ranking) == 3
    assert "score_final" in ranking.columns


def test_limpeza_detecta_colunas_e_formato_brasileiro():
    df = pd.DataFrame(
        {
            "Nome Orgao": ["Saude", "Educacao"],
            "Favorecido": ["Fornecedor A", "Fornecedor B"],
            "Valor Pago": ["R$ 1.234,56", "2.000,00"],
            "Data Pagto": ["01/03/2025", "15/03/2025"],
        }
    )

    clean = limpar_dados(df)

    assert set(["orgao", "fornecedor", "valor", "data_pagamento", "modalidade"]).issubset(clean.columns)
    assert clean.loc[0, "orgao"] == "SAUDE"
    assert clean.loc[0, "valor"] == 1234.56
    assert pd.notna(clean.loc[0, "data_pagamento"])
    assert clean.loc[0, "modalidade"] == "NAO_INFORMADA"


def test_limpeza_detecta_colunas_licitacoes():
    df = pd.DataFrame(
        {
            "Nome Órgão": ["Infraestrutura"],
            "Responsável pela licitação": ["Fornecedor XPTO"],
            "Valor estimado": ["150000,00"],
            "Data e hora de abertura": ["25/06/2018 10:30"],
            "Modalidade licitação": ["Concorrência"],
        }
    )

    clean = limpar_dados(df)

    assert clean.loc[0, "orgao"] == "INFRAESTRUTURA"
    assert clean.loc[0, "fornecedor"] == "FORNECEDOR XPTO"
    assert clean.loc[0, "valor"] == 150000.0
    assert clean.loc[0, "modalidade"] == "CONCORRENCIA"
