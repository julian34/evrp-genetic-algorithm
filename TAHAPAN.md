# Tahapan Pengerjaan: Rute Mobil Listrik

Catatan kemajuan per 1 Desember 2026, kode terakhir diubah pukul 19:15. Cara menjalankan program ada di [PANDUAN_PENGGUNAAN.md](PANDUAN_PENGGUNAAN.md), rancangan kelas di [Persiapan dan OOP.md](<Persiapan dan OOP.md>), dan langkah algoritma di [Pseudocode GA - HF-EVRPTW-PC.md](<../Pseudocode GA - HF-EVRPTW-PC.md>), disingkat **Alg. 1–20**.

Sumber: isi folder `project_ga` dan percakapan ChatGPT "Langkah Pengerjaan OOP". Percakapan yang dibagikan hanya memuat Pelajaran 7–8. Tahap lain disusun dari berkasnya, dan nomor tahap bukan nomor pelajaran.

## 1. Posisi sekarang

**Genetic Algorithm sudah berjalan dan selalu menemukan solusi layak pada 10 seed yang diuji. Tahap berikutnya: eksperimen yang rapi (tahap 15) dan perbaikan di bagian 4.**

| Tahap | Dikerjakan | Berkas | Status |
|---|---|---|---|
| 1 | Konfigurasi | `config.py` | Selesai; ada dua nama tertulis ganda |
| 2 | Generator pelanggan | `data_generator.py` | Selesai |
| 3 | Peta pelanggan | `peta.py` | Selesai |
| 4 | Diagram kelas dan data mobil | `struktur_class.drawio`, `vehicles.csv` | Selesai; diagram belum memuat kelas baru |
| 5 | Model OOP | `model.py` | Selesai |
| 6–7 | Simulasi satu dan banyak pelanggan | `evaluation.py` | Selesai |
| 8 | Stasiun dan pengisian parsial | `charging.py`, `evaluation.py` | Berjalan; berbeda dari rancangan |
| 9 | Pemilihan posisi stasiun terbaik (Alg. 4) | `charging.py` | Belum |
| 10a | Fitness dan penalti satu rute | `fitness.py` | Selesai; penalti kWh belum ada |
| 10b | Kromosom | `chromosome.py` | Selesai; urutan pelanggan |
| 10c | Decoder | `decoder.py` | Selesai; `first_fit` dan `feasibility` |
| 10d | Fitness seluruh solusi | `solution.py` | Selesai; belum ada cache |
| 11 | Random Search | `random_search.py` | Selesai; menjadi pembanding GA |
| 12a | Repair | `repair.py` | Selesai; *best feasible insertion* |
| 12b | Seleksi, crossover, mutasi | `ga_operators.py` | Selesai; tournament, OX, tukar |
| 13 | Genetic Algorithm | `genetic_algorithm.py` | Selesai |
| 14 | Grafik dan peta | `peta_rute.py`, `genetic_algorithm.py` | Sebagian; nama peta GA salah, jadwal belum |
| 15 | Eksperimen dan statistik | – | **Berikutnya**; 10 seed baru dijalankan manual |
| – | Uji otomatis | `tests/` | 16 uji, semuanya lulus; GA dan Random Search belum diuji |

```mermaid
flowchart LR
    A["1-5 Data dan model"] --> C["6-7 Simulasi"] --> D["8-9 Baterai"]
    D --> E["10 Fitness"] --> F["11 Random Search"] --> G["12-13 GA"] --> H["14 Gambar"] --> I["15 Eksperimen"]
    style A fill:#d5f0d5,color:#111
    style C fill:#d5f0d5,color:#111
    style D fill:#fff0b3,color:#111
    style E fill:#d5f0d5,color:#111
    style F fill:#d5f0d5,color:#111
    style G fill:#d5f0d5,color:#111
    style H fill:#fff0b3,color:#111
    style I fill:#cfe3ff,color:#111
```

Hijau selesai, kuning berjalan tetapi belum lengkap, biru berikutnya.

## 2. Yang sudah dibuat

**Tahap 1–7, data dan simulasi.** Seed 42 menghasilkan 20 pelanggan yang selalu sama: permintaan 85, kapasitas 100. Simulasi memperbarui posisi, waktu, dan baterai setiap kunjungan.

**Tahap 8, pengisian parsial.** Setelah melayani pelanggan, mobil harus masih dapat mencapai depot atau stasiun (*look ahead*). Stasiun dengan tambahan jarak terkecil dipilih, dengan cadangan 5 kWh.

**Tahap 10, kromosom sampai fitness.** Kromosom adalah urutan 20 pelanggan. Decoder mempunyai dua cara:

| `DECODER_MODE` | Cara kerja |
|---|---|
| `first_fit` | Mobil pertama yang muatannya cukup |
| `feasibility` (bawaan) | Mencoba menambah pelanggan di **akhir** rute setiap mobil; hanya rute layak yang diterima, dipilih tambahan biaya terkecil |

**Tahap 11, Random Search.** Menilai kromosom acak dan menyimpan yang terbaik. Pada seed yang sama, 60 kromosom pertamanya sama dengan populasi awal GA, sehingga perbandingan berpasangan.

**Tahap 12a, repair.** Pelanggan yang belum ditugaskan dicoba di **semua posisi** semua mobil; dipilih posisi layak dengan tambahan biaya terkecil. Repair tidak mengubah kromosom dan hanya berjalan pada mode `feasibility`.

**Tahap 12b–13, GA.** Populasi 60, elit 2, tournament 2, OX peluang 0,9, tukar peluang 0,3 per anak, 20.000 evaluasi. Solusi layak selalu didahulukan, lalu fitness terkecil. Riwayat CSV, solusi JSON, grafik, dan peta disimpan.

Karena mode `feasibility` hanya menerima rute layak, satu-satunya penalti yang muncul adalah **100.000 per pelanggan yang belum ditugaskan**.

| Pukul, 1 Desember | Perubahan |
|---|---|
| 17:09–17:19 | Pengisian baterai sampai *look ahead* |
| 17:41–17:53 | Fitness, kromosom, decoder `first_fit`, dan solusi lengkap |
| 18:02–18:14 | Peta rute dan Random Search |
| 18:35 | Decoder `feasibility` |
| 18:43 | `repair.py` |
| 18:49–18:50 | `ga_operators.py`, `genetic_algorithm.py`, dan ujinya |
| 19:10–19:15 | `--seed` dan nama peta sendiri untuk Random Search |
| 19:16–19:17 | GA 600 evaluasi untuk seed 0–9 |

### Gambar di `figures/Evaluasi 1/`

| Gambar | Isi | Cocok dengan program? |
|---|---|---|
| `1.png` | P1 → P4 → P6 tanpa pengisian | Ya |
| `2.png` | P1 → P4 → S1 → P6 | **Tidak; jangan dipakai** |
| `3.png`, `4.png` | P1 → P4 → S2 → P6 → S1 | Ya |
| `5.png` | Rute `3.png` dengan fitness 23.954 | Ya |
| `6.png` | Solusi seed 0, `first_fit` | Angka ya; subjudul menyebut GA padahal kromosom acak |
| `6a_Rute.png` | Peta rute `6.png` | Ya |
| `7.png` | Random Search 60 evaluasi, `first_fit` | Tabel ya; **peta dan grafik tidak** |
| `8.png` | `first_fit` dan `feasibility` | Tabel ya; **grafik tidak** |

- `2.png`: jarak P4–S1 tertulis 10 km padahal 26 km; baterai awal 56 padahal 60 kWh.
- `7.png`: petanya adalah peta solusi 422.050,90 (`6a_Rute.png`), bukan solusi 90.818,80. Legenda menulis V1 7 pelanggan padahal 6.
- `7.png` dan `8.png`: garis *best-so-far* mulai sekitar 200.000 dan langsung sekitar 100.000. Yang benar 422.050,90 → 236.467,80 (evaluasi 2) → 161.734,60 (6) → 90.818,80 (9). Pakai grafik dari program.
- Letak titik ilustrasi rute `1.png`–`5.png` tidak mengikuti koordinat data.

## 3. Hasil

Semua memakai data seed 42. **Fitness makin kecil makin baik.**

### 3.1 Pengaruh decoder dan repair

Random Search 60 evaluasi, seed 0, kromosom yang sama:

| Decoder | Repair | Fitness terbaik | Layak |
|---|---|---|---|
| `first_fit` | – | 90.818,80 | 0 dari 60 |
| `feasibility` | Tidak | 100.493,30 | 0 dari 60 |
| `feasibility` | Ya | **454,60** | 2 dari 60 |

Perbaikan terbesar datang dari decoder dan repair, bukan dari GA.

### 3.2 GA dan Random Search, 600 evaluasi

Dari berkas di `results/`, seed 0–9:

| Seed | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| GA | 414,1 | 437,4 | 421,5 | 416,2 | 445,4 | 419,6 | 421,8 | 428,4 | 439,0 | 441,5 |
| Random Search | 413,2 | 434,3 | 421,5 | 439,1 | 447,1 | 427,9 | 422,1 | 442,4 | 441,6 | 407,0 |

| | Median | Rata-rata |
|---|---|---|
| GA | 425,1 | 428,5 |
| Random Search | 431,1 | 429,6 |

GA menang 6, seri 1, kalah 3. Uji Wilcoxon berpasangan p = 0,50. **Pada 600 evaluasi belum ada bukti GA lebih baik**: 600 evaluasi hanya sekitar 10 generasi.

### 3.3 GA dan Random Search, 20.000 evaluasi

Seed 0 ada di `results/`. Seed 1–9 dijalankan pada salinan proyek, jadi **berkasnya belum ada di `results/`**.

| Seed | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| GA | 370,3 | 387,9 | 384,1 | 375,3 | 372,9 | 387,4 | 383,8 | 398,3 | 372,9 | 397,3 |
| Random Search | 396,2 | 406,2 | 403,8 | 413,7 | 407,8 | 387,6 | 393,1 | 401,8 | 399,0 | 407,0 |

| | Median | Rata-rata | Terbaik |
|---|---|---|---|
| GA | 383,95 | 383,0 | 370,3 |
| Random Search | 402,8 | 401,6 | 387,6 |

**GA menang pada semua 10 seed** (Wilcoxon p = 0,002). Semua hasil layak. Ini angka yang sebaiknya dipakai di laporan, bukan yang 600.

### 3.4 Solusi GA terbaik, seed 0, 20.000 evaluasi

| Mobil | Rute | Muatan | Jarak | Biaya |
|---|---|---|---|---|
| V1 | 9-8-11-19-18-2 | 24/30 | 46 km | 103,6 |
| V2 | 12-3-5-1-7 | 22/25 | 40 km | 87,0 |
| V3 | 10-4-14-15 | 17/20 | 40 km | 80,0 |
| V4 | 6-13-20 | 13/15 | 38 km | 70,1 |
| V5 | 17-16 | 9/10 | 14 km | 29,6 |
| **Jumlah** | | 85/100 | 178 km | **370,3** |

Ditemukan pada evaluasi 17.849 dari 20.000, jadi GA masih membaik menjelang akhir. Tidak ada mobil yang mengisi baterai.

### 3.5 Masih ada solusi lebih baik

Pencarian lokal dengan skrip sementara menemukan solusi **350,1**, dinilai dengan `fitness.py` dan layak. Solusi GA terbaik 5,8% di atasnya. 350,1 belum tentu optimum.

| Mobil | Rute |
|---|---|
| V1 | 9-8-19-18-11-10-2 |
| V2 | 17-3-5-1-7-16 |
| V3 | 4-14-15-12 |
| V4 | 13-6-20 |
| V5 | tidak dipakai |

### 3.6 Simulasi satu rute, mobil V1

| Rute | Jarak | Diisi | Telat | Kembali | Fitness | Layak |
|---|---|---|---|---|---|---|
| P1 | 34 km | 0 | 0 | 10:18 | 84,4 | Ya |
| P9 → P8 → P11 → P10 | 26 km | 0 | 0 | 09:43 | 71,6 | Ya |
| P1 → P4 → P6 | 90 km | 53 kWh | 221,8 menit | 14:16 | 23.954 | Tidak |
| P6 → P1 → P4 | 72 km | 31,4 kWh | 75 menit | 12:18 | 7.645,2 | Tidak |

## 4. Yang perlu diperbaiki atau diputuskan

### 4.1 Perlu diperbaiki

| No. | Masalah | Akibat | Saran |
|---|---|---|---|
| 1 | GA memanggil `gambar_peta()` tanpa `nama_output` | Semua peta GA bernama `rute_..._ga_seed_0.png` dan **saling menimpa**. Peta yang ada sekarang adalah **seed 9** (441,50), bukan seed 0 | Tambahkan `nama_output=f"{run_name}_peta.png"`, seperti di `random_search.py` |
| 2 | Hasil ganda di `results/` | Berkas identik dapat terhitung dua kali dalam statistik | Simpan satu untuk setiap metode, seed, dan anggaran |
| 3 | CSV Random Search tidak mencatat decoder | Berkas sebelum 18:44 memakai decoder lama; tidak boleh dicampur | Catat `decoder_mode` dan `repair_enabled`, seperti JSON GA |
| 4 | Tidak ada pencegah kembar | Dari 20.000 evaluasi seed 0 hanya 5.480 nilai fitness berbeda | Alg. 1 baris 35–37: mutasi ulang paling banyak 5 kali bila anak kembar |
| 5 | Tidak ada cache | 20.000 evaluasi berlangsung beberapa menit | Simpan hasil simulasi per mobil dan rute |
| 6 | `CHARGING_RATE` dan `MAX_STATIONS_PER_ROUTE` ditulis dua kali | Yang terakhir yang berlaku | Hapus salah satu |
| 7 | Grafik memuat fitness di atas 100.000 | Perbaikan pada nilai ratusan tidak terlihat | Gambar mulai dari solusi layak pertama, atau skala log |

Berkas Random Search menurut waktu: 18:11–18:37:00 `first_fit`; 18:37:30 `feasibility` tanpa repair; 18:44 dan sesudahnya `feasibility` dengan repair.

### 4.2 Perlu diputuskan

| No. | Hal | Kode sekarang | Rancangan |
|---|---|---|---|
| A | Bentuk kromosom dan crossover | Urutan pelanggan, hanya OX | Segmen per mobil; SX, TPX, BRX, BRX-P, OX |
| B | Mutasi | Tukar saja | Enam jenis, G1–G6 |
| C | Penanganan pelanggaran | Decoder menolak rute tak layak | Pelanggaran dibiarkan dan diberi penalti |
| D | Peran Random Search | Pembanding GA | Hanya populasi awal |
| E | Biaya listrik | 0,5 × energi **terpakai** | 0,5 × energi yang **diisi** |
| F | Data pelanggan | Seed 42, permintaan 85 | Tabel tetap, permintaan 83 |
| G | Cadangan pengisian | 5 kWh | Tidak ada |
| H | Urutan individu | Layak dulu, lalu fitness | Fitness saja |
| I | Anak per crossover | Dua | Satu |

- **A dan B menentukan isi laporan.** Perbandingan enam metode pada slide 9 tidak dapat dibuat dengan bentuk sekarang. Bila tetap memakai OX, pembandingnya Random Search dan variasi parameter.
- **A, C, E, F, dan G membuat angka acuan lama tidak berlaku**: F = 235,4, optimum 231, dan gap setiap metode adalah untuk rancangan lama. Jangan dicampur dengan 370,3.
- Decoder menambah pelanggan hanya di akhir rute. Repair mencoba semua posisi, tetapi hanya untuk pelanggan yang tersisa.

### 4.3 Baterai, sisa dari tahap 8–9

- Pengisian belum melihat seluruh sisa rute (Alg. 6), dan stasiun belum dicoba di semua posisi (Alg. 4).
- Kekurangan kWh tidak dicatat; `BATTERY_PENALTY` belum dipakai.
- Pada solusi terbaik tidak ada mobil yang mengisi. Data sekarang **kurang menguji pengisian parsial**; instance baterai kecil (`B' = 0,65 × B`) dari rancangan dapat dipakai untuk itu.
- Dengan P1 dari tabel rancangan, penalti cocok (1.800) dan biaya hanya berbeda karena nomor E (348,3 dan 264).

## 5. Tahap berikutnya

### Segera

- [ ] Perbaiki nama peta GA (nomor 1), lalu jalankan ulang seed 0 agar petanya benar
- [ ] Bersihkan hasil ganda di `results/` dan `figures/` (nomor 2)
- [ ] Putuskan A–G

### Uji yang masih kurang

- [ ] `GeneticAlgorithm`: seed sama memberi hasil sama, fitness terbaik tidak memburuk, evaluasi tidak melebihi batas
- [ ] GA seed 0, 600 evaluasi = 414,10
- [ ] Random Search seed 0, 60 evaluasi = 454,60
- [ ] `RouteSimulator`: rute bagian 3.6
- [ ] Penalti kapasitas, depot, ganda, tidak terlayani, dan rute terhenti
- [ ] Kapasitas pada kedua mode decoder; uji kapasitas sebelumnya hilang saat `test_decoder.py` diganti

### Tahap 14: gambar

- [x] Peta rute dan grafik untuk Random Search dan GA
- [ ] Perbaiki grafik (nomor 7)
- [ ] Jadwal setiap mobil
- [ ] Kotak sebaran GA dan Random Search

### Tahap 15: eksperimen (Alg. 18–19)

- [ ] Skrip yang menjalankan semua seed dan menyimpan satu tabel ringkasan
- [ ] 20.000 evaluasi, minimal 30 seed untuk setiap metode
- [ ] Uji Wilcoxon berpasangan menurut seed
- [ ] Pengaruh parameter: peluang mutasi, ukuran tournament, tanpa crossover
- [ ] Instance TW sempit, baterai kecil, dan muatan ketat

## 6. Aturan lanjut tahap

1. Program berjalan tanpa error.
2. Titik uji cocok, atau sudah dihitung dengan tangan.
3. Ujinya ditulis di `tests/`.
4. Status pada tabel bagian 1 diperbarui.
