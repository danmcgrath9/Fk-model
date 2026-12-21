from datetime import date, datetime, timezone

from greyhound.pull import melbourne_today


def test_after_midnight_in_melbourne_is_the_next_day():
    # 15:45 UTC on 21 Dec is 2:45am on 22 Dec in Melbourne (AEDT, UTC+11): yesterday is 21 Dec
    assert melbourne_today(datetime(2026, 12, 21, 15, 45, tzinfo=timezone.utc)) == date(2026, 12, 22)


def test_evening_in_melbourne_is_the_same_day_as_utc():
    # 11:40 UTC on 21 Dec is 10:40pm on 21 Dec in Melbourne: the nightly runs see the same day either way
    assert melbourne_today(datetime(2026, 12, 21, 11, 40, tzinfo=timezone.utc)) == date(2026, 12, 21)


def test_winter_offset():
    # 14:30 UTC on 1 Jul is 12:30am on 2 Jul in Melbourne (AEST, UTC+10)
    assert melbourne_today(datetime(2026, 7, 1, 14, 30, tzinfo=timezone.utc)) == date(2026, 7, 2)
