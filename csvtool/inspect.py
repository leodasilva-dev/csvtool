"""Schema sniffing and column statistics."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import pandas as pd

# Values treated as null in addition to NaN.
NULL_TOKENS = {"", "null", "NULL", "None", "n/a", "N/A", "na", "NA", "\\N", "-"}


@dataclass
class ColumnStats:
    name: str
    dtype: str
    non_null: int
    nulls: int
    uniques: int
    example: str

    def row(self) -> tuple:
        return (
            self.name,
            self.dtype,
            f"{self.non_null:,}",
            f"{self.nulls:,}",
            f"{self.uniques:,}",
            self.example[:24],
        )


def sniff(path: str, n: int = 100_000) -> dict:
    """Detect delimiter, encoding, and header presence without loading the file."""
    import csv

    with open(path, "rb") as fh:
        raw = fh.read(65536)
    enc = "utf-8"
    for candidate in ("utf-8", "latin-1", "cp1252"):
        try:
            raw.decode(candidate)
            enc = candidate
            break
        except UnicodeDecodeError:
            continue

    sample = raw.decode(enc, errors="replace")
    dialect = csv.Sniffer().sniff(sample[:8192], delimiters=",;\t|")
    return {"encoding": enc, "delimiter": dialect.delimiter, "quotechar": dialect.quotechar}


def _normalize_null_tokens(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        if out[col].dtype == object:
            out[col] = out[col].replace(NULL_TOKENS, pd.NA)
    return out


def describe(path: str, n: int = 200_000) -> tuple[pd.DataFrame, list[ColumnStats], dict]:
    """Load up to ``n`` rows, normalize null tokens, return (df, stats, meta)."""
    meta = sniff(path)
    df = pd.read_csv(
        path,
        encoding=meta["encoding"],
        delimiter=meta["delimiter"],
        nrows=n,
        low_memory=False,
    )
    df = _normalize_null_tokens(df)
    stats = [
        ColumnStats(
            name=str(col),
            dtype=str(df[col].dtype),
            non_null=int(df[col].notna().sum()),
            nulls=int(df[col].isna().sum()),
            uniques=int(df[col].nunique(dropna=True)),
            example=str(df[col].dropna().iloc[0]) if df[col].notna().any() else "",
        )
        for col in df.columns
    ]
    return df, stats, meta
