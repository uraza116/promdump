from importlib.metadata import version
from typing import Annotated

import requests
import typer

from promdump.dataset import series_to_frame, write_parquet
from promdump.prom import query_range

app = typer.Typer()


def version_callback(value: bool):
    if value:
        typer.echo(f"promdump {version('promdump')}")
        raise typer.Exit()


@app.callback()
def main(
    show_version: Annotated[
        bool | None,
        typer.Option(
            "--version",
            callback=version_callback,
            is_eager=True,
            help="Show the version and exit.",
        ),
    ] = None,
):
    """Export Prometheus metrics to ML-ready Parquet datasets and find what's bloating your Prometheus storage."""


@app.command()
def export(
    query: Annotated[str, typer.Option(help="PromQL query, e.g. 'up'.")],
    start: Annotated[str, typer.Option(help="Start time, e.g. 2026-11-30T00:00:00Z.")],
    end: Annotated[str, typer.Option(help="End time, e.g. 2026-11-30T01:00:00Z.")],
    out: Annotated[str, typer.Option(help="Output Parquet file.")],
    step: Annotated[str, typer.Option(help="Time between points, e.g. 60s.")] = "60s",
    url: Annotated[
        str, typer.Option(envvar="PROMDUMP_URL", help="Prometheus base URL.")
    ] = "http://localhost:9090",
):
    """Export a PromQL range query to a Parquet file."""
    try:
        series = query_range(url, query, start, end, step)
    except requests.RequestException as err:
        typer.echo(f"Error: could not query Prometheus at {url}: {err}", err=True)
        raise typer.Exit(code=1) from err
    skipped = sum(1 for s in series if "values" not in s)
    if skipped:
        typer.echo(
            f"Warning: skipped {skipped} native-histogram series (not supported yet)",
            err=True,
        )
    df = series_to_frame(series)
    write_parquet(df, out)
    typer.echo(f"Wrote {len(df)} rows from {len(series)} series to {out}")
