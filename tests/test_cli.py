from importlib.metadata import version

from typer.testing import CliRunner

from promdump.cli import app


def test_version():

    runner = CliRunner()
    result = runner.invoke(app, ["--version"])  # like typing: promdump --version
    assert result.exit_code == 0  # 0 means success
    assert f"promdump {version('promdump')}" in result.output  # everything it printed
