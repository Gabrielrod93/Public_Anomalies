from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
import requests


@dataclass
class ColetaConfig:
    token: str
    endpoint: str = "https://api.portaldatransparencia.gov.br/api-de-dados/despesas"
    timeout_s: int = 30


def _deep_get(data: dict[str, Any], path: str) -> Any:
    current: Any = data
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def _first_non_null(data: dict[str, Any], paths: list[str]) -> Any:
    for path in paths:
        value = _deep_get(data, path)
        if value is not None and value != "":
            return value
    return None


def normalizar_registro_despesa(item: dict[str, Any]) -> dict[str, Any] | None:
    orgao = _first_non_null(
        item,
        [
            "orgao.nome",
            "orgaoSuperior.nome",
            "orgaoVinculado.nome",
            "nomeOrgao",
        ],
    )
    fornecedor = _first_non_null(
        item,
        [
            "favorecido.nome",
            "credor.nome",
            "fornecedor.nome",
            "nomeFornecedor",
        ],
    )
    valor = _first_non_null(
        item,
        [
            "valor",
            "valorPago",
            "valorLiquido",
            "valorEmpenhado",
        ],
    )
    data_pagamento = _first_non_null(
        item,
        [
            "dataPagamento",
            "data",
            "dataEmissao",
            "dataLancamento",
        ],
    )
    modalidade = _first_non_null(
        item,
        [
            "modalidadeLicitacao.descricao",
            "modalidade.nome",
            "modalidadeCompra",
            "tipoLicitacao",
        ],
    )

    if orgao is None or fornecedor is None or valor is None or data_pagamento is None:
        return None

    return {
        "orgao": str(orgao),
        "fornecedor": str(fornecedor),
        "valor": valor,
        "data_pagamento": data_pagamento,
        "modalidade": str(modalidade) if modalidade is not None else "NAO_INFORMADA",
    }


def coletar_despesas(
    config: ColetaConfig,
    ano: int,
    mes: int,
    paginas: int = 10,
    tamanho_pagina: int = 100,
) -> pd.DataFrame:
    headers = {
        "accept": "application/json",
        "chave-api-dados": config.token,
    }

    rows: list[dict[str, Any]] = []
    for pagina in range(1, paginas + 1):
        params = {
            "ano": ano,
            "mes": mes,
            "pagina": pagina,
            "tamanhoPagina": tamanho_pagina,
        }
        response = requests.get(
            config.endpoint,
            headers=headers,
            params=params,
            timeout=config.timeout_s,
        )
        response.raise_for_status()

        payload = response.json()
        if not isinstance(payload, list) or len(payload) == 0:
            break

        for item in payload:
            if isinstance(item, dict):
                row = normalizar_registro_despesa(item)
                if row is not None:
                    rows.append(row)

    return pd.DataFrame(rows)
