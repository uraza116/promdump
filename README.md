# promdump

[![CI](https://github.com/uraza116/promdump/actions/workflows/ci.yml/badge.svg)](https://github.com/uraza116/promdump/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)

Export Prometheus metrics over any time range into ML-ready Parquet datasets, and find the metrics and labels that are bloating your Prometheus storage.

> **Status:** early development. `promdump export` works; Docker image and `cardinality` are coming.

## Features

- `promdump export`: pull a PromQL query over a time range and write a tidy Parquet file (one row per sample, labels as columns, real timestamps and float values), ready for pandas, XGBoost or PyTorch.
- `promdump cardinality` (planned): rank the metrics and labels with the most time series, so you know what to drop or relabel.

## Install (from source)

```bash
git clone https://github.com/uraza116/promdump.git
cd promdump
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1   macOS/Linux: source .venv/bin/activate
pip install -e .
```

## Usage

```bash
promdump export \
  --query up \
  --start 2026-11-30T00:00:00Z \
  --end 2026-11-30T23:59:00Z \
  --step 60s \
  --out up.parquet
```

| Option | Required | Default | Meaning |
|---|---|---|---|
| `--query` | yes | | PromQL expression |
| `--start`, `--end` | yes | | Time range (RFC 3339, e.g. `2026-11-30T00:00:00Z`) |
| `--out` | yes | | Output Parquet file |
| `--step` | no | `60s` | Time between samples |
| `--url` | no | `http://localhost:9090` | Prometheus base URL (or set `PROMDUMP_URL`) |

Try it against a local Prometheus:

```bash
docker run -d --name prometheus -p 9090:9090 prom/prometheus
```

## Development

```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
pytest
```

CI runs the same checks, plus a gitleaks secret scan, on every pull request.

## License

MIT, see [LICENSE](LICENSE).
