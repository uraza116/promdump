import pandas as pd

from promdump.dataset import series_to_frame, write_parquet

SERIES = [
    {"metric": {"job": "a"}, "values": [[1700000000, "1"], [1700000060, "2.5"]]},
    {"metric": {"job": "b"}, "values": [[1700000000, "NaN"]]},
]


def test_series_to_frame():
    df = series_to_frame(SERIES)
    assert len(df) == 3
    assert df["job"].tolist() == ["a", "a", "b"]
    assert df["value"].tolist()[:2] == [1.0, 2.5]
    assert df["timestamp"][0] == pd.Timestamp("2023-11-14 22:13:20", tz="UTC")


def test_empty_input():
    assert series_to_frame([]).empty


def test_write_parquet_roundtrip(tmp_path):
    df = series_to_frame(SERIES)
    path = tmp_path / "out.parquet"
    write_parquet(df, path)
    pd.testing.assert_frame_equal(pd.read_parquet(path), df)


def test_native_histogram_series_are_skipped():
    series = SERIES + [{"metric": {"job": "h"}, "histograms": [[1700000000, {}]]}]
    df = series_to_frame(series)
    assert len(df) == 3
    assert "h" not in df["job"].tolist()
