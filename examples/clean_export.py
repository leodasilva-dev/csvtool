"""Example: inspect and clean an exported CSV in one pass."""

import sys

from csvtool.clean import clean, dedupe
from csvtool.inspect import describe

CSV = sys.argv[1] if len(sys.argv) > 1 else "data/sales_export.csv"


def main() -> None:
    df, stats, meta = describe(CSV)
    print(f"loaded {len(df):,} rows, {meta['delimiter']!r} delimiter ({meta['encoding']})")
    for s in stats:
        if s.nulls:
            print(f"  {s.name}: {s.nulls} nulls")

    out = clean(df)
    out = dedupe(out, subset=["order_id"])
    out.to_csv("data/sales_clean.csv", index=False)
    print(f"wrote data/sales_clean.csv ({len(out):,} rows)")


if __name__ == "__main__":
    main()
