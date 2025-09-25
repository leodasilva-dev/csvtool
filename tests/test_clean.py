import pandas as pd

from csvtool.clean import clean, coerce_dtypes, dedupe, normalize_nulls, strip_whitespace


def test_normalize_nulls_tokens():
    df = pd.DataFrame({"v": ["x", "n/a", "NULL", "y"]})
    out = normalize_nulls(df)
    assert int(out["v"].isna().sum()) == 2


def test_strip_whitespace():
    df = pd.DataFrame({"v": ["  a  ", "b", None]})
    out = strip_whitespace(df)
    assert out["v"].iloc[0] == "a"


def test_coerce_numeric_strings():
    df = pd.DataFrame({"n": ["1", "2.5", "3"]})
    out = coerce_dtypes(df)
    assert str(out["n"].dtype).startswith("float")


def test_coerce_dates():
    df = pd.DataFrame({"d": ["2024-01-01", "2024-01-02"]})
    out = coerce_dtypes(df)
    assert str(out["d"].dtype).startswith("datetime64")


def test_clean_chain():
    df = pd.DataFrame({"v": [" 1 ", "n/a"], "k": ["a", "b"]})
    out = clean(df)
    assert out["v"].iloc[0] == "1"
    assert int(out["v"].isna().sum()) == 1


def test_dedupe_subset():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "y", "z"]})
    out = dedupe(df, subset=["a"])
    assert len(out) == 2
