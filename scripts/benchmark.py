"""Measure promdump export speed and output size against a Prometheus server.

Example:
    python scripts/benchmark.py --query "{__name__=~'prometheus_.+'}" --hours 6 --step 15s
"""

import argparse
import json
import os
import statistics
import tempfile
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

from promdump.dataset import series_to_frame, write_parquet
from promdump.prom import query_range


def rfc3339(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--url", default=os.environ.get("PROMDUMP_URL", "http://localhost:9090")
    )
    parser.add_argument("--query", required=True)
    parser.add_argument("--hours", type=float, default=6)
    parser.add_argument("--step", default="15s")
    parser.add_argument("--runs", type=int, default=5)
    args = parser.parse_args()

    end = datetime.now(UTC).replace(microsecond=0)
    start = end - timedelta(hours=args.hours)
    out = Path(tempfile.gettempdir()) / "promdump-benchmark.parquet"

    times = []
    for _ in range(args.runs):
        t0 = time.perf_counter()
        series = query_range(
            args.url, args.query, rfc3339(start), rfc3339(end), args.step
        )
        df = series_to_frame(series)
        write_parquet(df, out)
        times.append(time.perf_counter() - t0)

    seconds = statistics.median(times)
    json_mb = len(json.dumps(series).encode()) / 1e6
    parquet_mb = out.stat().st_size / 1e6

    print(f"query:         {args.query}")
    print(f"range:         {rfc3339(start)} .. {rfc3339(end)}, step {args.step}")
    print(f"series:        {len(series)}")
    print(f"rows:          {len(df)}")
    print(f"runs:          {args.runs} (median shown)")
    print(f"export time:   {seconds:.2f} s")
    print(f"throughput:    {len(df) / seconds:,.0f} rows/s")
    print(f"JSON size:     {json_mb:.1f} MB")
    print(f"Parquet size:  {parquet_mb:.2f} MB ({json_mb / parquet_mb:.0f}x smaller)")


if __name__ == "__main__":
    main()
