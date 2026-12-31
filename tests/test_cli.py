"""Tests for CLI commands."""

from sentinel_engine.cli import app
from typer.testing import CliRunner


def test_version_command() -> None:
    """Test version command outputs version."""
    runner = CliRunner()
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_config_show_command() -> None:
    """Test config-show command runs without error."""
    runner = CliRunner()
    result = runner.invoke(app, ["config-show"])
    assert result.exit_code == 0
    assert "Sentinel Engine Configuration" in result.output
    assert "Cache directory" in result.output
    assert "Log level" in result.output


def test_help_command() -> None:
    """Test help command shows usage."""
    runner = CliRunner()
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "AI agent internet access toolkit" in result.output


def test_configure_platform_command() -> None:
    """Test configure platform command sets and saves config."""
    runner = CliRunner()
    result = runner.invoke(app, [
        'configure', 'platform', 'twitter', '--key', 'api_key', '--value', 'test-token-123'
    ])
    assert result.exit_code == 0
    assert 'twitter.api_key' in result.output


def test_configure_general_command() -> None:
    """Test configure general command sets and saves config."""
    runner = CliRunner()
    result = runner.invoke(app, [
        'configure', 'general', '--key', 'log_level', '--value', 'DEBUG'
    ])
    assert result.exit_code == 0
    assert 'log_level' in result.output


def test_env_command_exports_variables() -> None:
    """Test configure env command exports environment variables."""
    runner = CliRunner()
    result = runner.invoke(app, ['configure', 'env'])
    assert result.exit_code == 0
    assert 'export SENTINEL_' in result.output
