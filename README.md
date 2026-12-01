# promdump

[![CI](https://github.com/uraza116/promdump/actions/workflows/ci.yml/badge.svg)](https://github.com/uraza116/promdump/actions/workflows/ci.yml)
[![Docker Image Version](https://img.shields.io/docker/v/usman116/promdump?sort=semver&label=docker)](https://hub.docker.com/r/usman116/promdump)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)

**Export Prometheus metrics over any time range into ML-ready Parquet datasets**, for engineers and researchers who want to train models on their monitoring data.

Exports **~548k samples from 525 series in 4.2 s (~130k rows/s)**, and the Parquet file is **26x smaller** than the JSON Prometheus returns ([how this was measured](#performance)).

![promdump exporting the `up` metric from a local Prometheus and reading the Parquet file with pandas](docs/demo.png)

## Quick start

```bash
docker run --rm -v "$PWD:/data" usman116/promdump:0.1.0 export \
  --url http://host.docker.internal:9090 \
  --query 'rate(prometheus_http_requests_total[5m])' \
  --start 2026-11-30T00:00:00Z --end 2026-11-30T06:00:00Z --step 60s \
  --out /data/requests.parquet
```

The file lands in your current folder. Read it with `pd.read_parquet("requests.parquet")`.

No Prometheus handy? Start one that monitors itself:

```bash
docker run -d --name prometheus -p 9090:9090 prom/prometheus
```

## Why

Prometheus is great for dashboards and alerts, but getting its data into an ML workflow is awkward. The HTTP API returns nested JSON with Unix timestamps and values encoded as strings. promdump does the boring part once: it runs a range query and writes a flat, typed table that pandas, XGBoost or PyTorch can read directly.

## How it works

```mermaid
flowchart LR
    A["promdump export<br/>(Typer CLI)"] -->|"GET /api/v1/query_range"| B[(Prometheus)]
    B -->|"JSON matrix:<br/>series → [ts, #quot;value#quot;]"| C["series_to_frame()<br/>pandas"]
    C -->|"one row per sample<br/>labels → columns<br/>UTC datetime, float"| D["write_parquet()<br/>pyarrow"]
    D --> E[/"output.parquet"/]
```

| Step | Code | What happens |
|---|---|---|
| Query | `prom.py` · `query_range()` | Calls the Prometheus range API with `requests`; fails early with a clear error if the server is unreachable or the query is invalid |
| Reshape | `dataset.py` · `series_to_frame()` | Flattens every series into rows; label names become columns; Unix seconds become UTC datetimes; string values become floats |
| Write | `dataset.py` · `write_parquet()` | Saves a compressed, columnar Parquet file that keeps the column types |

Example output:

| `__name__` | `job` | `instance` | `timestamp` | `value` |
|---|---|---|---|---|
| up | prometheus | localhost:9090 | 2026-11-30 20:27:00+00:00 | 1.0 |
| up | prometheus | localhost:9090 | 2026-11-30 20:28:00+00:00 | 1.0 |

## Performance

Measured with [`scripts/benchmark.py`](scripts/benchmark.py) on a Windows laptop against a local Prometheus in Docker that monitors itself (`prom/prometheus`, public self-scrape data only). Median of 5 runs, end to end: HTTP fetch, reshaping and Parquet write.

| Query | Range / step | Series | Rows | Export time | Throughput | JSON → Parquet |
|---|---|---|---|---|---|---|
| `{__name__=~'prometheus_.+'}` | 6 h / 15 s | 525 | 547,967 | 4.16 s | 131,650 rows/s | 21.5 MB → 0.84 MB (26x smaller) |

Reproduce it against your own Prometheus:

```bash
pip install -e .
python scripts/benchmark.py --query "{__name__=~'prometheus_.+'}" --hours 6 --step 15s
```

Results depend on your machine, network and Prometheus; the series and row counts depend on how long your Prometheus has been running.

## Install from source

```bash
git clone https://github.com/uraza116/promdump.git
cd promdump
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1   macOS/Linux: source .venv/bin/activate
pip install -e .
promdump export --query up --start 2026-11-30T00:00:00Z --end 2026-11-30T01:00:00Z --out up.parquet
```

## Options

| Option | Required | Default | Meaning |
|---|---|---|---|
| `--query` | yes | | PromQL expression. Use `rate()` for counters. |
| `--start`, `--end` | yes | | Time range in RFC 3339, e.g. `2026-11-30T00:00:00Z` |
| `--out` | yes | | Output Parquet file |
| `--step` | no | `60s` | Time between samples |
| `--url` | no | `http://localhost:9090` | Prometheus base URL; can also be set with `PROMDUMP_URL` |

## Project layout

```
src/promdump/
  cli.py        Typer app: --version and the export command
  prom.py       Prometheus HTTP API client (query_range)
  dataset.py    series → tidy DataFrame → Parquet
tests/          pytest suite (mocked HTTP, synthetic data)
scripts/
  benchmark.py  export speed and size measurement (see Performance)
Dockerfile      multi-stage image, non-root user
.github/workflows/
  ci.yml        ruff, format check, pytest, gitleaks on every PR
  release.yml   on v* tags: build, Trivy scan, push amd64 + arm64 to Docker Hub
```

## Development

```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
pytest
```

Every pull request runs the same checks in CI, plus a gitleaks secret scan; `main` only accepts changes through pull requests with green checks. Pushing a `v*` tag builds, scans and publishes the Docker image.

## Limitations and future work

- **Long ranges:** a range query is sent as one request, so very long ranges or small steps can hit Prometheus's limit on points per series. Splitting the range into chunks is planned.
- **Native histograms:** series that Prometheus returns as native histograms are skipped with a warning; only regular (float) series are exported.
- **No retries:** a brief network error fails the export instead of retrying.
- **Single file:** output is one Parquet file; partitioned datasets (e.g. by day) are not supported yet.
- **Image size:** about 840 MB, mostly pandas, pyarrow and numpy.
- **`promdump cardinality`** (rank the metrics and labels with the most series) is planned, not implemented.

## License

MIT, see [LICENSE](LICENSE).
