from importlib.metadata import version
from typing import Annotated

import typer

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
