"""
Stamps mini test - Task 1
=========================

Buat list angka 1..100, cetak dalam urutan terbalik (100 -> 1) dengan aturan:

1. Angka prima tidak dicetak sama sekali.
2. Angka yang habis dibagi 3        -> "Foo"
3. Angka yang habis dibagi 5        -> "Bar"
4. Angka yang habis dibagi 3 dan 5  -> "FooBar"
5. Output dicetak horizontal (satu baris), bukan vertikal.

Catatan desain:
- Aturan "jangan cetak prima" dievaluasi lebih dulu, sesuai urutan aturan di
  soal. Jadi 3 dan 5 (prima sekaligus kelipatan 3/5) tetap TIDAK dicetak.
- 1 bukan bilangan prima, jadi 1 tetap dicetak.

Jalankan:
    python foobar.py
    python foobar.py --start 1 --end 100 --sep " "
"""

from __future__ import annotations

import argparse
from typing import List


def sieve_primes(limit: int) -> List[bool]:
    """Sieve of Eratosthenes.

    Mengembalikan list boolean sepanjang limit + 1, di mana is_prime[n] == True
    berarti n adalah bilangan prima. O(n log log n), jauh lebih efisien daripada
    cek prima satu per satu di dalam loop.
    """
    if limit < 2:
        return [False] * (limit + 1)

    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False

    p = 2
    while p * p <= limit:
        if is_prime[p]:
            for multiple in range(p * p, limit + 1, p):
                is_prime[multiple] = False
        p += 1

    return is_prime


def transform(number: int) -> str:
    """Terapkan aturan Foo / Bar / FooBar pada satu angka."""
    by_three = number % 3 == 0
    by_five = number % 5 == 0

    if by_three and by_five:
        return "FooBar"
    if by_three:
        return "Foo"
    if by_five:
        return "Bar"
    return str(number)


def build_output(start: int = 1, end: int = 100) -> List[str]:
    """Bangun daftar hasil dari end turun ke start, tanpa bilangan prima."""
    numbers = list(range(start, end + 1))  # list angka 1..100
    is_prime = sieve_primes(end)

    result: List[str] = []
    for number in reversed(numbers):  # urutan terbalik: 100 -> 1
        if is_prime[number]:
            continue  # aturan 1: bilangan prima tidak dicetak
        result.append(transform(number))

    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Cetak 1..100 terbalik, skip prima, Foo/Bar/FooBar."
    )
    parser.add_argument("--start", type=int, default=1, help="angka awal (default 1)")
    parser.add_argument("--end", type=int, default=100, help="angka akhir (default 100)")
    parser.add_argument(
        "--sep", default=" ", help='pemisah antar nilai (default spasi, mis. --sep ", ")'
    )
    args = parser.parse_args()

    output = build_output(args.start, args.end)
    print(args.sep.join(output))  # horizontal: satu baris
    print()
    print(f"Total nilai tercetak: {len(output)} dari {args.end - args.start + 1} angka")


if __name__ == "__main__":
    main()
