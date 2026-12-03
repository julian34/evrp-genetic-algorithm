# Daftar Perintah CLI — HF-EVRPTW-PC

Semua perintah dijalankan **dari folder `project_ga`** dengan bentuk `python -m src.nama_modul` (tanpa `.py`).

```
cd C:\Users\jardm\Documents\TAO\UAS\project_ga
```

> Jangan jalankan `python src/evaluation.py` atau tombol Run langsung. Cara itu memunculkan error
> `attempted relative import with no known parent package`.

---

## 1. Daftar Modul

| No | Perintah | Fungsi | Hasil |
|---|---|---|---|
| 1 | `python -m src.data_generator` | Membuat dataset pelanggan baru (20 pelanggan, seed 42) | CSV di `data/` |
| 2 | `python -m src.peta` | Menggambar peta depot, pelanggan, dan stasiun | PNG di `figures/` |
| 3 | `python -m src.model` | Memeriksa data yang terbaca dari CSV | Teks di terminal |
| 4 | `python -m src.evaluation` | Simulasi **satu rute** dengan partial charging | Teks di terminal |
| 5 | `python -m src.fitness` | Fitness satu rute: biaya dan penalti | Teks di terminal |
| 6 | `python -m src.chromosome` | Contoh kromosom acak 6 pelanggan | Teks di terminal |
| 7 | `python -m src.solution` | Fitness satu kromosom acak untuk semua kendaraan | Teks + peta |
| 8 | `python -m src.peta_rute` | Peta rute dari kromosom | PNG |
| 9 | `python -m src.random_search` | Random Search (pembanding) | CSV, grafik, peta |
| 10 | `python -m src.genetic_algorithm` | Genetic Algorithm | CSV, JSON, grafik, peta |
| Uji | `python -m unittest discover -s tests -v` | Menjalankan semua unit test | Hasil uji |

---

## 2. Argumen Setiap Perintah

### 2.1 Simulasi Rute — `src.evaluation`

| Argumen | Fungsi | Contoh Nilai | Default |
|---|---|---|---|
| `--rute` | Urutan pelanggan yang dikunjungi. Depot otomatis ditambahkan di awal dan akhir | `C1 C4 C6` / `P1 P4 P6` / `1 4 6` | `1 4 6` |
| `--kendaraan` | Kendaraan yang dipakai | `V1` – `V5` | `V1` |
| `--data` | File CSV pelanggan | `customers_seed_42_20261201_222918.csv` | File `customers_seed_*.csv` terbaru di `data/` |
| `--tanpa-stasiun` | Simulasi tanpa stasiun charging (hanya baterai awal) | — (flag) | Stasiun digunakan |
| `-h`, `--help` | Menampilkan bantuan | — | — |

### 2.2 Evaluasi Kromosom — `src.solution`

| Argumen | Fungsi | Contoh Nilai | Default |
|---|---|---|---|
| `--kromosom` | Urutan **semua** ID pelanggan (20 ID unik). Decoder membagi ke kendaraan V1–V5 | `1 4 6 2 3 5 7 8 9 10 11 12 13 14 15 16 17 18 19 20` | Kromosom acak |
| `--seed` | Seed kromosom acak (jika `--kromosom` tidak diisi) | `0` – `9` | `0` |

Contoh:

```
python -m src.solution --kromosom 1 4 6 2 3 5 7 8 9 10 11 12 13 14 15 16 17 18 19 20
python -m src.solution --seed 3
```

### 2.3 Genetic Algorithm — `src.genetic_algorithm`

| Argumen | Fungsi | Contoh Nilai | Default |
|---|---|---|---|
| `--dataset` | File CSV pelanggan | `customers_seed_42_20261201_222918.csv` | Dataset terbaru |
| `--evaluations` | Jumlah evaluasi fitness | `600`, `20000` | `20000` |
| `--seed` | Seed acak pencarian | `0` – `9` | `0` |
| `--log-every` | Interval cetak progres | `100`, `2000` | `10` |

### 2.4 Random Search — `src.random_search`

| Argumen | Fungsi | Contoh Nilai | Default |
|---|---|---|---|
| `--dataset` | File CSV pelanggan | `customers_seed_42_20261201_222918.csv` | Dataset terbaru |
| `--evaluations` | Jumlah kromosom acak yang diperiksa | `60`, `20000` | `60` |
| `--seed` | Seed acak pencarian | `0` – `9` | `0` |

### 2.5 Peta Rute — `src.peta_rute`

| Argumen | Fungsi | Contoh Nilai | Default |
|---|---|---|---|
| `--dataset` | File CSV pelanggan | `customers_seed_42_20261201_222918.csv` | Dataset terbaru |

---

## 3. Contoh Perintah Siap Pakai

### 3.1 Simulasi Rute Manual

| Rute | Perintah |
|---|---|
| D → C1 → C4 → C6 → D (V1) | `python -m src.evaluation --rute C1 C4 C6 --kendaraan V1` |
| D → C4 → C6 → C1 → D (V2) | `python -m src.evaluation --rute C4 C6 C1 --kendaraan V2` |
| D → C6 → C4 → C1 → D (V3) | `python -m src.evaluation --rute C6 C4 C1 --kendaraan V3` |
| D → C1 → C4 → C6 → D tanpa stasiun | `python -m src.evaluation --rute C1 C4 C6 --kendaraan V1 --tanpa-stasiun` |
| Satu pelanggan saja | `python -m src.evaluation --rute C5 --kendaraan V5` |
| Dataset tertentu | `python -m src.evaluation --rute 1 4 6 --data customers_seed_42_20261201_222918.csv` |
| Bantuan | `python -m src.evaluation --help` |

### 3.2 Optimasi

| Tujuan | Perintah |
|---|---|
| GA uji cepat | `python -m src.genetic_algorithm --evaluations 600 --seed 0 --log-every 100` |
| Random Search uji cepat (pasangan GA di atas) | `python -m src.random_search --evaluations 600 --seed 0` |
| GA penuh | `python -m src.genetic_algorithm --evaluations 20000 --seed 0 --log-every 2000` |
| Random Search setara GA (pasangan GA di atas) | `python -m src.random_search --evaluations 20000 --seed 0` |
| GA 10 seed (PowerShell) | `0..9 \| ForEach-Object { python -m src.genetic_algorithm --seed $_ --log-every 2000 }` |
| Random Search 10 seed (PowerShell) | `0..9 \| ForEach-Object { python -m src.random_search --evaluations 20000 --seed $_ }` |

---

## 4. Membaca Hasil `src.evaluation`

| Bagian Output | Arti |
|---|---|
| `Rute` | Rute aktual, termasuk stasiun charging (`S1`, `S2`, …) yang disisipkan otomatis |
| `Tunggu` | Menit menunggu karena tiba sebelum time window dibuka |
| `Terlambat` | Menit terlambat karena tiba setelah time window ditutup |
| `Energi charging` | kWh yang diisi di stasiun (partial charging) |
| `Kapasitas aman` | Total muatan ≤ kapasitas kendaraan |
| `Baterai aman` | Baterai tidak pernah habis di perjalanan |
| `Batas baterai min` | 20% × kapasitas baterai (`MIN_BATTERY_RATIO` di `config.py`) |
| `Baterai terendah` | Baterai paling rendah saat tiba di stasiun, pelanggan, atau depot |
| `Baterai >= batas` | `True` jika baterai terendah ≥ batas 20% di **setiap** titik rute |
| `Time window aman` | Tidak ada keterlambatan di pelanggan mana pun |
| `Depot aman` | Kembali ke depot sebelum tutup (14:00) |
| `FEASIBLE` | `True` hanya jika semua batasan di atas terpenuhi |
| `ALASAN GAGAL` | Muncul jika rute terhenti, misalnya tidak ada stasiun yang terjangkau |

---

## 5. Error yang Sering Muncul

| Pesan Error | Penyebab | Solusi |
|---|---|---|
| `attempted relative import with no known parent package` | File dijalankan langsung | Gunakan `python -m src.nama_modul` dari folder `project_ga` |
| `No module named src` | Terminal tidak berada di folder `project_ga` | `cd` ke folder `project_ga` terlebih dahulu |
| `Dataset pelanggan tidak ditemukan` | Belum ada CSV pelanggan di `data/` | Jalankan `python -m src.data_generator` |
| `Pelanggan C99 tidak ada di dataset` | ID pelanggan di `--rute` tidak ada | Gunakan ID 1–20 |
| `Kendaraan V9 tidak ada` | Nama kendaraan salah | Gunakan `V1` – `V5` |
