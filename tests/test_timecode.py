import pytest

from shorts_pipeline.timecode import hhmmss_to_seconds, seconds_to_hhmmss


def test_seconds_to_hhmmss_basic() -> None:
    assert seconds_to_hhmmss(0) == "00:00:00"
    assert seconds_to_hhmmss(65) == "00:01:05"
    assert seconds_to_hhmmss(3661) == "01:01:01"


def test_hhmmss_to_seconds_basic() -> None:
    assert hhmmss_to_seconds("00:00:00") == 0
    assert hhmmss_to_seconds("00:01:05") == 65
    assert hhmmss_to_seconds("01:01:01") == 3661


@pytest.mark.parametrize("bad", ["1:2:3", "00:60:00", "00:00:60", "abc"])
def test_hhmmss_to_seconds_invalid(bad: str) -> None:
    with pytest.raises(ValueError):
        hhmmss_to_seconds(bad)
