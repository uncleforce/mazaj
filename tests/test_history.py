from datetime import date, datetime, timedelta, timezone

import pytest

from mazaj.history import Cup, HistoryFileError, load_history, record_cup, summarize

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


def _cup(tea, day, hour=12):
    return Cup(tea=tea, finished_at=datetime(2026, 12, day, hour, tzinfo=NOW.tzinfo))


def test_summarize_counts_today_week_and_total():
    cups = [_cup("karak", 26), _cup("karak", 27), _cup("black", 28), _cup("karak", 28)]
    stats = summarize(cups, date(2026, 12, 28))
    assert (stats.today, stats.this_week, stats.total) == (2, 3, 4)


@pytest.mark.parametrize("today, this_week", [(26, 1), (27, 1)])
def test_week_starts_on_sunday(today, this_week):
    cups = [_cup("karak", day) for day in (19, 26, 27) if day <= today]
    assert summarize(cups, date(2026, 12, today)).this_week == this_week


def test_late_night_cup_counts_for_its_own_day():
    cups = [_cup("karak", 28, hour=1)]
    assert summarize(cups, date(2026, 12, 28)).today == 1


def test_summarize_sorts_teas_and_finds_favorite():
    cups = [_cup("black", 28), _cup("karak", 28), _cup("karak", 28), _cup("green", 28)]
    stats = summarize(cups, date(2026, 12, 28))
    assert stats.by_tea == [("karak", 2), ("black", 1), ("green", 1)]
    assert stats.favorites == ["karak"]


def test_tied_teas_are_all_favorites():
    stats = summarize([_cup("karak", 28), _cup("black", 28)], date(2026, 12, 28))
    assert stats.favorites == ["black", "karak"]


def test_summarize_empty_history():
    stats = summarize([], date(2026, 12, 28))
    assert (stats.total, stats.favorites, stats.by_tea) == (0, [], [])
