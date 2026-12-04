"""Tests for shift differential rate math.

Run offline: python3 -m unittest discover tests
"""

import os
import tempfile
import unittest
from datetime import date, datetime, time

from shift_diff import (
    compute_shift,
    cmd_add,
    holiday_hours,
    hours,
    night_overlap,
    validate_shift,
    weekend_hours,
)

DEFAULT_CONFIG = {
    "night_start": "19:00",
    "night_end": "07:00",
    "night_rate": 0.15,
    "weekend_rate": 0.10,
    "holiday_rate": 0.20,
    "holidays": ["2026-12-25"],
}


def shift(date_str, start, end, rate=30.0, notes=""):
    return {"id": "test", "date": date_str, "start": start, "end": end,
            "base_rate": rate, "notes": notes}


def dt(date_str, t):
    return datetime.combine(date.fromisoformat(date_str), t)


class NightOverlapTests(unittest.TestCase):
    def test_full_night_shift(self):
        start = dt("2026-11-03", time(19, 0))
        end = dt("2026-11-04", time(7, 0))
        self.assertEqual(hours(night_overlap(start, end, time(19, 0), time(7, 0))), 12.0)

    def test_day_shift_no_night(self):
        start = dt("2026-11-03", time(7, 0))
        end = dt("2026-11-03", time(19, 0))
        self.assertEqual(hours(night_overlap(start, end, time(19, 0), time(7, 0))), 0.0)

    def test_partial_night_morning(self):
        start = dt("2026-11-03", time(6, 0))
        end = dt("2026-11-03", time(14, 0))
        self.assertEqual(hours(night_overlap(start, end, time(19, 0), time(7, 0))), 1.0)

    def test_partial_night_evening(self):
        start = dt("2026-11-03", time(15, 0))
        end = dt("2026-11-03", time(23, 0))
        self.assertEqual(hours(night_overlap(start, end, time(19, 0), time(7, 0))), 4.0)


class WeekendHoursTests(unittest.TestCase):
    def test_saturday_shift(self):
        start = dt("2026-11-07", time(8, 0))  # Saturday
        end = dt("2026-11-07", time(16, 0))
        self.assertEqual(hours(weekend_hours(start, end)), 8.0)

    def test_sunday_shift(self):
        start = dt("2026-11-08", time(8, 0))  # Sunday
        end = dt("2026-11-08", time(12, 0))
        self.assertEqual(hours(weekend_hours(start, end)), 4.0)

    def test_weekday_shift(self):
        start = dt("2026-11-09", time(8, 0))  # Monday
        end = dt("2026-11-09", time(16, 0))
        self.assertEqual(hours(weekend_hours(start, end)), 0.0)


class HolidayHoursTests(unittest.TestCase):
    def test_holiday_shift(self):
        start = dt("2026-12-25", time(8, 0))
        end = dt("2026-12-25", time(16, 0))
        holidays = {date(2026, 12, 25)}
        self.assertEqual(hours(holiday_hours(start, end, holidays)), 8.0)

    def test_non_holiday_shift(self):
        start = dt("2026-12-24", time(8, 0))
        end = dt("2026-12-24", time(16, 0))
        holidays = {date(2026, 12, 25)}
        self.assertEqual(hours(holiday_hours(start, end, holidays)), 0.0)


class ComputeShiftTests(unittest.TestCase):
    def test_night_weekend_holiday_pay(self):
        # Christmas 2026-12-25 is a Friday. 19:00-07:00 = 12 night hours,
        # holiday hours = Fri 19:00-midnight (5h); Sat 00:00-07:00 is the next day.
        # Weekend hours = Sat 00:00-07:00 (7h).
        result = compute_shift(shift("2026-12-25", "19:00", "07:00", 40.0), DEFAULT_CONFIG)
        self.assertEqual(result["hours"], 12.0)
        self.assertEqual(result["night_hours"], 12.0)
        self.assertEqual(result["holiday_hours"], 5.0)
        self.assertEqual(result["weekend_hours"], 7.0)
        self.assertEqual(result["base_pay"], 480.0)
        self.assertEqual(result["night_pay"], 72.0)    # 12 * 40 * 0.15
        self.assertEqual(result["holiday_pay"], 40.0)  # 5 * 40 * 0.20
        self.assertEqual(result["weekend_pay"], 28.0)  # 7 * 40 * 0.10
        self.assertEqual(result["total_pay"], 620.0)

    def test_weekday_day_shift_only_base_pay(self):
        result = compute_shift(shift("2026-11-09", "08:00", "16:00", 30.0), DEFAULT_CONFIG)
        self.assertEqual(result["hours"], 8.0)
        self.assertEqual(result["night_hours"], 0.0)
        self.assertEqual(result["weekend_hours"], 0.0)
        self.assertEqual(result["holiday_hours"], 0.0)
        self.assertEqual(result["base_pay"], 240.0)
        self.assertEqual(result["total_pay"], 240.0)

    def test_saturday_night_shift(self):
        # 2026-11-07 is Saturday. 23:00-07:00 = 8 hours total, all night,
        # weekend: 23:00-midnight Sat (1h) + midnight-07:00 Sun (7h) = 8h.
        result = compute_shift(shift("2026-11-07", "23:00", "07:00", 30.0), DEFAULT_CONFIG)
        self.assertEqual(result["hours"], 8.0)
        self.assertEqual(result["night_hours"], 8.0)
        self.assertEqual(result["weekend_hours"], 8.0)
        self.assertEqual(result["base_pay"], 240.0)
        self.assertEqual(result["night_pay"], 36.0)    # 8 * 30 * 0.15
        self.assertEqual(result["weekend_pay"], 24.0)  # 8 * 30 * 0.10
        self.assertEqual(result["total_pay"], 300.0)


class ValidationTests(unittest.TestCase):
    def test_rejects_bad_date(self):
        self.assertIsNotNone(validate_shift("not-a-date", "08:00", "16:00", 30.0))

    def test_rejects_bad_time(self):
        self.assertIsNotNone(validate_shift("2026-11-09", "25:00", "16:00", 30.0))

    def test_rejects_negative_rate(self):
        self.assertIsNotNone(validate_shift("2026-11-09", "08:00", "16:00", -5.0))

    def test_accepts_valid_shift(self):
        self.assertIsNone(validate_shift("2026-11-09", "08:00", "16:00", 30.0))

    def test_cmd_add_rejects_invalid_shift(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = os.path.join(tmpdir, "shifts.json")
            args = type("Args", (), {
                "storage": storage, "date": "bad-date", "start": "08:00",
                "end": "16:00", "rate": 30.0, "notes": "",
            })()
            self.assertEqual(cmd_add(args), 1)
            self.assertFalse(os.path.exists(storage))


if __name__ == "__main__":
    unittest.main()
