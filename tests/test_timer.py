from rich.console import Console

from mazaj.timer import countdown, format_time


def test_format_time():
    assert format_time(0) == "00:00"
    assert format_time(59) == "00:59"
    assert format_time(245) == "04:05"


def test_countdown_sleeps_once_per_second():
    calls = []

    def fake_sleep(seconds):
        calls.append(seconds)

    # A Console that writes nowhere visible, so the test output stays clean.
    quiet = Console(quiet=True)
    countdown(5, "Testing", console=quiet, sleep=fake_sleep)

    assert calls == [1, 1, 1, 1, 1]
