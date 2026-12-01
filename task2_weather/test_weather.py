"""Unit test Task 2 - menguji logika pengolahan data tanpa memanggil API.

Jalankan: python -m unittest -v
"""

import unittest
from datetime import datetime, timedelta, timezone

from weather import (
    build_daily_forecast,
    format_date_indonesia,
    group_by_local_date,
    pick_midday_entry,
)

WIB = timezone(timedelta(hours=7))
TZ_OFFSET = 7 * 3600  # Jakarta = UTC+7


def make_entry(local_dt: datetime, temp: float, description: str = "cerah"):
    """Bangun satu pembacaan palsu seperti format response OpenWeatherMap."""
    return {
        "dt": int(local_dt.timestamp()),
        "main": {"temp": temp, "feels_like": temp + 2, "humidity": 60},
        "weather": [{"description": description}],
    }


def make_payload(start: datetime, days: int = 6):
    """Bangun payload palsu: pembacaan tiap 3 jam selama beberapa hari."""
    entries = []
    for day in range(days):
        for hour in range(0, 24, 3):
            moment = (start + timedelta(days=day)).replace(
                hour=hour, minute=0, second=0, microsecond=0
            )
            entries.append(make_entry(moment, temp=25 + hour / 10))
    return {
        "city": {"name": "Jakarta", "country": "ID", "timezone": TZ_OFFSET},
        "list": entries,
    }


class TestGroupByLocalDate(unittest.TestCase):
    def test_groups_per_local_date(self):
        start = datetime.now(tz=WIB).replace(hour=0)
        payload = make_payload(start, days=3)
        grouped = group_by_local_date(payload["list"], TZ_OFFSET)

        self.assertEqual(len(grouped), 3)
        for entries in grouped.values():
            self.assertEqual(len(entries), 8)  # 24 jam / 3 jam = 8 pembacaan

    def test_uses_jakarta_timezone_not_utc(self):
        # 23:00 WIB = 16:00 UTC. Kalau dikelompokkan pakai UTC tanggalnya benar,
        # tapi kalau offset salah jamnya ikut bergeser.
        moment = datetime(2026, 12, 2, 23, 0, tzinfo=WIB)
        grouped = group_by_local_date([make_entry(moment, 30)], TZ_OFFSET)

        self.assertIn("2026-12-02", grouped)
        self.assertEqual(grouped["2026-12-02"][0]["_local_time"].hour, 23)


class TestPickMiddayEntry(unittest.TestCase):
    def test_picks_entry_closest_to_noon(self):
        base = datetime(2026, 12, 3, tzinfo=WIB)
        entries = [
            make_entry(base.replace(hour=3), 24.0),
            make_entry(base.replace(hour=12), 31.0),
            make_entry(base.replace(hour=21), 26.0),
        ]
        grouped = group_by_local_date(entries, TZ_OFFSET)
        chosen = pick_midday_entry(grouped["2026-12-03"])

        self.assertEqual(chosen["main"]["temp"], 31.0)

    def test_falls_back_to_nearest_available_hour(self):
        # Hari terakhir dari API sering hanya punya pembacaan pagi.
        base = datetime(2026, 12, 6, tzinfo=WIB)
        entries = [
            make_entry(base.replace(hour=0), 24.0),
            make_entry(base.replace(hour=9), 29.0),
        ]
        grouped = group_by_local_date(entries, TZ_OFFSET)
        chosen = pick_midday_entry(grouped["2026-12-06"])

        self.assertEqual(chosen["main"]["temp"], 29.0)  # 09:00 lebih dekat ke 12:00


class TestBuildDailyForecast(unittest.TestCase):
    def setUp(self):
        today = datetime.now(tz=WIB).replace(hour=0, minute=0, second=0, microsecond=0)
        self.today_str = today.strftime("%Y-%m-%d")
        self.payload = make_payload(today, days=6)
        self.forecast = build_daily_forecast(self.payload, days=5)

    def test_returns_exactly_five_days(self):
        self.assertEqual(len(self.forecast), 5)

    def test_one_temperature_per_day(self):
        # satu baris per tanggal, tidak ada tanggal yang muncul dua kali
        dates = [day["date"].strftime("%Y-%m-%d") for day in self.forecast]
        self.assertEqual(len(dates), len(set(dates)))

    def test_skips_today(self):
        dates = [day["date"].strftime("%Y-%m-%d") for day in self.forecast]
        self.assertNotIn(self.today_str, dates)

    def test_dates_are_sorted_ascending(self):
        dates = [day["date"] for day in self.forecast]
        self.assertEqual(dates, sorted(dates))

    def test_includes_today_when_future_data_insufficient(self):
        # API hanya mengembalikan hari ini + 3 hari ke depan
        today = datetime.now(tz=WIB).replace(hour=0, minute=0, second=0, microsecond=0)
        short_payload = make_payload(today, days=4)
        forecast = build_daily_forecast(short_payload, days=5)

        dates = [day["date"].strftime("%Y-%m-%d") for day in forecast]
        self.assertEqual(len(forecast), 4)
        self.assertIn(self.today_str, dates)

    def test_description_is_capitalized(self):
        for day in self.forecast:
            self.assertEqual(day["description"], day["description"][0].upper() + day["description"][1:])


class TestFormatDateIndonesia(unittest.TestCase):
    def test_weekday_and_month_in_indonesian(self):
        # 2 Desember 2026 adalah hari Rabu
        self.assertEqual(
            format_date_indonesia(datetime(2026, 12, 2, tzinfo=WIB)),
            "Rabu, 02 Des 2026",
        )

    def test_single_digit_day_is_padded(self):
        self.assertEqual(
            format_date_indonesia(datetime(2027, 1, 5, tzinfo=WIB)),
            "Selasa, 05 Jan 2027",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
