"""Tests that run mazaj commands the way a user would, through CliRunner.

The real countdown and alert are replaced with fakes, so `start` finishes
instantly and makes no sound."""

import pytest
from typer.testing import CliRunner

from mazaj import cli

runner = CliRunner()


@pytest.fixture
def fake_timer(monkeypatch):
    """Replace countdown and alert in cli.py, and record how they were called."""
    calls = {"countdown": [], "alert": []}

    def fake_countdown(total_seconds, description, console=None):
        calls["countdown"].append(total_seconds)

    def fake_alert(title, message):
        calls["alert"].append(message)

    # Patch the names inside mazaj.cli, because that is where start() looks them up.
    monkeypatch.setattr(cli, "countdown", fake_countdown)
    monkeypatch.setattr(cli, "alert", fake_alert)
    return calls


def test_no_args_shows_help():
    result = runner.invoke(cli.app, [])
    assert "Usage" in result.output
    assert "start" in result.output
    assert "list" in result.output


def test_list_shows_all_teas():
    result = runner.invoke(cli.app, ["list"])
    assert result.exit_code == 0
    for name in ["black", "green", "white", "karak"]:
        assert name in result.output


def test_start_runs_full_time_then_alerts(fake_timer):
    result = runner.invoke(cli.app, ["start", "black"])
    assert result.exit_code == 0
    assert "100°C" in result.output
    assert "ready" in result.output
    assert fake_timer["countdown"] == [4 * 60]
    assert fake_timer["alert"] == ["Your black tea is ready! 🍵"]


def test_start_with_minutes_option(fake_timer):
    result = runner.invoke(cli.app, ["start", "green", "--minutes", "0.5"])
    assert result.exit_code == 0
    assert fake_timer["countdown"] == [30]


def test_start_unknown_tea(fake_timer):
    result = runner.invoke(cli.app, ["start", "coffee"])
    assert result.exit_code == 1
    assert "Unknown tea" in result.output
    assert fake_timer["countdown"] == []  # never started


def test_start_rejects_zero_minutes(fake_timer):
    result = runner.invoke(cli.app, ["start", "black", "-m", "0"])
    assert result.exit_code == 1
    assert fake_timer["countdown"] == []


def test_ctrl_c_stops_without_alert(monkeypatch, fake_timer):
    def interrupted_countdown(total_seconds, description, console=None):
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "countdown", interrupted_countdown)
    result = runner.invoke(cli.app, ["start", "karak"])
    assert result.exit_code == 130
    assert "Timer stopped" in result.output
    assert fake_timer["alert"] == []  # no "ready" alert for an unfinished tea
