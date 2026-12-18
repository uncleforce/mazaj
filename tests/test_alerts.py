"""Alert tests. None of these play a real sound or show a real notification:
monkeypatch swaps the real tools for fakes during each test."""

import subprocess

from mazaj import alerts


def _broken_run(*args, **kwargs):
    raise OSError("tool is broken")


def test_play_sound_uses_bell_when_not_on_mac(monkeypatch, capsys):
    monkeypatch.setattr(alerts.sys, "platform", "linux")
    assert alerts.play_sound() is False
    assert capsys.readouterr().out == "\a"


def test_play_sound_falls_back_to_bell_when_afplay_fails(monkeypatch, capsys, tmp_path):
    sound = tmp_path / "Glass.aiff"
    sound.touch()
    monkeypatch.setattr(alerts.sys, "platform", "darwin")
    monkeypatch.setattr(alerts, "MAC_SOUND", sound)
    monkeypatch.setattr(alerts.shutil, "which", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr(alerts.subprocess, "run", _broken_run)

    assert alerts.play_sound() is False
    assert capsys.readouterr().out == "\a"


def test_notify_falls_back_to_osascript_on_mac(monkeypatch):
    calls = []
    monkeypatch.setattr(alerts, "_notify_with_plyer", lambda title, message: False)
    monkeypatch.setattr(alerts.sys, "platform", "darwin")
    monkeypatch.setattr(alerts.shutil, "which", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr(alerts.subprocess, "run", lambda cmd, **kw: calls.append(cmd))

    assert alerts.notify("mazaj", 'Tea "ready"') is True
    # Title and message are passed as separate arguments at the end.
    assert calls[0][0] == "osascript"
    assert calls[0][-2:] == ["mazaj", 'Tea "ready"']


def test_notify_returns_false_when_nothing_works(monkeypatch):
    monkeypatch.setattr(alerts, "_notify_with_plyer", lambda title, message: False)
    monkeypatch.setattr(alerts.sys, "platform", "linux")
    assert alerts.notify("mazaj", "ready") is False


def test_alert_never_raises_when_everything_fails(monkeypatch):
    monkeypatch.setattr(alerts.sys, "platform", "darwin")
    monkeypatch.setattr(alerts.subprocess, "run", _broken_run)
    alerts.alert("mazaj", "ready")  # passing means: no exception


def test_osascript_failure_returns_false(monkeypatch):
    def failing_run(cmd, **kwargs):
        raise subprocess.CalledProcessError(1, cmd)

    monkeypatch.setattr(alerts.shutil, "which", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr(alerts.subprocess, "run", failing_run)
    assert alerts._notify_with_osascript("mazaj", "ready") is False
