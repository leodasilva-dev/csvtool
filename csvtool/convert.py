"""Chunked CSV conversion to parquet / feather / json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import pandas as pd

from csvtool.inspect import sniff


def _load_chunks(path: str, chunksize: int):
    meta = sniff(path)
    return pd.read_csv(
        path,
        encoding=meta["encoding"],
        delimiter=meta["delimiter"],
        chunksize=chunksize,
        low_memory=False,
    )


def convert(
    path: str,
    output: str,
    chunksize: int = 100_000,
    compression: Optional[str] = None,
) -> dict:
    """Convert a CSV to parquet/feather/json. Returns a small summary dict."""
    out_path = Path(output)
    suffix = out_path.suffix.lstrip(".").lower()
    if suffix not in ("parquet", "feather", "json"):
        raise ValueError(f"unsupported output format: {suffix}")

    total_rows = 0
    if suffix == "parquet":
        first = True
        for chunk in _load_chunks(path, chunksize):
            chunk.to_parquet(output, index=False, engine="pyarrow",
                             compression=compression or "snappy",
                             append=not first)
            total_rows += len(chunk)
            first = False
    elif suffix == "feather":
        first = True
        for chunk in _load_chunks(path, chunksize):
            chunk.to_feather(output, index=False)
            if not first:
                # feather has no append mode; re-read and rewrite (rare path)
                existing = pd.read_feather(output)
                pd.concat([existing, chunk]).to_feather(output, index=False)
            total_rows += len(chunk)
            first = False
    else:  # json
        rows: list = []
        for chunk in _load_chunks(path, chunksize):
            rows.extend(chunk.to_dict(orient="records"))
            total_rows += len(chunk)
        with open(output, "w", encoding="utf-8") as fh:
            json.dump(rows, fh)

    return {"rows": total_rows, "format": suffix, "output": str(out_path)}
