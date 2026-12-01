"""Unit test untuk Task 1. Jalankan: python -m unittest -v"""

import unittest

from foobar import build_output, sieve_primes, transform


class TestSievePrimes(unittest.TestCase):
    def test_small_primes(self):
        is_prime = sieve_primes(20)
        primes = [n for n, prime in enumerate(is_prime) if prime]
        self.assertEqual(primes, [2, 3, 5, 7, 11, 13, 17, 19])

    def test_one_and_zero_are_not_prime(self):
        is_prime = sieve_primes(10)
        self.assertFalse(is_prime[0])
        self.assertFalse(is_prime[1])


class TestTransform(unittest.TestCase):
    def test_divisible_by_three(self):
        self.assertEqual(transform(9), "Foo")

    def test_divisible_by_five(self):
        self.assertEqual(transform(10), "Bar")

    def test_divisible_by_both(self):
        self.assertEqual(transform(15), "FooBar")
        self.assertEqual(transform(90), "FooBar")

    def test_plain_number(self):
        self.assertEqual(transform(98), "98")


class TestBuildOutput(unittest.TestCase):
    def setUp(self):
        self.output = build_output(1, 100)

    def test_starts_at_hundred_descending(self):
        # 100 habis dibagi 5 -> Bar, 99 habis dibagi 3 -> Foo, 98 biasa
        self.assertEqual(self.output[:3], ["Bar", "Foo", "98"])

    def test_ends_with_one(self):
        # 2 prima (skip), 1 bukan prima -> tetap dicetak
        self.assertEqual(self.output[-1], "1")

    def test_no_primes_printed(self):
        is_prime = sieve_primes(100)
        printed_numbers = {int(v) for v in self.output if v.isdigit()}
        for n in printed_numbers:
            self.assertFalse(is_prime[n], f"{n} adalah prima tapi ikut tercetak")

    def test_prime_multiples_excluded(self):
        # 3 dan 5 prima, jadi jumlah "Foo"/"Bar" tidak menghitung keduanya
        self.assertEqual(self.output.count("FooBar"), 6)  # 15,30,45,60,75,90
        # kelipatan 3 = 33 angka, minus 6 FooBar, minus angka 3 (prima) = 26
        self.assertEqual(self.output.count("Foo"), 26)
        self.assertEqual(self.output.count("Bar"), 13)  # kelipatan 5 selain 5 & FooBar

    def test_total_count(self):
        # 100 angka - 25 bilangan prima = 75 nilai tercetak
        self.assertEqual(len(self.output), 75)


if __name__ == "__main__":
    unittest.main(verbosity=2)
