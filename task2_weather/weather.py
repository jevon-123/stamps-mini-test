"""
Stamps mini test - Task 2
=========================

Menampilkan prakiraan cuaca Jakarta untuk 5 hari ke depan.

Aturan soal dan bagaimana dipenuhi:
1. Memakai API dari openweathermap.org  -> endpoint "5 day / 3 hour forecast"
   (https://api.openweathermap.org/data/2.5/forecast), termasuk free plan.
2. Output berupa prakiraan Jakarta 5 hari ke depan.
3. Hanya satu temperatur per hari -> dipilih pembacaan yang paling dekat dengan
   jam 12:00 waktu lokal Jakarta, karena jam itu paling mewakili cuaca siang.
4. Tidak butuh akun berbayar (endpoint /data/2.5/forecast gratis).
5. API KEY TIDAK ADA DI SOURCE CODE. Key dibaca dari environment variable
   OWM_API_KEY, atau dari file .env yang tidak di-commit (lihat .env.example).

Tanpa dependency eksternal - hanya standard library Python 3.

Jalankan:
    # Windows PowerShell
    $env:OWM_API_KEY = "xxxxx"; python weather.py

    # Linux / macOS
    OWM_API_KEY=xxxxx python weather.py

    # atau simpan di file .env lalu cukup:
    python weather.py
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

API_URL = "https://api.openweathermap.org/data/2.5/forecast"
ENV_VAR = "OWM_API_KEY"
TARGET_HOUR = 12  # jam acuan pemilihan satu temperatur per hari

HARI_INDONESIA = [
    "Senin",
    "Selasa",
    "Rabu",
    "Kamis",
    "Jumat",
    "Sabtu",
    "Minggu",
]

BULAN_INDONESIA = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "Mei",
    "Jun",
    "Jul",
    "Agu",
    "Sep",
    "Okt",
    "Nov",
    "Des",
]


# --------------------------------------------------------------------------
# API key handling - key tidak pernah ditulis di dalam source code
# --------------------------------------------------------------------------
def load_dotenv(path: Path) -> None:
    """Muat pasangan KEY=VALUE dari file .env ke os.environ.

    Sengaja ditulis manual agar tidak perlu dependency python-dotenv.
    Nilai yang sudah ada di environment tidak ditimpa.
    """
    if not path.is_file():
        return

    # encoding utf-8-sig: file .env yang dibuat Notepad/PowerShell sering ber-BOM,
    # tanpa ini nama variabel pertama jadi "﻿OWM_API_KEY" dan tidak terbaca.
    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def get_api_key() -> str:
    """Ambil API key dari environment variable, atau hentikan program."""
    load_dotenv(Path(__file__).with_name(".env"))
    api_key = os.environ.get(ENV_VAR, "").strip()

    if not api_key:
        sys.exit(
            f"ERROR: environment variable {ENV_VAR} belum di-set.\n\n"
            "Sesuai aturan soal, API key tidak disimpan di dalam source code.\n"
            "Pilih salah satu cara:\n"
            f'  PowerShell : $env:{ENV_VAR} = "API_KEY_ANDA"\n'
            f"  bash/zsh   : export {ENV_VAR}=API_KEY_ANDA\n"
            f"  file .env  : copy .env.example menjadi .env lalu isi {ENV_VAR}"
        )

    return api_key


# --------------------------------------------------------------------------
# Pengambilan data
# --------------------------------------------------------------------------
def fetch_forecast(city: str, api_key: str, units: str = "metric") -> Dict[str, Any]:
    """Panggil endpoint 5 day / 3 hour forecast dan kembalikan JSON-nya."""
    query = urllib.parse.urlencode(
        {"q": city, "appid": api_key, "units": units, "lang": "id"}
    )
    request = urllib.request.Request(
        f"{API_URL}?{query}", headers={"User-Agent": "stamps-mini-test/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        message = body
        try:
            message = json.loads(body).get("message", body)
        except json.JSONDecodeError:
            pass

        if error.code == 401:
            sys.exit(
                "ERROR 401 - API key ditolak OpenWeatherMap.\n"
                f"Pesan dari server: {message}\n"
                "Key baru biasanya perlu waktu sampai beberapa jam untuk aktif."
            )
        sys.exit(f"ERROR HTTP {error.code} dari OpenWeatherMap: {message}")
    except urllib.error.URLError as error:
        sys.exit(f"ERROR jaringan: tidak bisa menghubungi OpenWeatherMap ({error.reason}).")


# --------------------------------------------------------------------------
# Pengolahan: 40 pembacaan per 3 jam -> satu temperatur per hari
# --------------------------------------------------------------------------
def group_by_local_date(
    entries: List[Dict[str, Any]], tz_offset_seconds: int
) -> Dict[str, List[Dict[str, Any]]]:
    """Kelompokkan pembacaan 3 jam-an berdasarkan tanggal waktu lokal kota."""
    local_tz = timezone(timedelta(seconds=tz_offset_seconds))
    grouped: Dict[str, List[Dict[str, Any]]] = {}

    for entry in entries:
        local_time = datetime.fromtimestamp(entry["dt"], tz=local_tz)
        entry["_local_time"] = local_time
        grouped.setdefault(local_time.strftime("%Y-%m-%d"), []).append(entry)

    return grouped


def pick_midday_entry(entries: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Pilih satu pembacaan per hari: yang jamnya paling dekat ke 12:00 lokal."""
    return min(entries, key=lambda e: abs(e["_local_time"].hour - TARGET_HOUR))


def build_daily_forecast(
    payload: Dict[str, Any], days: int = 5
) -> List[Dict[str, Any]]:
    """Ubah response API menjadi maksimal `days` baris, satu temperatur per hari.

    Hari ini dilewati karena soal meminta "5 hari ke depan". Kalau data yang
    tersedia kurang dari 5 hari penuh, hari ini dipakai sebagai cadangan agar
    jumlah baris tetap 5.
    """
    tz_offset = payload.get("city", {}).get("timezone", 0)
    local_tz = timezone(timedelta(seconds=tz_offset))
    today = datetime.now(tz=local_tz).strftime("%Y-%m-%d")

    grouped = group_by_local_date(payload.get("list", []), tz_offset)
    future_dates = sorted(date for date in grouped if date > today)

    selected_dates = future_dates[:days]
    if len(selected_dates) < days and today in grouped:
        selected_dates = ([today] + future_dates)[:days]

    forecast: List[Dict[str, Any]] = []
    for date in selected_dates:
        entry = pick_midday_entry(grouped[date])
        weather = entry.get("weather", [{}])[0]
        forecast.append(
            {
                "date": entry["_local_time"],
                "temp": entry["main"]["temp"],
                "feels_like": entry["main"]["feels_like"],
                "humidity": entry["main"]["humidity"],
                "description": (weather.get("description") or "-").capitalize(),
                "reading_time": entry["_local_time"].strftime("%H:%M"),
            }
        )

    return forecast


# --------------------------------------------------------------------------
# Tampilan
# --------------------------------------------------------------------------
def format_date_indonesia(moment: datetime) -> str:
    """Contoh hasil: 'Selasa, 02 Des 2026'."""
    hari = HARI_INDONESIA[moment.weekday()]
    bulan = BULAN_INDONESIA[moment.month - 1]
    return f"{hari}, {moment.day:02d} {bulan} {moment.year}"


def render(payload: Dict[str, Any], forecast: List[Dict[str, Any]], unit: str) -> str:
    city = payload.get("city", {})
    city_name = city.get("name", "-")
    country = city.get("country", "")
    header = f"Prakiraan Cuaca {city_name}, {country} - 5 Hari ke Depan".strip()

    lines = [
        header,
        "Sumber: OpenWeatherMap (5 day / 3 hour forecast) - free plan",
        f"Temperatur diambil dari pembacaan terdekat jam {TARGET_HOUR:02d}:00 WIB",
        "",
        f"{'Hari / Tanggal':<24} {'Suhu':>9}  {'Terasa':>9}  {'Lembap':>7}  Kondisi",
        "-" * 78,
    ]

    for day in forecast:
        lines.append(
            f"{format_date_indonesia(day['date']):<24} "
            f"{day['temp']:>6.1f} {unit}  "
            f"{day['feels_like']:>6.1f} {unit}  "
            f"{day['humidity']:>6}%  "
            f"{day['description']}"
        )

    lines.append("-" * 78)
    lines.append(f"Total: {len(forecast)} hari")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Prakiraan cuaca 5 hari ke depan dari OpenWeatherMap."
    )
    parser.add_argument(
        "--city", default="Jakarta,ID", help="nama kota (default: Jakarta,ID)"
    )
    parser.add_argument(
        "--units",
        default="metric",
        choices=["metric", "imperial", "standard"],
        help="metric = Celsius (default), imperial = Fahrenheit",
    )
    parser.add_argument("--days", type=int, default=5, help="jumlah hari (default 5)")
    parser.add_argument(
        "--json", action="store_true", help="cetak hasil sebagai JSON, bukan tabel"
    )
    args = parser.parse_args(argv)

    unit_symbol = {"metric": "C", "imperial": "F", "standard": "K"}[args.units]

    payload = fetch_forecast(args.city, get_api_key(), args.units)
    forecast = build_daily_forecast(payload, args.days)

    if not forecast:
        sys.exit("ERROR: API tidak mengembalikan data prakiraan.")

    if args.json:
        print(
            json.dumps(
                [
                    {
                        "tanggal": day["date"].strftime("%Y-%m-%d"),
                        "jam_pembacaan": day["reading_time"],
                        "suhu": day["temp"],
                        "satuan": unit_symbol,
                        "terasa_seperti": day["feels_like"],
                        "kelembapan": day["humidity"],
                        "kondisi": day["description"],
                    }
                    for day in forecast
                ],
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        print(render(payload, forecast, unit_symbol))


if __name__ == "__main__":
    main()
