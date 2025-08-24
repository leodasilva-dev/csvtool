import pandas as pd

from csvtool.inspect import describe, sniff


def test_sniff_comma(tmp_path):
    p = tmp_path / "a.csv"
    p.write_text("a,b,c\n1,2,3\n", encoding="utf-8")
    meta = sniff(str(p))
    assert meta["delimiter"] == ","
    assert meta["encoding"] == "utf-8"


def test_sniff_tab(tmp_path):
    p = tmp_path / "b.tsv"
    p.write_text("a\tb\n1\t2\n", encoding="utf-8")
    meta = sniff(str(p))
    assert meta["delimiter"] == "\t"


def test_sniff_latin1(tmp_path):
    p = tmp_path / "c.csv"
    p.write_bytes("name\nJos\u00e9\n".encode("latin-1"))
    meta = sniff(str(p))
    assert meta["encoding"] == "latin-1"


def test_describe_stats(tmp_path):
    p = tmp_path / "d.csv"
    p.write_text("id,region\n1,north\n2,\n3,south\n", encoding="utf-8")
    df, stats, meta = describe(str(p))
    assert len(df) == 3
    by_name = {s.name: s for s in stats}
    assert by_name["region"].nulls == 1
    assert by_name["id"].uniques == 3


def test_describe_null_tokens(tmp_path):
    p = tmp_path / "e.csv"
    p.write_text("v\n1\nn/a\nNULL\n", encoding="utf-8")
    df, stats, _ = describe(str(p))
    assert int(df["v"].isna().sum()) == 2
