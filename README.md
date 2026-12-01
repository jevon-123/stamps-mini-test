# Stamps Mini Test — Jevon

Bahasa: **Python 3** (tanpa dependency eksternal untuk Task 1).

```
stamps-test/
├── task1_foobar/
│   ├── foobar.py         # program utama
│   └── test_foobar.py    # unit test (11 test, unittest bawaan Python)
├── task2_weather/
│   ├── weather.py        # program utama
│   ├── test_weather.py   # unit test (12 test, tanpa panggil jaringan)
│   ├── .env.example      # template API key
│   └── .env              # API key asli - TIDAK di-commit (.gitignore)
├── run_all.py            # jalankan kedua task sekaligus (untuk screenshot)
├── .gitignore
└── README.md
```

Tidak ada dependency eksternal — cukup Python 3 (dites di Python 3.13, Windows).

## Jalankan keduanya sekaligus

```bash
python run_all.py                 # Task 1 + Task 2
python run_all.py --with-tests    # plus 23 unit test
```

Exit code 1 kalau ada langkah yang gagal.

## Task 1 — Small Program

Membuat list angka 1–100, mencetaknya terbalik (100 → 1) dengan aturan:

| Aturan | Perlakuan |
|---|---|
| Bilangan prima | tidak dicetak |
| Habis dibagi 3 | `Foo` |
| Habis dibagi 5 | `Bar` |
| Habis dibagi 3 dan 5 | `FooBar` |
| Format | horizontal (satu baris) |

### Cara menjalankan

```bash
cd task1_foobar
python foobar.py
```

Opsional:

```bash
python foobar.py --start 1 --end 100 --sep ", "
```

### Output

```
Bar Foo 98 Foo Bar 94 Foo 92 91 FooBar 88 Foo 86 Bar Foo 82 Foo Bar Foo 77 76
FooBar 74 Foo Bar Foo 68 Foo Bar 64 Foo 62 FooBar 58 Foo 56 Bar Foo 52 Foo Bar
49 Foo 46 FooBar 44 Foo Bar Foo 38 Foo Bar 34 Foo 32 FooBar 28 Foo 26 Bar Foo
22 Foo Bar Foo 16 FooBar 14 Foo Bar Foo 8 Foo 4 1

Total nilai tercetak: 75 dari 100 angka
```

(di terminal semuanya tercetak dalam **satu baris**; di atas dipotong agar rapi di README)

### Keputusan desain

1. **Urutan aturan.** Aturan "jangan cetak bilangan prima" dievaluasi lebih dulu
   sesuai urutan di soal, sehingga angka 3 dan 5 — yang prima sekaligus kelipatan
   3 dan 5 — tetap tidak dicetak.
2. **Angka 1** bukan bilangan prima, jadi tetap dicetak sebagai `1`.
3. **Sieve of Eratosthenes** dipakai untuk menandai bilangan prima sekali jalan
   (O(n log log n)) alih-alih mengecek keprimaan di dalam loop.
4. Jumlah akhir: 100 angka − 25 bilangan prima = **75 nilai** tercetak.

### Menjalankan test

```bash
cd task1_foobar
python -m unittest -v
```

Hasil: `Ran 11 tests — OK`.

---

## Task 2 — Prakiraan Cuaca Jakarta 5 Hari

Memakai endpoint gratis OpenWeatherMap **5 day / 3 hour forecast**
(`https://api.openweathermap.org/data/2.5/forecast`), bukan One Call API yang
butuh akun berbayar.

### API key tidak ada di dalam source code

Sesuai aturan soal, key tidak pernah ditulis di file `.py`. Program membacanya
dari environment variable `OWM_API_KEY`, dengan dukungan file `.env` opsional
yang sudah masuk `.gitignore`.

```bash
# cara 1 - environment variable (PowerShell)
$env:OWM_API_KEY = "API_KEY_ANDA"
python weather.py

# cara 1 - environment variable (bash/zsh)
export OWM_API_KEY=API_KEY_ANDA
python weather.py

# cara 2 - file .env
cp .env.example .env     # lalu isi OWM_API_KEY di dalamnya
python weather.py
```

Kalau key belum di-set, program berhenti dengan pesan yang menjelaskan ketiga
cara di atas, bukan crash dengan traceback.

### Cara menjalankan

```bash
cd task2_weather
python weather.py
```

Opsional:

```bash
python weather.py --json                  # output JSON
python weather.py --city Bandung,ID       # kota lain
python weather.py --units imperial        # Fahrenheit
python weather.py --days 3                # jumlah hari
```

### Output

```
Prakiraan Cuaca Jakarta, ID - 5 Hari ke Depan
Sumber: OpenWeatherMap (5 day / 3 hour forecast) - free plan
Temperatur diambil dari pembacaan terdekat jam 12:00 WIB

Hari / Tanggal                Suhu     Terasa   Lembap  Kondisi
------------------------------------------------------------------------------
Rabu, 02 Des 2026          34.7 C    40.3 C      51%  Awan mendung
Kamis, 03 Des 2026         34.0 C    36.6 C      44%  Awan pecah
Jumat, 04 Des 2026         31.9 C    36.3 C      58%  Hujan rintik-rintik
Sabtu, 05 Des 2026         31.4 C    35.4 C      59%  Hujan rintik-rintik
Minggu, 06 Des 2026        32.5 C    36.8 C      55%  Hujan rintik-rintik
------------------------------------------------------------------------------
Total: 5 hari
```

### Keputusan desain

1. **Satu temperatur per hari.** Endpoint gratis mengembalikan 40 pembacaan
   (tiap 3 jam selama 5 hari). Untuk setiap tanggal dipilih pembacaan yang
   jamnya **paling dekat jam 12:00 WIB**, karena itu paling mewakili cuaca
   siang hari. Kalau hari terakhir hanya punya data pagi, dipakai jam terdekat
   yang tersedia.
2. **Zona waktu.** Pengelompokan tanggal memakai offset `city.timezone` dari
   response (WIB, UTC+7), bukan UTC — kalau pakai UTC, pembacaan jam 00:00–06:00
   WIB akan masuk ke tanggal yang salah.
3. **"5 hari ke depan"** diartikan tidak termasuk hari ini. Kalau data dari API
   kurang dari 5 hari penuh, hari ini dipakai sebagai cadangan supaya jumlah
   baris tetap terisi.
4. **Tanpa dependency.** Memakai `urllib.request` dari standard library, jadi
   tidak perlu `pip install requests`. Parser `.env` juga ditulis manual
   (tahan BOM, karena file `.env` dari Notepad/PowerShell di Windows sering
   ber-BOM).
5. **Error handling** spesifik: 401 (key ditolak / belum aktif), HTTP error
   lain, dan kegagalan jaringan masing-masing memberi pesan yang jelas.

### Menjalankan test

```bash
cd task2_weather
python -m unittest -v
```

Hasil: `Ran 12 tests — OK`. Test memakai payload palsu, jadi bisa dijalankan
offline dan tidak menghabiskan kuota API.
