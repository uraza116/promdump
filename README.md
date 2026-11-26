# promdump

Export Prometheus metrics over any time range into ML-ready Parquet datasets, and find the metrics and labels that are bloating your Prometheus storage.

> **Status:** early development. Not usable yet.

## Features (planned)

- `promdump export`: pull a PromQL query over a time range and write tidy, partitioned Parquet files ready for pandas, XGBoost or PyTorch.
- `promdump cardinality`: rank the metrics and labels with the most time series, so you know what to drop or relabel.

## Install

_Coming soon._

## Usage

_Coming soon._

## License

MIT, see [LICENSE](LICENSE).
