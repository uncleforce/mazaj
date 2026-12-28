from datetime import datetime, timedelta, timezone

import pytest

from mazaj.history import Cup, HistoryFileError, load_history, record_cup

NOW = datetime(2026, 12, 28, 16, 30, tzinfo=timezone(timedelta(hours=3)))


def test_no_file_means_empty_history(history_file):
    assert load_history() == []
    assert not history_file.exists()


def test_record_and_load_back():
    assert record_cup("karak", 300, now=NOW) is True
    assert load_history() == [Cup(tea="karak", finished_at=NOW)]


def test_record_keeps_older_cups():
    record_cup("karak", 300, now=NOW)
    record_cup("black", 240, now=NOW)
    assert [cup.tea for cup in load_history()] == ["karak", "black"]


def test_record_uses_local_time_with_offset():
    record_cup("karak", 300)
    finished_at = load_history()[0].finished_at
    assert finished_at.tzinfo is not None
    assert abs(datetime.now().astimezone() - finished_at) < timedelta(minutes=1)


@pytest.mark.parametrize("seconds, counted", [(59, False), (60, True)])
def test_only_brews_of_a_minute_or_more_count(seconds, counted):
    assert record_cup("karak", seconds, now=NOW) is counted
    assert len(load_history()) == int(counted)


@pytest.mark.parametrize(
    "content", ["not json", '{"tea": "karak"}', '{"tea": "karak", "finished_at": "soon"}', "[1]"]
)
def test_broken_history_raises_clear_error(history_file, content):
    history_file.parent.mkdir(parents=True)
    history_file.write_text(content)
    with pytest.raises(HistoryFileError, match="Could not read your history file"):
        load_history()
