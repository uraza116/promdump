import pandas as pd
import requests
from typer.testing import CliRunner

from promdump import cli

runner = CliRunner()

SERIES = [{"metric": {"job": "a"}, "values": [[1700000000, "1"], [1700000060, "2"]]}]


def run_export(out):
    args = ["export", "--query", "up", "--start", "s", "--end", "e", "--out", str(out)]
    return runner.invoke(cli.app, args)


def test_export_writes_parquet(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "query_range", lambda *args: SERIES)
    out = tmp_path / "up.parquet"

    result = run_export(out)

    assert result.exit_code == 0
    assert "Wrote 2 rows from 1 series" in result.output
    assert len(pd.read_parquet(out)) == 2


def test_export_reports_connection_error(monkeypatch, tmp_path):
    def fail(*args):
        raise requests.ConnectionError("connection refused")

    monkeypatch.setattr(cli, "query_range", fail)

    result = run_export(tmp_path / "up.parquet")

    assert result.exit_code == 1
    assert "could not query Prometheus" in result.output


def test_export_warns_about_native_histograms(monkeypatch, tmp_path):
    histogram = {"metric": {"job": "h"}, "histograms": [[1700000000, {}]]}
    monkeypatch.setattr(cli, "query_range", lambda *args: SERIES + [histogram])

    result = run_export(tmp_path / "up.parquet")

    assert result.exit_code == 0
    assert "skipped 1 native-histogram series" in result.output
    assert "Wrote 2 rows from 2 series" in result.output
