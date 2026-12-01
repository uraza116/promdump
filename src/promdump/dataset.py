import pandas as pd


def series_to_frame(series):
    """Turn Prometheus series into a tidy table: one row per measurement.

    Native-histogram series (sent under "histograms" instead of "values") are skipped.
    """
    rows = []
    for s in series:
        labels = s["metric"]
        for timestamp, value in s.get("values", []):
            rows.append({**labels, "timestamp": timestamp, "value": value})
    if not rows:
        return pd.DataFrame(columns=["timestamp", "value"])
    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", utc=True)
    df["value"] = df["value"].astype(float)
    return df


def write_parquet(df, path):
    """Save the table as a Parquet file."""
    df.to_parquet(path, index=False)
