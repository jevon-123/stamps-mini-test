"""
Runner untuk kedua task sekaligus - supaya cukup satu screenshot.

Jalankan dari folder root repo:
    python run_all.py                 # jalankan kedua program
    python run_all.py --with-tests    # plus ringkasan unit test (23 test)

Keluar dengan exit code 1 kalau ada langkah yang gagal, jadi aman dipakai di CI.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WIDTH = 78


def banner(text: str) -> None:
    print()
    print("=" * WIDTH)
    print(f"  {text}")
    print("=" * WIDTH)
    # flush wajib: stdout parent ter-buffer kalau output di-pipe (CI, > file),
    # sedangkan subprocess menulis langsung - tanpa flush urutannya jadi kacau.
    sys.stdout.flush()


def run(label: str, args: list[str], cwd: Path) -> bool:
    """Jalankan satu perintah, tampilkan outputnya, kembalikan True kalau sukses."""
    banner(label)
    result = subprocess.run([sys.executable, *args], cwd=cwd)
    sys.stdout.flush()
    if result.returncode != 0:
        print(f"\n>>> GAGAL: {label} (exit code {result.returncode})", flush=True)
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Jalankan Task 1 dan Task 2.")
    parser.add_argument(
        "--with-tests", action="store_true", help="sekalian jalankan unit test"
    )
    args = parser.parse_args()

    print()
    print("STAMPS MINI TEST - Jevon".center(WIDTH))
    print(
        f"Python {sys.version.split()[0]}  |  {datetime.now():%d %b %Y %H:%M}".center(WIDTH),
        flush=True,
    )

    steps = [
        (
            "TASK 1 - Angka 1..100 terbalik, tanpa prima, Foo / Bar / FooBar",
            ["foobar.py"],
            ROOT / "task1_foobar",
        ),
        (
            "TASK 2 - Prakiraan cuaca Jakarta 5 hari (OpenWeatherMap)",
            ["weather.py"],
            ROOT / "task2_weather",
        ),
    ]

    if args.with_tests:
        steps += [
            ("UNIT TEST - Task 1", ["-m", "unittest"], ROOT / "task1_foobar"),
            ("UNIT TEST - Task 2", ["-m", "unittest"], ROOT / "task2_weather"),
        ]

    failures = [label for label, argv, cwd in steps if not run(label, argv, cwd)]

    banner("SELESAI" if not failures else "SELESAI DENGAN ERROR")
    if failures:
        for label in failures:
            print(f"  GAGAL : {label}")
        return 1

    print("  Semua langkah sukses.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
