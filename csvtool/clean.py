"""Cleaning operations: whitespace, nulls, dtypes, dedupe."""

from __future__ import annotations

from typing import Iterable, Optional

import pandas as pd

from csvtool.inspect import NULL_TOKENS


def normalize_nulls(df: pd.DataFrame) -> pd.DataFrame:
    """Turn common null-ish strings ('', 'n/a', 'NULL', ...) into NA."""
    out = df.copy()
    for col in out.columns:
        if out[col].dtype == object:
            out[col] = out[col].replace(NULL_TOKENS, pd.NA)
    return out


def strip_whitespace(df: pd.DataFrame) -> pd.DataFrame:
    """Trim leading/trailing whitespace on string columns."""
    out = df.copy()
    for col in out.columns:
        if out[col].dtype == object:
            out[col] = out[col].astype("string").str.strip()
    return out


def coerce_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Best-effort dtype coercion: numeric strings -> numbers, dates -> datetime."""
    out = df.copy()
    for col in out.columns:
        if out[col].dtype != object:
            continue
        s = out[col].dropna()
        if s.empty:
            continue
        try:
            coerced = pd.to_numeric(s)
            if (coerced == s.astype(float)).all():
                out[col] = pd.to_numeric(out[col], errors="coerce")
                continue
        except (ValueError, TypeError):
            pass
        try:
            parsed = pd.to_datetime(s, errors="raise", format="mixed")
            out[col] = pd.to_datetime(out[col], errors="coerce", format="mixed")
            continue
        except (ValueError, TypeError):
            pass
    return out


def dedupe(df: pd.DataFrame, subset: Optional[Iterable[str]] = None, keep: str = "first") -> pd.DataFrame:
    return df.drop_duplicates(subset=list(subset) if subset else None, keep=keep)


def clean(
    df: pd.DataFrame,
    strip: bool = True,
    normalize: bool = True,
    coerce: bool = True,
) -> pd.DataFrame:
    """Run the standard cleaning chain in order."""
    out = df
    if strip:
        out = strip_whitespace(out)
    if normalize:
        out = normalize_nulls(out)
    if coerce:
        out = coerce_dtypes(out)
    return out
