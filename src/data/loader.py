from pathlib import Path

import pandas as pd


def _make_unique_columns(columns) -> list[str]:
    seen: dict[str, int] = {}
    cleaned: list[str] = []
    for col in columns:
        base = str(col).strip() or "unnamed"
        if base in seen:
            seen[base] += 1
            cleaned.append(f"{base}.{seen[base]}")
        else:
            seen[base] = 0
            cleaned.append(base)
    return cleaned


def read_excel(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path)
    df = df.dropna(axis=1, how="all")
    df.columns = _make_unique_columns(df.columns)
    return df
