import pytest
from typer.testing import CliRunner

from mazaj import cli
from mazaj.history import load_history

runner = CliRunner()


@pytest.fixture
def fake_timer(monkeypatch):
    calls = {"countdown": [], "alert": []}

    def fake_countdown(total_seconds, description, console=None):
        calls["countdown"].append(total_seconds)

    def fake_alert(title, message):
        calls["alert"].append(message)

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
    for name in ["black", "green", "karak"]:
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
    assert fake_timer["countdown"] == []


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
    assert fake_timer["alert"] == []


def test_add_then_list_shows_new_tea():
    result = runner.invoke(cli.app, ["add", "mint", "3", "90"])
    assert result.exit_code == 0
    assert "Added mint: 3 min at 90°C." in result.output
    assert "mint" in runner.invoke(cli.app, ["list"]).output


def test_add_without_temperature_uses_100():
    result = runner.invoke(cli.app, ["add", "mint", "3"])
    assert result.exit_code == 0
    assert "100°C" in result.output


def test_add_existing_user_tea_says_updated():
    runner.invoke(cli.app, ["add", "mint", "3"])
    result = runner.invoke(cli.app, ["add", "mint", "4"])
    assert "Updated mint: 4 min" in result.output


def test_add_over_builtin_tea_says_it_replaces_it(fake_timer):
    result = runner.invoke(cli.app, ["add", "karak", "7"])
    assert "replaces the built-in karak" in result.output
    runner.invoke(cli.app, ["start", "karak"])
    assert fake_timer["countdown"] == [7 * 60]


def test_add_bad_name_fails():
    result = runner.invoke(cli.app, ["add", "mint tea", "3"])
    assert result.exit_code == 1
    assert "English letters" in result.output


def test_broken_user_file_shows_clear_error(user_teas_file, monkeypatch, capsys):
    user_teas_file.parent.mkdir(parents=True)
    user_teas_file.write_text("not json")
    monkeypatch.setattr("sys.argv", ["mazaj", "list"])
    with pytest.raises(SystemExit) as exit_info:
        cli.run()
    assert exit_info.value.code == 1
    assert "Could not read your teas file" in capsys.readouterr().err


def test_remove_added_tea():
    runner.invoke(cli.app, ["add", "mint", "3"])
    result = runner.invoke(cli.app, ["remove", "mint"])
    assert result.exit_code == 0
    assert "Removed mint." in result.output
    assert "mint" not in runner.invoke(cli.app, ["list"]).output


def test_remove_override_says_builtin_is_back():
    runner.invoke(cli.app, ["add", "karak", "7"])
    result = runner.invoke(cli.app, ["remove", "karak"])
    assert "The built-in karak is back: 5 min at 100°C." in result.output


def test_remove_builtin_fails():
    result = runner.invoke(cli.app, ["remove", "green"])
    assert result.exit_code == 1
    assert "built-in tea" in result.output


def test_remove_unknown_fails():
    result = runner.invoke(cli.app, ["remove", "coffee"])
    assert result.exit_code == 1
    assert "No tea named coffee." in result.output


def _row(output, name):
    return next(line for line in output.splitlines() if f" {name} " in line)


def test_list_marks_builtin_teas():
    output = runner.invoke(cli.app, ["list"]).output
    assert "Source" in output
    assert "built-in" in _row(output, "black")


def test_list_marks_your_teas():
    runner.invoke(cli.app, ["add", "mint", "3"])
    runner.invoke(cli.app, ["add", "karak", "7"])
    output = runner.invoke(cli.app, ["list"]).output
    assert "yours" in _row(output, "mint")
    assert "replaces built-in" not in _row(output, "mint")
    assert "yours (replaces built-in)" in _row(output, "karak")
    assert "built-in" in _row(output, "green")


def test_finished_brew_is_recorded(fake_timer):
    runner.invoke(cli.app, ["start", "Karak"])
    assert [cup.tea for cup in load_history()] == ["karak"]


def test_short_brew_is_not_recorded(fake_timer):
    runner.invoke(cli.app, ["start", "karak", "-m", "0.1"])
    assert load_history() == []


def test_stopped_brew_is_not_recorded(monkeypatch, fake_timer):
    def interrupted_countdown(total_seconds, description, console=None):
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "countdown", interrupted_countdown)
    runner.invoke(cli.app, ["start", "karak"])
    assert load_history() == []


def test_history_failure_does_not_stop_the_alert(monkeypatch, fake_timer):
    def broken_record(tea, seconds):
        raise PermissionError

    monkeypatch.setattr(cli, "record_cup", broken_record)
    result = runner.invoke(cli.app, ["start", "karak"])
    assert result.exit_code == 0
    assert "Could not save this cup" in result.output
    assert len(fake_timer["alert"]) == 1


def test_stats_with_no_cups():
    result = runner.invoke(cli.app, ["stats"])
    assert result.exit_code == 0
    assert "No cups yet" in result.output


def test_stats_after_brewing(fake_timer):
    for tea in ["karak", "karak", "black"]:
        runner.invoke(cli.app, ["start", tea])
    output = runner.invoke(cli.app, ["stats"]).output
    assert "Cups today: 3" in output
    assert "Cups this week: 3" in output
    assert "Cups in total: 3" in output
    assert "Favorite tea: karak" in output
    assert "2" in _row(output, "karak")


def test_stats_keeps_cups_of_removed_teas(fake_timer):
    runner.invoke(cli.app, ["add", "mint", "3"])
    runner.invoke(cli.app, ["start", "mint"])
    runner.invoke(cli.app, ["remove", "mint"])
    assert "mint" in runner.invoke(cli.app, ["stats"]).output


def test_broken_history_shows_clear_error(history_file, monkeypatch, capsys):
    history_file.parent.mkdir(parents=True)
    history_file.write_text("not json")
    monkeypatch.setattr("sys.argv", ["mazaj", "stats"])
    with pytest.raises(SystemExit) as exit_info:
        cli.run()
    assert exit_info.value.code == 1
    assert "Could not read your history file" in capsys.readouterr().err
