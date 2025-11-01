import pandas as pd

from csvtool.convert import convert


def test_convert_to_parquet(tmp_path):
    src = tmp_path / "in.csv"
    src.write_text("a,b\n1,x\n2,y\n", encoding="utf-8")
    out = tmp_path / "out.parquet"
    summary = convert(str(src), str(out))
    assert summary["rows"] == 2
    back = pd.read_parquet(out)
    assert back["a"].tolist() == [1, 2]


def test_convert_to_json(tmp_path):
    src = tmp_path / "in.csv"
    src.write_text("a,b\n1,x\n", encoding="utf-8")
    out = tmp_path / "out.json"
    summary = convert(str(src), str(out))
    assert summary["format"] == "json"
    assert "a" in out.read_text(encoding="utf-8")


def test_convert_bad_format(tmp_path):
    src = tmp_path / "in.csv"
    src.write_text("a\n1\n", encoding="utf-8")
    try:
        convert(str(src), str(tmp_path / "out.xlsx"))
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
