import pytest

from mazaj import history, teas


@pytest.fixture(autouse=True)
def user_teas_file(tmp_path, monkeypatch):
    path = tmp_path / "config" / "teas.json"
    monkeypatch.setattr(teas, "user_teas_path", lambda: path)
    return path


@pytest.fixture(autouse=True)
def history_file(tmp_path, monkeypatch):
    path = tmp_path / "config" / "history.jsonl"
    monkeypatch.setattr(history, "history_path", lambda: path)
    return path
