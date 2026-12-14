# Panduan Penggunaan: Rute Mobil Listrik

Panduan menjalankan program di folder `project_ga` sesuai kode per 1 Desember 2026 pukul 19:15. Urutan pengerjaan dan bagian yang belum dibuat ada di [TAHAPAN.md](TAHAPAN.md).

Program membuat data, menyimulasikan rute mobil listrik dengan pengisian baterai, lalu mencari rute terbaik dengan **Genetic Algorithm** dan Random Search sebagai pembanding. Eksperimen otomatis banyak seed belum ada.

## 1. Persiapan

Dibutuhkan Python 3.13. Jalankan dari PowerShell:

```powershell
cd C:\Users\jardm\Documents\TAO\UAS
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd project_ga
```

`pip install` cukup sekali. Pustaka luar yang dipakai program saat ini hanya `matplotlib`, untuk peta dan grafik.

## 2. Menjalankan program

Semua perintah dijalankan **dari folder `project_ga`**, dengan bentuk `python -m src.nama` tanpa `.py`.

Daftar lengkap argumen dan contoh perintah ada di [DAFTAR_PERINTAH.md](DAFTAR_PERINTAH.md).

| Urutan | Perintah | Hasil |
|---|---|---|
| 1 | `python -m src.data_generator` | CSV pelanggan baru di `data/` |
| 2 | `python -m src.peta` | Peta PNG di `figures/`, lalu jendela gambar terbuka |
| 3 | `python -m src.model` | Pemeriksaan data yang terbaca |
| 4 | `python -m src.evaluation` | Simulasi satu rute dengan pengisian baterai |
| 5 | `python -m src.fitness` | Fitness satu rute: biaya dan setiap penalti |
| 6 | `python -m src.chromosome` | Contoh kromosom acak 6 pelanggan |
| 7 | `python -m src.solution` | Fitness satu kromosom acak untuk semua mobil, dan petanya |
| 8 | `python -m src.peta_rute` | Peta rute kromosom yang sama |
| 9 | `python -m src.random_search` | Mencari yang terbaik dari 60 kromosom acak; CSV, grafik, dan peta |
| 10 | `python -m src.genetic_algorithm` | Genetic Algorithm 20.000 evaluasi; CSV, JSON, grafik, dan peta |
| Uji | `python -m unittest discover -s tests -v` | 16 uji otomatis |

Langkah 7–10 membuka jendela peta di akhir; tutup agar terminal dapat dipakai lagi. Langkah 10 dengan 20.000 evaluasi berlangsung beberapa menit; untuk mencoba, pakai 600 evaluasi (beberapa detik).

| Pilihan | Dipakai di | Arti |
|---|---|---|
| `--evaluations N` | `random_search`, `genetic_algorithm` | Banyak evaluasi; untuk GA minimal 60 |
| `--seed N` | `random_search`, `genetic_algorithm` | Seed pencarian; bawaan `GA_SEED` |
| `--dataset nama.csv` | `random_search`, `genetic_algorithm`, `peta_rute` | Dataset tertentu |
| `--log-every N` | `genetic_algorithm` | Tampilkan kemajuan setiap N evaluasi |

```powershell
python -m src.genetic_algorithm --evaluations 600 --seed 1 --log-every 100
python -m src.random_search --evaluations 20000 --seed 1
```

Menjalankan GA untuk seed 0–9 tanpa jendela peta:

```powershell
$env:MPLBACKEND = "Agg"
0..9 | ForEach-Object { python -m src.genetic_algorithm --seed $_ --log-every 2000 }
Remove-Item Env:MPLBACKEND
```

> **Perhatian.** `solution`, `peta_rute`, dan `genetic_algorithm` menyimpan peta dengan nama yang sama, `rute_<dataset>_ga_seed_<GA_SEED>.png`, jadi **saling menimpa**, termasuk antar-seed. Nomor seed di namanya diambil dari `config.py`, bukan dari `--seed`. Salin petanya setelah setiap run. Peta Random Search, serta semua CSV, JSON, dan grafik, tidak tertimpa karena namanya memuat waktu.

### Membandingkan GA dan Random Search dengan adil

1. Pakai `--evaluations` yang sama, sebaiknya 20.000.
2. Pakai seed yang sama; populasi awalnya akan sama.
3. Jangan mengubah `DECODER_MODE`, `REPAIR_ENABLED`, atau dataset di antara keduanya.
4. Jangan mencampur CSV Random Search sebelum 18:44, karena memakai decoder lain.

`charging.py`, `decoder.py`, `repair.py`, dan `ga_operators.py` hanya berisi kelas; menjalankannya langsung tidak menampilkan apa pun.

Langkah 1 boleh dilewati karena CSV sudah tersedia. Pada langkah 2, tutup jendela gambar agar terminal dapat dipakai lagi.

```mermaid
flowchart LR
    C["config.py"] --> G["data_generator.py"]
    G --> P["customers_seed_*.csv"]
    P --> M["model.py: Instance"]
    V["vehicles.csv"] --> M
    M --> E["evaluation.py: RouteSimulator"]
    H["charging.py: ChargingPolicy"] --> E
    E --> N["fitness.py: FitnessEvaluator"]
    K["chromosome.py: Chromosome"] --> D["decoder.py: Decoder"]
    E --> D
    D --> I["repair.py: InsertionRepair"]
    I --> S["solution.py: SolutionEvaluator"]
    N --> S
    S --> R["random_search.py: RandomSearch"]
    S --> A["genetic_algorithm.py: GeneticAlgorithm"]
    B["ga_operators.py: GAOperators"] --> A
    R --> Q["peta_rute.py: gambar_peta"]
    A --> Q
    R --> O["results/ dan grafik"]
    A --> O
    P --> T["peta.py"]
    T --> F["figures/peta_*.png"]
```

### Dataset yang dipakai

Semua program yang membaca data memakai `customers_seed_*.csv` yang **terakhir dimodifikasi**, kecuali `--dataset` diisi. Nama dataset selalu dicetak di keluaran; periksa sebelum membaca hasil.

## 3. Susunan berkas

| Berkas | Isi |
|---|---|
| `src/config.py` | Angka pengaturan |
| `src/data_generator.py` | `CustomerGenerator` |
| `src/model.py` | `Node`, `Depot`, `Customer`, `Station`, `Vehicle`, `Instance` |
| `src/charging.py` | `ChargingPolicy`: memilih stasiun dan banyaknya energi yang diisi |
| `src/evaluation.py` | `RouteSimulator`: simulasi satu rute |
| `src/fitness.py` | `FitnessEvaluator`: biaya dan penalti satu rute |
| `src/chromosome.py` | `Chromosome`: urutan pelanggan |
| `src/decoder.py` | `Decoder`: membagi pelanggan ke mobil |
| `src/repair.py` | `InsertionRepair`: menyisipkan pelanggan yang belum ditugaskan |
| `src/solution.py` | `SolutionEvaluator`: fitness seluruh mobil |
| `src/random_search.py` | `RandomSearch`, penyimpan riwayat, dan grafik |
| `src/ga_operators.py` | `GAOperators`: tournament, OX, dan mutasi tukar |
| `src/genetic_algorithm.py` | `GeneticAlgorithm`, penyimpan hasil, dan grafik |
| `src/peta_rute.py` | `gambar_peta()`: peta rute semua mobil |
| `src/peta.py` | Skrip peta pelanggan, belum berbentuk kelas |
| `tests/test_charging.py` | 4 uji pengisian |
| `tests/test_fitness.py` | 2 uji fitness |
| `tests/test_decoder.py` | 3 uji decoder |
| `tests/test_repair.py` | 3 uji repair |
| `tests/test_ga_operators.py` | 4 uji operator GA |
| `data/vehicles.csv` | Data 5 mobil |
| `figures/struktur_class.drawio` | Diagram kelas, buka dengan draw.io |
| `figures/Evaluasi 1/` | Dashboard hasil 1–8; baca catatan gambar 2, 6, 7, dan 8 di `TAHAPAN.md` |
| `figures/random_search_*_konvergensi.png` | Grafik fitness terbaik Random Search |
| `figures/random_search_*_peta.png` | Peta solusi Random Search |
| `figures/ga_*_convergence.png` | Grafik fitness terbaik GA |
| `figures/rute_*.png` | Peta rute terakhir |
| `results/random_search_*.csv` | Riwayat Random Search |
| `results/ga_*_history.csv` | Riwayat GA |
| `results/ga_*_best.json` | Solusi terbaik GA dan pengaturannya |
| `notebooks/` | Tautan notebook Google Colab |

## 4. Data

### Pelanggan

| Kolom | Arti | Contoh |
|---|---|---|
| `id` | Nomor pelanggan | 1 |
| `x`, `y` | Koordinat bilangan bulat, km | 10, -7 |
| `q` | Permintaan, unit | 2 |
| `a` | Jam paling awal mulai dilayani | 09:34 |
| `b` | Jam paling lambat **mulai** dilayani | 10:51 |

Nama berkas: `customers_seed_<seed>_<tanggal>_<jam>.csv`. Seed dan pengaturan yang sama menghasilkan isi yang sama; hanya nama berkasnya berbeda. Berkas lama tidak ditimpa.

### Mobil

| Mobil | Q (unit) | B (kWh) | h (kWh/km) | cv (biaya tetap) |
|---|---|---|---|---|
| V1 | 30 | 60 | 1,2 | 30 |
| V2 | 25 | 50 | 1,1 | 25 |
| V3 | 20 | 45 | 1,0 | 20 |
| V4 | 15 | 40 | 0,9 | 15 |
| V5 | 10 | 35 | 0,8 | 10 |

Di CSV, desimal memakai titik (`1.2`).

Depot berada di (0, 0), buka 08:00–14:00. Stasiun berada di S1 (4, 4), S2 (-4, -3), S3 (-7, 8), S4 (4, -6). Keduanya diatur di `config.py`.

## 5. Mengubah pengaturan

| Ingin mengubah | Di mana | Setelah itu jalankan |
|---|---|---|
| Data acak lain | `DATA_SEED` | `data_generator` |
| Banyak pelanggan | `N_CUSTOMERS` | `data_generator` |
| Rentang koordinat | `MIN_COORD`, `MAX_COORD` | `data_generator` |
| Rentang permintaan | `MIN_DEMAND`, `MAX_DEMAND` | `data_generator` |
| Jendela waktu (menit) | `EARLIEST_START`, `LATEST_START`, `MIN_WINDOW`, `MAX_WINDOW` | `data_generator` |
| Letak stasiun | `STATIONS` | `data_generator`, lalu `peta` |
| Lama layanan, waktu tempuh, biaya | `SERVICE_TIME`, `TRAVEL_TIME_PER_KM`, `DISTANCE_COST`, `ENERGY_COST` | `evaluation` |
| Laju pengisian (kWh/menit), bawaan 0,5 | `CHARGING_RATE` | uji otomatis, lalu `evaluation` |
| Cadangan energi (kWh), bawaan 5 | `CHARGING_RESERVE_KWH` | uji otomatis, lalu `evaluation` |
| Batas stasiun per rute, bawaan 3 | `MAX_STATIONS_PER_ROUTE` | `evaluation` |
| Besar penalti | `CAPACITY_PENALTY`, `LATE_PENALTY`, `CUSTOMER_PENALTY`, `DEPOT_LATE_PENALTY`, `FAILED_ROUTE_PENALTY` | `fitness`, `solution` |
| Cara membagi pelanggan | `DECODER_MODE`: `"feasibility"` atau `"first_fit"` | `solution`, lalu pencarian |
| Repair aktif atau tidak | `REPAIR_ENABLED`; hanya berlaku pada `"feasibility"` | `solution`, lalu pencarian |
| Ukuran populasi, elit, tournament | `POPULATION_SIZE`, `ELITE_SIZE`, `TOURNAMENT_SIZE` | `genetic_algorithm` |
| Peluang crossover dan mutasi | `CROSSOVER_RATE`, `MUTATION_RATE` | `genetic_algorithm` |
| Banyak evaluasi GA, bawaan 20.000 | `MAX_EVALUATIONS` atau `--evaluations` | `genetic_algorithm` |
| Seed pencarian | `GA_SEED` atau `--seed` | `solution`, `random_search`, `genetic_algorithm` |
| Banyak evaluasi Random Search, bawaan 60 | `RANDOM_SEARCH_EVALUATIONS` atau `--evaluations` | `random_search` |
| Data mobil | `data/vehicles.csv` | `evaluation`, `solution` |

Nama dengan huruf besar berada di `src/config.py`.

- `CHARGING_RATE` dan `MAX_STATIONS_PER_ROUTE` tertulis **dua kali**. Ubah yang paling bawah, karena itu yang berlaku.
- Mengubah laju atau cadangan akan membuat uji stasiun gagal, karena angka harapannya memakai nilai bawaan.
- Pengaturan yang **belum berpengaruh**: `BATTERY_PENALTY` dan `N_VEHICLES`. Jumlah mobil mengikuti baris di `vehicles.csv`.
- Pada mode `"feasibility"`, hanya `CUSTOMER_PENALTY` yang memengaruhi pencarian, karena semua rute yang diterima sudah layak.

Waktu di `config.py` memakai menit sejak 00:00: jam × 60 + menit. Contoh 08:30 = 510.

## 6. Menyimulasikan rute sendiri

Ubah bagian `PROGRAM UTAMA` di `src/evaluation.py` (atau `src/fitness.py` untuk fitness), dengan indentasi yang sama seperti kode aslinya:

```python
    vehicle = instance.vehicles[0]      # indeks 0 = V1, indeks 4 = V5

    rute = [
        instance.customers[8],          # P9
        instance.customers[7],          # P8
        instance.customers[10],         # P11
        instance.customers[9],          # P10
    ]
```

Indeks dimulai dari 0, jadi **pelanggan nomor n ada di `customers[n - 1]`**. Depot dan stasiun tidak ditulis; program menambahkan depot di awal dan akhir, dan stasiun bila diperlukan. Rute kosong menimbulkan `ValueError`.

Hasil contoh itu: 26 km, muatan 16/30, energi 31,2 kWh, kembali 09:43, biaya 71,6, **FEASIBLE True**.

### Rumus

```text
jarak        = |x1 - x2| + |y1 - y2|                  (Manhattan)
waktu tempuh = jarak × 2 menit
mulai        = maks(tiba, a)
tunggu       = maks(0, a - tiba)
terlambat    = maks(0, mulai - b)
energi       = jarak × h
biaya        = jarak × 1 + energi × 0,5 + cv
```

Mobil berangkat pukul 08:00 dengan baterai penuh. Setiap layanan berlangsung 10 menit.

### Aturan pengisian di `charging.py`

1. **Perjalanan langsung aman** bila baterai cukup menuju tujuan dan sesudahnya masih cukup ke depot atau stasiun terdekat. Bila tujuannya depot, cukup sampai depot.
2. Bila tidak aman, stasiun dicari dari yang masih terjangkau.
3. Stasiun dengan tambahan jarak terkecil dipilih. Bila seri, yang waktu mengisinya terkecil.
4. Diisi sampai baterai = energi ke tujuan + energi keluar dari tujuan + cadangan 5 kWh, paling banyak `B`.
5. Waktu mengisi = energi diisi ÷ 0,5 kWh per menit.

Bila tidak ada stasiun terjangkau atau batas 3 stasiun tercapai, simulasi berhenti dan mengisi `alasan_gagal`.

### Membaca hasil

| Kunci pada hasil `simulate()` | Arti |
|---|---|
| `total_energi`, `total_charging` | Energi terpakai dan energi yang diisi, kWh |
| `jumlah_stasiun` | Banyaknya singgah di stasiun |
| `waktu_akhir` | Menit saat rute selesai atau berhenti |
| `kembali_depot` | `True` bila mobil sampai di depot |
| `kapasitas_aman` | `True` bila jumlah permintaan rute ≤ `Q` |
| `baterai_aman` | `True` bila rute tidak terhenti karena baterai |
| `time_window_aman` | `True` bila total keterlambatan 0 menit |
| `depot_aman` | `True` bila kembali paling lambat 14:00 |
| `pelanggan_terlayani` | Nomor pelanggan yang sudah dilayani |
| `semua_pelanggan_terlayani` | `True` bila semua dilayani dan mobil kembali ke depot |
| `pelanggan_unik` | `True` bila tidak ada pelanggan ganda |
| `total_waktu_charging` | Lama mengisi, menit |
| `feasible` | `True` bila semua pemeriksaan di atas `True` |
| `alasan_gagal` | Sebab rute berhenti; `None` bila selesai |

Rute yang terhenti ditampilkan dengan tanda `[TERHENTI]`.

`FEASIBLE: False` bukan berarti program gagal. Rutenya yang melanggar batas. Bila ada `Alasan gagal`, simulasi berhenti di tengah, sehingga jarak, biaya, dan keterlambatannya **belum lengkap** dan tidak boleh dibandingkan dengan rute yang selesai.

### Fitness satu rute

```text
fitness = biaya + penalti          (makin kecil makin baik)
```

| Penalti | Besar |
|---|---|
| Kelebihan muatan | 1.000 per unit |
| Terlambat ke pelanggan | 100 per menit |
| Terlambat ke depot | 100 per menit, hanya bila mobil kembali |
| Pelanggan tidak terlayani | 100.000 per pelanggan |
| Pelanggan ganda | 100.000 per kejadian |
| Rute terhenti sebelum depot | 100.000 |

Di keluaran program, fitness bernama `objective`.

### Menilai kromosom sendiri

Kromosom adalah urutan semua nomor pelanggan. Decoder membaca dari kiri:

- **`feasibility`** (bawaan): pelanggan ditambahkan di akhir rute mobil yang tetap layak dan tambahan biayanya terkecil. Yang tidak mendapat tempat dicoba oleh repair di semua posisi. Bila tetap tidak bisa, kena penalti 100.000.
- **`first_fit`**: pelanggan masuk ke mobil pertama yang muatannya cukup, walaupun terlambat atau kehabisan baterai.

Di `src/solution.py`, ganti pembuatan kromosom dengan solusi GA terbaik ini:

```python
    chromosome = Chromosome([
        17, 16, 13, 10, 3, 5, 1, 20, 4, 14,
        8, 7, 11, 19, 18, 9, 15, 2, 6, 12
    ])
```

Hasilnya fitness 370,30 dan layak pada mode bawaan. Fitness suatu kromosom **bergantung pada mode decoder**. Baris `Seed GA` tetap tercetak walaupun tidak dipakai. Bila ada pelanggan hilang atau ganda, muncul `ValueError`.

Untuk kromosom acak, seed yang sama selalu menghasilkan kromosom yang sama.

### Cara kerja GA

1. Buat dan nilai 60 kromosom acak.
2. Salin 2 individu terbaik (elit).
3. Pilih dua induk dengan tournament 2. Yang layak didahulukan, lalu fitness terkecil.
4. Crossover OX dengan peluang 0,9, menghasilkan dua anak.
5. Tukar dua pelanggan pada setiap anak dengan peluang 0,3.
6. Nilai anak. Ulangi dari nomor 3 sampai populasi 60, lalu generasi berikutnya sampai batas evaluasi.

### Membaca hasil Random Search dan GA

| Kolom CSV | Arti |
|---|---|
| `evaluasi` | Nomor kromosom |
| `generasi` | Generasi, hanya GA; 0 untuk populasi awal |
| `objective` | Fitness kromosom itu |
| `best_objective` | Fitness terbaik sampai saat itu |
| `best_feasible_objective` | Fitness layak terbaik, hanya GA; kosong bila belum ada |
| `feasible` | Layak atau tidak |
| `total_biaya`, `total_penalti` | Penyusun fitness |
| `jumlah_unassigned` | Pelanggan yang tidak mendapat mobil |

Fitness sekitar 100.000, 200.000, dan seterusnya berarti 1, 2, dan seterusnya pelanggan belum ditugaskan. Solusi layak pada data ini bernilai ratusan.

Berkas `_best.json` memuat pengaturan, kromosom, rute setiap mobil, dan jadwal lengkapnya. Waktu di dalamnya dalam menit.

Peta menampilkan solusi layak terbaik. Bila tidak ada yang layak, yang ditampilkan adalah fitness terbaik, dengan keterangan `Best Overall (Infeasible)`. Tanda X berarti rute terhenti di situ.

## 7. Angka untuk memeriksa hasil

Berlaku untuk `customers_seed_42_20261201_163217.csv` dengan pengaturan bawaan. Semua angka ini didapat dengan menjalankan program.

| Pemeriksaan | Nilai |
|---|---|
| Pelanggan / stasiun / mobil | 20 / 4 / 5 |
| Total permintaan / kapasitas | 85 / 100 |
| Jarak depot–P1 | 17 km |
| V1: Depot → P1 → Depot | 34 km; 40,8 kWh; kembali 10:18; biaya 84,4; layak |
| V1: P1, P4, S2, P6, S1, depot (bawaan) | 90 km; diisi 53 kWh; telat 221,8 menit; kembali 14:16; biaya 174; tidak layak |
| V1: P6, P1, S4, P4, S2, depot | 72 km; diisi 31,4 kWh; telat 75 menit; kembali 12:18; biaya 145,2; tidak layak |
| V1: Depot → P9 → P8 → P11 → P10 → Depot | 26 km; 31,2 kWh; kembali 09:43; biaya 71,6; layak |
| `src.fitness`, P1 → P4 → P6 (bawaan) | Biaya 174; penalti waktu 22.180; penalti depot 1.600; fitness 23.954 |
| `src.solution`, seed 0 (bawaan) | Biaya 485,40; penalti 200.000; fitness 200.485,40; P5 dan P13 belum ditugaskan |
| `src.random_search`, 60 evaluasi, seed 0 (bawaan) | Terbaik 454,60 pada evaluasi 20; 2 layak |
| `src.random_search`, 600 evaluasi, seed 0 | Terbaik 413,20; 10 layak |
| `src.random_search`, 20.000 evaluasi, seed 0 | Terbaik 396,20; 531 layak |
| `src.genetic_algorithm`, 600 evaluasi, seed 0 | Terbaik 414,10; 54 layak; 10 generasi |
| `src.genetic_algorithm`, 20.000 evaluasi, seed 0 (bawaan) | Terbaik 370,30; 2.368 layak; 344 generasi |
| `src.chromosome` | `[4, 2, 3, 5, 1, 6]`, `Valid: True` |
| Uji otomatis | 16 uji, `OK` |

Angka pencarian berlaku untuk `DECODER_MODE = "feasibility"` dan `REPAIR_ENABLED = True`. Dengan `first_fit`, Random Search 60 evaluasi seed 0 bernilai 90.818,80.

## 8. Bila terjadi masalah

| Pesan atau gejala | Penyebab | Perbaikan |
|---|---|---|
| `attempted relative import with no known parent package` | Berkas dijalankan langsung, misalnya lewat tombol Run | `python -m src.evaluation` dari `project_ga` |
| `No module named 'src'` | Terminal bukan di `project_ga` | `cd` ke `project_ga` |
| `No module named 'matplotlib'` | `.venv` belum aktif atau pustaka belum dipasang | Ulangi bagian 1 |
| `'dict' object has no attribute 'x'` | `evaluation.py` versi lama dipakai dengan `charging.py` versi baru | Pakai `evaluation.py` pukul 17:19 atau sesudahnya |
| `Kromosom tidak valid` | Pelanggan hilang, ganda, atau tidak ada di dataset | Tulis setiap nomor pelanggan tepat sekali |
| `Gunakan minimal satu pelanggan` / `Rute pelanggan tidak boleh kosong` | Rute kosong | Isi minimal satu pelanggan |
| `Dataset pelanggan belum dibuat` / `Dataset tidak ditemukan` / `CSV pelanggan tidak ditemukan` dan sejenisnya | Tidak ada CSV pelanggan di `data/` | Jalankan `data_generator` |
| `Jumlah pelanggan melebihi koordinat yang tersedia` | `N_CUSTOMERS` terlalu banyak untuk rentang koordinat | Kurangi pelanggan atau perlebar rentang |
| Hasil berubah tanpa mengubah kode | Dataset terbaru berbeda | Periksa nama dataset di keluaran |
| Peta rute berubah isinya | Program lain menimpa nama yang sama | Salin petanya, lalu jalankan ulang program yang diinginkan |
| `unexpected keyword argument 'nama_output'` | `peta_rute.py` versi sebelum 19:15 dipakai dengan `random_search.py` baru | Pakai `peta_rute.py` terbaru |
| `MAX_EVALUATIONS harus >= POPULATION_SIZE` | Evaluasi GA kurang dari ukuran populasi | Isi `--evaluations` 60 atau lebih |
| `Mode Decoder harus 'first_fit' atau 'feasibility'` | `DECODER_MODE` salah tulis | Perbaiki di `config.py` |
| `Jumlah evaluasi harus minimal 1` | `--evaluations` bernilai 0 atau negatif | Isi 1 atau lebih |
| Terminal berhenti setelah `Peta disimpan` | Jendela gambar masih terbuka | Tutup jendelanya |
