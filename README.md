# csvtool

A small CLI for the CSV chores that come up constantly in data work:
"what's actually in this file?", "why are there 14,000 rows when I expected
13,900?", "which columns are all nulls?".

```bash
$ csvtool info sales_export.csv
file: sales_export.csv
rows: 14,203  cols: 9  dialect: excel (delimiter ',')

column        dtype      non-null   nulls    uniques   example
------------- ---------- ---------- -------- --------  -----------
order_id      int64      14,203     0        14,203    1001
region        object     14,201     2        4         north
total         float64    14,203     0        12,441    49.99
created_at    datetime64 14,203     0        14,201    2024-11-02 14:02:11
```

## Commands

| Command | What it does |
| --- | --- |
| `csvtool info FILE` | schema + null/uniqueness stats per column |
| `csvtool head FILE [-n]` | first N rows as a pretty table |
| `csvtool nulls FILE` | null counts per column, and rows that are all-null |
| `csvtool dedupe FILE -o OUT [--on cols]` | drop duplicates |
| `csvtool clean FILE -o OUT` | strip whitespace, normalize nulls, coerce dtypes |
| `csvtool convert FILE -o OUT.parquet` | CSV → parquet / feather / json (chunked) |
| `csvtool sample FILE [-n]` | random sample for eyeballing |

## Install

```bash
pip install -e .
```

## Notes

- Encoding is sniffed (utf-8 → latin-1 → cp1252 fallbacks).
- `convert` streams in chunks so big files don't need to fit in memory.
- The `clean` command never edits in place — always write to `-o`.

## License

MIT
