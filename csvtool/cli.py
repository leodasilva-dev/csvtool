"""csvtool CLI."""

from __future__ import annotations

import sys
from typing import Optional

import click
import pandas as pd

from csvtool.clean import clean as clean_df
from csvtool.clean import dedupe
from csvtool.convert import convert
from csvtool.inspect import describe

HEADERS = ("column", "dtype", "non-null", "nulls", "uniques", "example")


@click.group()
@click.version_option(package_name="csvtool")
def main() -> None:
    pass


@main.command()
@click.argument("file", type=click.Path(exists=True))
def info(file: str) -> None:
    """Show schema and per-column stats."""
    df, stats, meta = describe(file)
    click.echo(f"file: {file}")
    click.echo(f"rows: {len(df):,}  cols: {len(df.columns)}  dialect: {meta['delimiter']!r} ({meta['encoding']})")
    click.echo()
    click.echo(f"{HEADERS[0]:<14} {HEADERS[1]:<12} {HEADERS[2]:>9} {HEADERS[3]:>7} {HEADERS[4]:>9}  {HEADERS[5]}")
    click.echo("-" * 78)
    for s in stats:
        name, dtype, nn, n, u, ex = s.row()
        click.echo(f"{name:<14} {dtype:<12} {nn:>9} {n:>7} {u:>9}  {ex}")


@main.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("-n", default=10, show_default=True)
def head(file: str, n: int) -> None:
    """Show the first N rows."""
    df, _, _ = describe(file)
    click.echo(df.head(n).to_string())


@main.command()
@click.argument("file", type=click.Path(exists=True))
def nulls(file: str) -> None:
    """Per-column null counts, plus fully-empty rows."""
    df, stats, _ = describe(file)
    for s in stats:
        if s.nulls:
            click.echo(f"{s.name:<20} {s.nulls:>10,} nulls ({s.nulls / max(len(df),1):.1%})")
    empty_rows = int(df.isna().all(axis=1).sum())
    click.echo(f"rows that are entirely null: {empty_rows}")


@main.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("--on", "subset", default=None, help="Comma-separated columns for dedupe key.")
@click.option("-o", "output", required=True, help="Output CSV path.")
def dedupe_cmd(file: str, subset: Optional[str], output: str) -> None:
    """Drop duplicate rows."""
    df, _, _ = describe(file)
    cols = subset.split(",") if subset else None
    before = len(df)
    out = dedupe(df, subset=cols)
    out.to_csv(output, index=False)
    click.echo(f"removed {before - len(out):,} duplicate rows; wrote {output}")


@main.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("-o", "output", required=True, help="Output CSV path.")
@click.option("--no-strip", is_flag=True, help="Skip whitespace stripping.")
@click.option("--no-coerce", is_flag=True, help="Skip dtype coercion.")
def clean_cmd(file: str, output: str, no_strip: bool, no_coerce: bool) -> None:
    """Strip whitespace, normalize nulls, coerce dtypes; write to -o."""
    df, _, _ = describe(file)
    out = clean_df(df, strip=not no_strip, coerce=not no_coerce)
    out.to_csv(output, index=False)
    click.echo(f"cleaned {len(out):,} rows -> {output}")


@main.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("-o", "output", required=True, help="Output path (.parquet, .feather, .json).")
@click.option("--chunksize", default=100_000, show_default=True, help="Rows per chunk.")
def convert_cmd(file: str, output: str, chunksize: int) -> None:
    """Convert CSV to parquet/feather/json (chunked)."""
    summary = convert(file, output, chunksize=chunksize)
    click.echo(f"converted {summary['rows']:,} rows -> {summary['output']} ({summary['format']})")


@main.command()
@click.argument("file", type=click.Path(exists=True))
@click.option("-n", default=5, show_default=True)
def sample(file: str, n: int) -> None:
    """Random sample for eyeballing."""
    df, _, _ = describe(file)
    click.echo(df.sample(min(n, len(df)), random_state=42).to_string())


if __name__ == "__main__":
    sys.exit(main())
