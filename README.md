# Rute Mobil Listrik dengan Genetic Algorithm (HF-EVRPTW-PC)

Proyek UAS mata kuliah **Teknik Analisis Optimasi (TAO)**. Program Python berbasis OOP ini mencari rute pengiriman terbaik untuk armada mobil listrik dengan **Genetic Algorithm (GA)**, lalu membandingkannya dengan **Random Search (RS)** sebagai baseline.

Masalah yang dimodelkan adalah **Heterogeneous Fleet Electric Vehicle Routing Problem with Time Windows and Partial Charging**:

| Singkatan | Arti dalam proyek ini |
|---|---|
| **HF** (Heterogeneous Fleet) | 5 kendaraan dengan kapasitas, baterai, konsumsi energi, dan biaya yang berbeda |
| **EV** (Electric Vehicle) | Energi baterai berkurang sesuai jarak; baterai tidak boleh turun di bawah 20% |
| **TW** (Time Windows) | Setiap pelanggan hanya boleh dilayani dalam rentang jam tertentu |
| **PC** (Partial Charging) | Kendaraan boleh mampir ke stasiun dan mengisi baterai **sebagian**, secukupnya untuk sisa rute |

Tujuannya adalah **meminimalkan total biaya operasional (Rupiah)**: biaya jarak, energi, kendaraan, dan sopir. Solusi juga harus melayani semua pelanggan tepat satu kali tanpa melanggar kapasitas, baterai, jendela waktu, atau jam tutup depot.

![Peta depot, pelanggan, dan stasiun](figures/peta_customers_seed_42_20261201_222918.png)

## Data

| Komponen | Isi |
|---|---|
| Pelanggan | 20 pelanggan, koordinat acak −10 s/d 10, permintaan 2–7 unit, dibuat dengan seed 42 |
| Depot | Titik (0, 0), buka 08:00–14:00 |
| Stasiun pengisian | (4, 4), (−4, −3), (−7, 8), (4, −6) |
| Jarak | Manhattan; waktu tempuh 2 menit/km, pelayanan 10 menit/pelanggan |

Kendaraan ([data/vehicles.csv](data/vehicles.csv)):

| Kendaraan | Kapasitas (Q) | Baterai (B) | Konsumsi (h) | Biaya kendaraan (Rp) |
|---|---:|---:|---:|---:|
| V1 | 30 | 60 kWh | 1,2 kWh/km | 210.000 |
| V2 | 25 | 50 kWh | 1,1 kWh/km | 175.000 |
| V3 | 20 | 45 kWh | 1,0 kWh/km | 140.000 |
| V4 | 15 | 40 kWh | 0,9 kWh/km | 105.000 |
| V5 | 10 | 35 kWh | 0,8 kWh/km | 70.000 |

## Cara kerja

Setiap solusi disimpan sebagai **kromosom**, yaitu urutan (permutasi) ID pelanggan. Kromosom dievaluasi melalui tahapan berikut:

```mermaid
flowchart LR
    K["Kromosom<br/>(urutan pelanggan)"] --> D["Decoder<br/>bagi pelanggan ke kendaraan"]
    D --> R["Insertion Repair<br/>masukkan pelanggan yang tertinggal"]
    R --> S["Simulasi rute<br/>waktu, baterai, charging"]
    S --> F["Fitness<br/>biaya + penalti"]
```

1. **Decoder** (`feasibility`) membagi pelanggan ke kendaraan dengan memeriksa simulasi rute, bukan hanya kapasitas.
2. **Insertion Repair** memasukkan pelanggan yang belum terlayani ke posisi feasible dengan tambahan biaya terkecil.
3. **Simulasi rute** menghitung waktu tiba, waktu tunggu, keterlambatan, dan sisa baterai. Jika perlu, kendaraan mampir ke stasiun dan mengisi baterai sebagian (*look-ahead partial charging*), paling banyak 3 kali per rute.
4. **Fitness** = total biaya + penalti pelanggaran. Nilai **lebih kecil lebih baik**. Solusi disebut *feasible* bila penaltinya nol.

Parameter GA (lihat [src/config.py](src/config.py)):

| Parameter | Nilai |
|---|---|
| Ukuran populasi | 60 |
| Seleksi | Tournament (ukuran 2) |
| Crossover | Order Crossover (OX), peluang 0,9 |
| Mutasi | Swap Mutation, peluang 0,3 |
| Elitisme | 2 individu terbaik |
| Batas evaluasi | 20.000 |

Random Search memakai evaluator yang sama dan jumlah evaluasi yang sama, sehingga perbandingannya adil.

### Mengapa perlu metode pencarian? (ruang solusi 20!)

Satu kromosom berisi urutan 20 pelanggan tanpa pengulangan, misalnya:

```text
C16 → C7 → C1 → C4 → ... → C20
```

Pelanggan pertama dapat dipilih dengan 20 cara. Setelah itu, pelanggan kedua memiliki 19 pilihan, pelanggan ketiga 18 pilihan, dan seterusnya. Jumlah urutan yang mungkin adalah:

$$
20! = 20 \times 19 \times 18 \times \cdots \times 1 = 2.432.902.008.176.640.000
$$

Angka ini adalah jumlah kemungkinan **urutan pelanggan**, bukan jumlah rute yang pasti layak. Setiap urutan masih harus diproses oleh decoder untuk membagi pelanggan ke kendaraan, lalu diperiksa terhadap kapasitas, jendela waktu layanan, jam tutup depot, dan batas baterai 20%. Karena itu, sebagian urutan menghasilkan solusi yang tidak *feasible*.

Dalam eksperimen ini, setiap metode melakukan 20.000 evaluasi per seed, hanya sekitar 8 × 10⁻¹⁵ dari seluruh kemungkinan urutan. Random Search mencoba urutan secara acak, sedangkan GA memakai seleksi, crossover, dan mutasi untuk mengarahkan pencarian ke urutan yang menghasilkan solusi lebih baik. Karena tidak semua kemungkinan diperiksa, solusi terbaik yang ditemukan **belum dapat dipastikan sebagai optimum global**.

## Hasil

Eksperimen dijalankan dengan **10 seed (0–9) × 20.000 evaluasi** untuk tiap algoritma. Pembahasan lengkap ada di [laporan/Revisi.pdf](laporan/Revisi.pdf).

| Statistik (biaya terbaik, Rp) | Random Search | Genetic Algorithm |
|---|---:|---:|
| Rata-rata | 3.646.600 | **3.554.690** |
| Median | 3.650.450 | **3.531.800** |
| Terbaik (minimum) | 3.554.900 | **3.495.400** |
| Terburuk (maksimum) | **3.692.100** | 3.706.800 |
| Simpangan baku | **41.816** | 64.603 |
| Run yang menemukan solusi feasible | 10/10 | 10/10 |

- GA lebih murah daripada RS pada **9 dari 10 seed**. Rata-rata biayanya sekitar **2,5% lebih rendah**.
- GA menemukan jauh lebih banyak evaluasi feasible: 636–2.158 per run, sedangkan RS hanya 43–64.
- Pada seed 9, RS lebih baik. Hasil GA juga lebih bervariasi antar-seed.

Solusi terbaik (GA, seed 0, biaya **Rp3.495.400**, feasible, tanpa kunjungan ke stasiun):

| Kendaraan | Urutan pelanggan | Muatan |
|---|---|---:|
| V1 | 17 → 3 → 5 → 1 → 7 → 16 | 25/30 |
| V2 | 9 → 14 → 4 → 15 → 12 | 21/25 |
| V3 | 10 → 8 → 11 → 2 | 17/20 |
| V4 | 6 → 13 → 20 | 13/15 |
| V5 | 19 → 18 | 9/10 |

## Menjalankan program

Butuh **Python 3.13**. Pustaka luar yang dipakai program hanya `matplotlib`; `numpy`, `pandas`, `scipy`, dan `ipykernel` dipakai untuk analisis dan notebook.

```bash
pip install -r requirements.txt
```

Semua perintah dijalankan **dari folder proyek** dengan bentuk `python -m src.<modul>`. Jangan jalankan `python src/xxx.py`, karena cara itu memunculkan error *relative import*.

```bash
# Membuat data pelanggan baru (opsional, CSV sudah tersedia)
python -m src.data_generator

# Menggambar peta depot, pelanggan, dan stasiun
python -m src.peta

# Menjalankan GA (20.000 evaluasi memakan beberapa menit)
python -m src.genetic_algorithm --evaluations 20000 --seed 0 --log-every 2000

# Menjalankan Random Search dengan anggaran yang sama
python -m src.random_search --evaluations 20000 --seed 0

# Uji otomatis
python -m unittest discover -s tests -v
```

| Opsi | Arti |
|---|---|
| `--evaluations N` | Jumlah evaluasi (GA minimal 60) |
| `--seed N` | Seed pencarian |
| `--dataset nama.csv` | Memakai dataset tertentu di `data/` (bawaan: CSV pelanggan terbaru) |
| `--log-every N` | Menampilkan kemajuan GA setiap N evaluasi |

Hasil disimpan otomatis: CSV riwayat dan JSON solusi terbaik di `results/`, grafik konvergensi dan peta rute di `figures/`. Untuk mencoba tanpa terminal, buka [notebooks/jalankan_ga.ipynb](notebooks/jalankan_ga.ipynb).

Daftar perintah lengkap ada di [DAFTAR_PERINTAH.md](DAFTAR_PERINTAH.md), panduan rinci di [PANDUAN_PENGGUNAAN.md](PANDUAN_PENGGUNAAN.md).

## Struktur folder

```
project_ga/
├── src/                  Kode program
│   ├── config.py           Semua parameter (data, GA, biaya, penalti, stasiun)
│   ├── model.py            Node, Depot, Customer, Station, Vehicle, Instance
│   ├── data_generator.py   Pembuat data pelanggan acak
│   ├── charging.py         Aturan partial charging
│   ├── evaluation.py       Simulasi satu rute (waktu, baterai, charging)
│   ├── cost.py             Perhitungan biaya Rupiah
│   ├── fitness.py          Biaya + penalti satu rute
│   ├── chromosome.py       Representasi kromosom
│   ├── decoder.py          Kromosom → rute per kendaraan
│   ├── repair.py           Insertion Repair
│   ├── solution.py         Evaluasi satu solusi lengkap
│   ├── ga_operators.py     Tournament selection, OX crossover, swap mutation
│   ├── genetic_algorithm.py
│   ├── random_search.py
│   ├── peta.py             Peta data
│   └── peta_rute.py        Peta rute hasil optimasi
├── tests/                Uji unit (charging, decoder, fitness, operator GA, repair)
├── data/                 vehicles.csv; data pelanggan dibuat dengan src.data_generator
├── results/              CSV dan JSON hasil run (tidak di-upload)
├── figures/              Peta data; grafik hasil run tidak di-upload
├── notebooks/            Notebook untuk menjalankan GA
└── laporan/              Laporan akhir (Revisi.tex, Revisi.pdf)
```

## Dokumen pendukung

| Berkas | Isi |
|---|---|
| [laporan/Revisi.pdf](laporan/Revisi.pdf) | Laporan UAS |
| [TAHAPAN.md](TAHAPAN.md) | Tahapan pengerjaan proyek |
