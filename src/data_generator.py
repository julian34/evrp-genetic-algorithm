
# =====================================================
# GENERATOR DATA PELANGGAN
# Proyek: Rute Mobil Listrik - Genetic Algorithm
# =====================================================

# Mengambil library Python
import random
import csv

from pathlib import Path
from datetime import datetime

# Mengambil pengaturan dari config.py
from . import config


# =====================================================
# CLASS CUSTOMER GENERATOR
# =====================================================

class CustomerGenerator:

    # -------------------------------------------------
    # 1. KONSTRUKTOR
    # -------------------------------------------------

    def __init__(self, seed):

        # Menyimpan seed pada object
        self.seed = seed

        # Membuat generator angka acak
        self.rng = random.Random(seed)


    # -------------------------------------------------
    # 2. MENGUBAH MENIT MENJADI FORMAT JAM
    # -------------------------------------------------

    def format_waktu(self, menit):

        # Menghitung jam
        jam = menit // 60

        # Menghitung sisa menit
        sisa_menit = menit % 60

        # Mengembalikan format HH:MM
        return f"{jam:02d}:{sisa_menit:02d}"


    # -------------------------------------------------
    # 3. MEMBUAT DATA PELANGGAN
    # -------------------------------------------------

    def generate(self):

        # List kosong untuk menyimpan pelanggan
        data_pelanggan = []

        # Mengembalikan generator acak ke seed awal
        # supaya generate() konsisten saat dipanggil lagi
        self.rng = random.Random(self.seed)

        # Koordinat yang tidak boleh dipakai pelanggan
        koordinat_terpakai = {
            (config.DEPOT_X, config.DEPOT_Y)
        }

        # Memasukkan koordinat stasiun
        koordinat_terpakai.update(config.STATIONS)

        # Menghitung jumlah posisi yang tersedia
        jumlah_koordinat = (
            config.MAX_COORD - config.MIN_COORD + 1
        ) ** 2

        # Menghitung posisi terlarang yang berada
        # di dalam batas koordinat pelanggan
        posisi_terlarang = sum(
            1
            for x, y in koordinat_terpakai
            if config.MIN_COORD <= x <= config.MAX_COORD
            and config.MIN_COORD <= y <= config.MAX_COORD
        )

        # Memastikan jumlah posisi mencukupi
        if config.N_CUSTOMERS > (
            jumlah_koordinat - posisi_terlarang
        ):
            raise ValueError(
                "Jumlah pelanggan melebihi "
                "koordinat yang tersedia."
            )

        # Membuat pelanggan berdasarkan konfigurasi
        for i in range(1, config.N_CUSTOMERS + 1):

            # -----------------------------------------
            # A. MEMBUAT KOORDINAT UNIK
            # -----------------------------------------

            while True:

                x = self.rng.randint(
                    config.MIN_COORD,
                    config.MAX_COORD
                )

                y = self.rng.randint(
                    config.MIN_COORD,
                    config.MAX_COORD
                )

                # Periksa apakah koordinat belum dipakai
                if (x, y) not in koordinat_terpakai:

                    # Tandai koordinat sudah digunakan
                    koordinat_terpakai.add((x, y))

                    # Hentikan pencarian koordinat
                    break

            # -----------------------------------------
            # B. MEMBUAT PERMINTAAN BARANG
            # -----------------------------------------

            q = self.rng.randint(
                config.MIN_DEMAND,
                config.MAX_DEMAND
            )

            # -----------------------------------------
            # C. MEMBUAT TIME WINDOW
            # -----------------------------------------

            # Waktu paling awal pelanggan
            a = self.rng.randint(
                config.EARLIEST_START,
                config.LATEST_START
            )

            # Durasi jendela waktu
            durasi = self.rng.randint(
                config.MIN_WINDOW,
                config.MAX_WINDOW
            )

            # Waktu paling akhir pelanggan
            b = a + durasi

            # -----------------------------------------
            # D. MENYUSUN DATA PELANGGAN
            # -----------------------------------------

            pelanggan = {
                "id": i,
                "x": x,
                "y": y,
                "q": q,
                "a": self.format_waktu(a),
                "b": self.format_waktu(b)
            }

            # Memasukkan data ke list pelanggan
            data_pelanggan.append(pelanggan)

        # Mengembalikan seluruh data pelanggan
        return data_pelanggan


    # -------------------------------------------------
    # 4. MENYIMPAN DATA KE FILE CSV
    # -------------------------------------------------

    def save_csv(self, data):

        # Mengambil tanggal dan waktu komputer
        sekarang = datetime.now()

        # Format tanggal: YYYYMMDD
        tanggal = sekarang.strftime("%Y%m%d")

        # Format waktu: HHMMSS
        waktu = sekarang.strftime("%H%M%S")

        # Membuat nama file otomatis
        nama_file = (
            f"customers_seed_{self.seed}_"
            f"{tanggal}_{waktu}.csv"
        )

        # Menentukan folder penyimpanan
        # Berdasarkan lokasi file Python
        folder_project = Path(__file__).resolve().parent.parent
        folder_data = folder_project / "data"

        # Membuat folder jika belum tersedia
        folder_data.mkdir(
            parents=True,
            exist_ok=True
        )

        # Menggabungkan folder dengan nama file
        lokasi_file = folder_data / nama_file

        # Menulis file CSV
        # Mode x mencegah file lama tertimpa
        with open(
            lokasi_file,
            "x",
            newline="",
            encoding="utf-8"
        ) as file:

            # Menentukan nama kolom
            kolom = [
                "id",
                "x",
                "y",
                "q",
                "a",
                "b"
            ]

            # Membuat penulis CSV
            writer = csv.DictWriter(
                file,
                fieldnames=kolom
            )

            # Menulis header
            writer.writeheader()

            # Menulis data pelanggan
            writer.writerows(data)

        # Mengembalikan lokasi file
        return lokasi_file


# =====================================================
# PROGRAM UTAMA
# =====================================================

if __name__ == "__main__":

    # 1. Membuat object generator
    generator = CustomerGenerator(
        seed=config.DATA_SEED
    )

    # 2. Membuat data pelanggan
    pelanggan = generator.generate()

    # 3. Menyimpan data ke CSV
    lokasi_file = generator.save_csv(pelanggan)

    # 4. Menghitung total permintaan
    total_permintaan = sum(
        p["q"] for p in pelanggan
    )

    # 5. Menampilkan hasil
    print("=" * 50)
    print("GENERATOR DATA PELANGGAN")
    print("=" * 50)

    print("Seed              :", generator.seed)
    print("Jumlah pelanggan  :", len(pelanggan))
    print("Total permintaan  :", total_permintaan)
    print("Lokasi file       :", lokasi_file)

    print("=" * 50)
    print("DATA PELANGGAN BERHASIL DISIMPAN")
