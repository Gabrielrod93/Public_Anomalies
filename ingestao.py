from __future__ import annotations

import os
from pathlib import Path
import tempfile
import pandas as pd


def _detectar_sep(path: Path, encoding: str | None) -> str:
    enc = encoding or "latin-1"
    with path.open("r", encoding=enc, errors="replace") as f:
        header = f.readline()
    if header.count(";") >= header.count(","):
        return ";"
    return ","


def _sanitizar_csv(path: Path, sep: str, encoding: str | None, max_rows: int | None) -> str:
    enc = encoding or "latin-1"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode="w", encoding="utf-8", newline="")
    tmp_path = tmp.name

    kept = 0
    with path.open("r", encoding=enc, errors="replace", newline="") as src, tmp:
        header = src.readline()
        if not header:
            return tmp_path

        tmp.write(header)
        expected_sep_count = header.rstrip("\r\n").count(sep)

        for line in src:
            if max_rows is not None and max_rows > 0 and kept >= max_rows:
                break

            # Filtro rapido para descartar linhas claramente quebradas.
            if line.rstrip("\r\n").count(sep) != expected_sep_count:
                continue
            if line.count('"') % 2 != 0:
                continue

            tmp.write(line)
            kept += 1

    return tmp_path


def carregar_dados_csv(
    caminho: str | Path,
    max_rows: int | None = None,
    sep: str | None = None,
    encoding: str | None = None,
) -> pd.DataFrame:
    path = Path(caminho)
    if not path.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {path}")

    kwargs: dict[str, object] = {
        "low_memory": True,
    }
    if max_rows is not None and max_rows > 0:
        kwargs["nrows"] = max_rows
    if sep:
        kwargs["sep"] = sep
    if encoding:
        kwargs["encoding"] = encoding

    try:
        return pd.read_csv(path, **kwargs)
    except Exception:
        # Alguns CSVs publicos possuem linhas quebradas/inconsistentes.
        # Fallback tolerante: sanitiza linhas antes da leitura.
        sep_efetivo = sep or _detectar_sep(path, encoding)
        tmp_path = _sanitizar_csv(path, sep_efetivo, encoding, max_rows)
        try:
            return pd.read_csv(
                tmp_path,
                sep=sep_efetivo,
                low_memory=True,
                engine="python",
                on_bad_lines="skip",
            )
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
