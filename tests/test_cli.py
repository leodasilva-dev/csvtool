import subprocess
import sys

import pytest


@pytest.fixture
def sample_csv(tmp_path):
    p = tmp_path / "orders.csv"
    p.write_text(
        "order_id,region,total\n1001,north,10.5\n1002,north,20.0\n1002,south,5.0\n",
        encoding="utf-8",
    )
    return str(p)


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "csvtool.cli", *args],
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_info_command(sample_csv):
    r = run_cli("info", sample_csv)
    assert r.returncode == 0
    assert "order_id" in r.stdout
    assert "rows: 3" in r.stdout


def test_dedupe_command(sample_csv, tmp_path):
    out = tmp_path / "deduped.csv"
    r = run_cli("dedupe", sample_csv, "--on", "order_id", "-o", str(out))
    assert r.returncode == 0
    assert "removed 1 duplicate rows" in r.stdout
    import pandas as pd

    assert len(pd.read_csv(out)) == 2


def test_convert_command(sample_csv, tmp_path):
    out = tmp_path / "out.parquet"
    r = run_cli("convert", sample_csv, "-o", str(out))
    assert r.returncode == 0
    assert "converted 3 rows" in r.stdout
