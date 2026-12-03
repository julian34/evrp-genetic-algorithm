
# =====================================================
# VISUALISASI PETA PELANGGAN MOBIL LISTRIK
# Sumber pelanggan: File CSV hasil CustomerGenerator
# =====================================================

# 1. IMPORT LIBRARY

import csv
import matplotlib.pyplot as plt

from pathlib import Path

# Mengambil konfigurasi
from . import config


# =====================================================
# 2. MENENTUKAN LOKASI FOLDER DATA
# =====================================================

# Mencari lokasi folder project_ga
folder_project = Path(__file__).resolve().parent.parent

# Lokasi folder dataset
folder_data = folder_project / "data"


# =====================================================
# 3. MENCARI DATASET CSV
# =====================================================

# Mencari file customers_seed_*.csv
daftar_file = list(
    folder_data.glob("customers_seed_*.csv")
)

# Memastikan dataset tersedia
if not daftar_file:

    raise FileNotFoundError(
        "Dataset CSV tidak ditemukan. "
        "Jalankan data_generator.py terlebih dahulu."
    )

# Memilih file terbaru berdasarkan waktu modifikasi
file_csv = max(
    daftar_file,
    key=lambda file: file.stat().st_mtime_ns
)

print("Dataset yang digunakan:", file_csv.name)


# =====================================================
# 4. MEMBACA DATA PELANGGAN
# =====================================================

# Menyiapkan list kosong
pelanggan_id = []
pelanggan_x = []
pelanggan_y = []
pelanggan_q = []
pelanggan_a = []
pelanggan_b = []

# Membuka file CSV
with open(
    file_csv,
    "r",
    encoding="utf-8",
    newline=""
) as file:

    reader = csv.DictReader(file)

    # Membaca setiap baris pelanggan
    for baris in reader:

        pelanggan_id.append(
            int(baris["id"])
        )

        pelanggan_x.append(
            int(baris["x"])
        )

        pelanggan_y.append(
            int(baris["y"])
        )

        pelanggan_q.append(
            int(baris["q"])
        )

        pelanggan_a.append(baris["a"])
        pelanggan_b.append(baris["b"])


# =====================================================
# 5. MENAMPILKAN INFORMASI DATASET
# =====================================================

print("=" * 45)
print("INFORMASI DATASET")
print("=" * 45)

print("Jumlah pelanggan :", len(pelanggan_id))
print("Total permintaan :", sum(pelanggan_q))
print("Jumlah stasiun   :", len(config.STATIONS))
print("=" * 45)


# =====================================================
# 6. MEMBUAT FIGURE
# =====================================================

plt.figure(figsize=(9, 9))


# =====================================================
# 7. MENGGAMBAR PELANGGAN
# =====================================================

plt.scatter(
    pelanggan_x,
    pelanggan_y,
    color="blue",
    marker="o",
    s=75,
    label="Pelanggan",
    zorder=3
)

# Menambahkan ID pelanggan
for i in range(len(pelanggan_id)):

    plt.annotate(
        str(pelanggan_id[i]),
        (
            pelanggan_x[i],
            pelanggan_y[i]
        ),
        xytext=(5, 5),
        textcoords="offset points",
        fontsize=9
    )


# =====================================================
# 8. MENGGAMBAR DEPOT
# =====================================================

plt.scatter(
    config.DEPOT_X,
    config.DEPOT_Y,
    color="orange",
    marker="*",
    s=300,
    label="Depot",
    zorder=5
)

plt.annotate(
    "Depot",
    (config.DEPOT_X, config.DEPOT_Y),
    xytext=(8, -15),
    textcoords="offset points",
    fontsize=10
)


# =====================================================
# 9. MENGGAMBAR STASIUN PENGISIAN
# =====================================================

for i, station in enumerate(config.STATIONS):

    x = station[0]
    y = station[1]

    plt.scatter(
        x,
        y,
        color="green",
        marker="s",
        s=120,
        label="Stasiun Pengisian" if i == 0 else None,
        zorder=4
    )

    plt.annotate(
        f"S{i + 1}",
        (x, y),
        xytext=(7, 5),
        textcoords="offset points",
        fontsize=10
    )


# =====================================================
# 10. PENGATURAN TAMPILAN
# =====================================================

plt.title(
    "Peta Distribusi Pelanggan Mobil Listrik\n"
    + file_csv.name,
    fontsize=12
)

plt.xlabel("Koordinat X")
plt.ylabel("Koordinat Y")

ax = plt.gca()

# Batas peta mengikuti rentang koordinat pelanggan di config
batas_min = config.MIN_COORD
batas_max = config.MAX_COORD

ax.set_xlim(batas_min - 1, batas_max + 1)
ax.set_ylim(batas_min - 1, batas_max + 1)

# Grid kotak per 1 satuan agar setiap titik (koordinat bulat)
# tepat berada di perpotongan garis grid
ax.set_xticks(range(batas_min, batas_max + 1, 2))
ax.set_yticks(range(batas_min, batas_max + 1, 2))
ax.set_xticks(range(batas_min - 1, batas_max + 2), minor=True)
ax.set_yticks(range(batas_min - 1, batas_max + 2), minor=True)

ax.grid(which="major", linestyle="-", alpha=0.45)
ax.grid(which="minor", linestyle="--", alpha=0.2)

# Garis sumbu melalui depot (0, 0)
ax.axhline(0, color="gray", linewidth=0.8, zorder=1)
ax.axvline(0, color="gray", linewidth=0.8, zorder=1)

# Menyamakan skala sumbu X dan Y sehingga sel grid berbentuk persegi
ax.set_aspect("equal", adjustable="box")

# Legenda di luar area peta agar tidak menutupi titik
ax.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.08),
    ncol=3,
    frameon=False
)

# Memberikan ruang agar label tidak terpotong
plt.tight_layout()


# =====================================================
# 11. MENYIMPAN GAMBAR
# =====================================================

folder_gambar = folder_project / "figures"

folder_gambar.mkdir(
    parents=True,
    exist_ok=True
)

nama_gambar = f"peta_{file_csv.stem}.png"

lokasi_gambar = folder_gambar / nama_gambar

plt.savefig(
    lokasi_gambar,
    dpi=300,
    bbox_inches="tight"
)

print("Peta disimpan:", lokasi_gambar)


# =====================================================
# 12. MENAMPILKAN PETA
# =====================================================

plt.show()
