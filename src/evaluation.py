
# ============================================================
# ROUTE SIMULATOR - MULTI CUSTOMER + PARTIAL CHARGING
# Proyek: HF-EVRPTW-PC menggunakan Genetic Algorithm
# ============================================================

from pathlib import Path

from . import config
from .model import Instance
from .charging import ChargingPolicy
from .cost import CostCalculator

# ============================================================
# CLASS ROUTE SIMULATOR
# ============================================================

class RouteSimulator:

    # --------------------------------------------------------
    # 1. KONSTRUKTOR
    # --------------------------------------------------------

    def __init__(self, instance):

        self.instance = instance

        # Object untuk mengatur charging
        self.charging = ChargingPolicy(instance)
        self.cost_calculator = CostCalculator()

    # --------------------------------------------------------
    # 2. KONVERSI WAKTU
    # --------------------------------------------------------

    def waktu_ke_menit(self, teks_waktu):

        jam, menit = teks_waktu.split(":")

        return int(jam) * 60 + int(menit)

    def menit_ke_waktu(self, total_menit):

        # Menggunakan pembulatan menit untuk tampilan
        total_menit = round(total_menit)

        jam = total_menit // 60
        menit = total_menit % 60

        return f"{jam:02d}:{menit:02d}"

    # --------------------------------------------------------
    # 3. SIMULASI RUTE
    # --------------------------------------------------------

    def simulate(self, vehicle, rute):

        depot = self.instance.depot

        # Memungkinkan input satu pelanggan atau list
        if not isinstance(rute, (list, tuple)):
            rute = [rute]

        if not rute:
            raise ValueError("Rute pelanggan tidak boleh kosong.")

        # ----------------------------------------------------
        # A. KONDISI AWAL KENDARAAN
        # ----------------------------------------------------

        posisi = depot
        waktu = float(depot.buka)
        baterai = float(vehicle.B)

        total_jarak = 0.0
        total_energi = 0.0
        total_tunggu = 0.0
        total_terlambat = 0.0
        total_charging = 0.0
        total_waktu_charging = 0.0

        jumlah_stasiun = 0

        # Batas baterai minimum (misal 20% x B)
        batas_baterai = self.charging.batas_minimum(vehicle)

        # Baterai terendah yang pernah dicapai saat tiba
        # di stasiun, pelanggan, atau depot
        baterai_terendah = baterai

        total_muatan = sum(
            customer.q for customer in rute
        )

        detail = []

        alasan_gagal = None
        kembali_depot = False

        pelanggan_terlayani = []

        # Rute otomatis diakhiri dengan depot
        semua_tujuan = list(rute) + [depot]

        # ----------------------------------------------------
        # B. MEMPROSES SETIAP TUJUAN
        # ----------------------------------------------------

        for tujuan in semua_tujuan:

            # Periksa energi menuju tujuan dan
            # kebutuhan energi untuk keluar dari tujuan
            perjalanan_aman = (
                self.charging.perjalanan_langsung_aman(
                    posisi,
                    tujuan,
                    vehicle,
                    baterai
                )
            )

            # ------------------------------------------------
            # C. JIKA MEMBUTUHKAN PENGISIAN BATERAI
            # ------------------------------------------------

            if not perjalanan_aman:

                # Memeriksa batas kunjungan stasiun
                if (
                    jumlah_stasiun
                    >= config.MAX_STATIONS_PER_ROUTE
                ):
                    alasan_gagal = (
                        "Batas maksimal kunjungan "
                        "stasiun telah tercapai."
                    )
                    break

                # Mencari rencana charging
                rencana = self.charging.cari_stasiun(
                    posisi,
                    tujuan,
                    vehicle,
                    baterai
                )

                # Jika tidak ada stasiun
                if rencana is None:

                    alasan_gagal = (
                        "Tidak ada stasiun yang dapat "
                        "dijangkau untuk menuju tujuan."
                    )
                    break

                # PENTING:
                # cari_stasiun() mengembalikan dictionary.
                # Ambil object Station dari dictionary.
                station = rencana["station"]

                energi_charge = rencana["energi_charge"]
                waktu_charge = rencana["waktu_charge"]

                # --------------------------------------------
                # C1. PERJALANAN MENUJU STASIUN
                # --------------------------------------------

                jarak_stasiun = posisi.distance_to(station)

                energi_stasiun = (
                    jarak_stasiun * vehicle.h
                )

                waktu_stasiun = (
                    jarak_stasiun
                    * config.TRAVEL_TIME_PER_KM
                )

                # Perlindungan terhadap baterai negatif
                if energi_stasiun > baterai + 1e-9:

                    alasan_gagal = (
                        "Baterai tidak cukup "
                        "untuk mencapai stasiun."
                    )
                    break

                # Memperbarui kondisi kendaraan
                waktu += waktu_stasiun
                baterai -= energi_stasiun

                baterai = max(0.0, baterai)

                total_jarak += jarak_stasiun
                total_energi += energi_stasiun

                waktu_tiba_stasiun = waktu

                # Baterai saat tiba di stasiun (sebelum diisi)
                baterai_terendah = min(
                    baterai_terendah, baterai
                )

                # --------------------------------------------
                # C2. PARTIAL CHARGING
                # --------------------------------------------

                # Mengisi energi sesuai hasil ChargingPolicy
                baterai += energi_charge

                # Membatasi baterai pada kapasitas maksimum
                baterai = min(
                    float(vehicle.B),
                    baterai
                )

                # Menambahkan waktu charging
                waktu += waktu_charge

                total_charging += energi_charge
                total_waktu_charging += waktu_charge

                jumlah_stasiun += 1

                # Mencatat kunjungan stasiun
                detail.append({
                    "jenis": "stasiun",
                    "tujuan": station.name,
                    "jarak": jarak_stasiun,
                    "tiba": waktu_tiba_stasiun,
                    "energi_perjalanan": energi_stasiun,
                    "energi_charge": energi_charge,
                    "waktu_charge": waktu_charge,
                    "baterai": baterai
                })

                # Memperbarui lokasi terakhir
                posisi = station

            # ------------------------------------------------
            # D. PERJALANAN MENUJU PELANGGAN ATAU DEPOT
            # ------------------------------------------------

            jarak = posisi.distance_to(tujuan)

            energi = jarak * vehicle.h

            waktu_tempuh = (
                jarak * config.TRAVEL_TIME_PER_KM
            )

            # Memastikan kendaraan dapat bergerak
            if energi > baterai + 1e-9:

                alasan_gagal = (
                    "Baterai tidak cukup untuk "
                    "mencapai tujuan setelah charging."
                )
                break

            # Memperbarui perjalanan
            waktu += waktu_tempuh
            baterai -= energi

            baterai = max(0.0, baterai)

            total_jarak += jarak
            total_energi += energi

            waktu_tiba = waktu

            # Baterai saat tiba di pelanggan atau depot
            baterai_terendah = min(
                baterai_terendah, baterai
            )

            # ------------------------------------------------
            # E. JIKA TUJUAN ADALAH DEPOT
            # ------------------------------------------------

            if tujuan is depot:

                kembali_depot = True

                detail.append({
                    "jenis": "depot",
                    "tujuan": "Depot",
                    "jarak": jarak,
                    "tiba": waktu_tiba,
                    "energi_perjalanan": energi,
                    "baterai": baterai
                })

                posisi = depot

                continue

            # ------------------------------------------------
            # F. JIKA TUJUAN ADALAH PELANGGAN
            # ------------------------------------------------

            waktu_awal = self.waktu_ke_menit(
                tujuan.a
            )

            waktu_akhir = self.waktu_ke_menit(
                tujuan.b
            )

            # Waktu tunggu sebelum pelayanan
            waktu_tunggu = max(
                0.0,
                waktu_awal - waktu_tiba
            )

            # Waktu mulai pelayanan
            mulai_pelayanan = (
                waktu_tiba + waktu_tunggu
            )

            # Keterlambatan pelayanan
            terlambat = max(
                0.0,
                mulai_pelayanan - waktu_akhir
            )

            # Waktu selesai pelayanan
            selesai_pelayanan = (
                mulai_pelayanan
                + config.SERVICE_TIME
            )

            total_tunggu += waktu_tunggu
            total_terlambat += terlambat

            pelanggan_terlayani.append(tujuan.id)

            detail.append({
                "jenis": "pelanggan",
                "tujuan": f"P{tujuan.id}",
                "jarak": jarak,
                "tiba": waktu_tiba,
                "mulai": mulai_pelayanan,
                "selesai": selesai_pelayanan,
                "tunggu": waktu_tunggu,
                "terlambat": terlambat,
                "energi_perjalanan": energi,
                "baterai": baterai
            })

            # Lokasi selanjutnya dimulai dari pelanggan
            posisi = tujuan

            # Waktu selanjutnya adalah selesai pelayanan
            waktu = selesai_pelayanan

        # ----------------------------------------------------
        # G. MEMERIKSA BATASAN
        # ----------------------------------------------------

        kapasitas_aman = (
            total_muatan <= vehicle.Q
        )

        time_window_aman = (
            total_terlambat <= 1e-9
        )

        depot_aman = (
            kembali_depot
            and waktu <= depot.tutup + 1e-9
        )

        baterai_aman = (
            alasan_gagal is None
            and baterai >= -1e-9
        )

        # Kekurangan terbesar terhadap batas minimum (kWh)
        kekurangan_baterai = max(
            0.0,
            batas_baterai - baterai_terendah
        )

        baterai_minimum_aman = (
            kekurangan_baterai <= 1e-9
        )

        semua_pelanggan_terlayani = (
            kembali_depot
            and len(pelanggan_terlayani) == len(rute)
        )

        # Rute harus memiliki ID unik
        pelanggan_unik = (
            len(set(pelanggan_terlayani))
            == len(pelanggan_terlayani)
        )

        feasible = (
            kapasitas_aman
            and baterai_aman
            and baterai_minimum_aman
            and time_window_aman
            and depot_aman
            and semua_pelanggan_terlayani
            and pelanggan_unik
        )

        # ----------------------------------------------------
        # H. MENGHITUNG BIAYA OPERASIONAL
        # ----------------------------------------------------

        # Menghitung biaya menggunakan CostCalculator
        rincian_biaya = self.cost_calculator.calculate(
            vehicle=vehicle,
            total_jarak=total_jarak,
            total_energi=total_energi,
            digunakan=bool(rute)
        )

        # Mengambil masing-masing komponen biaya
        biaya_jarak = rincian_biaya["biaya_jarak"]

        biaya_energi = rincian_biaya["biaya_energi"]

        biaya_kendaraan = rincian_biaya["biaya_kendaraan"]

        biaya_sopir = rincian_biaya["biaya_sopir"]

        # Mengambil total biaya operasional
        total_biaya = rincian_biaya["total_biaya"]

        # ----------------------------------------------------
        # I. MENGEMBALIKAN HASIL SIMULASI
        # ----------------------------------------------------

        return {
            "vehicle": vehicle.name,
            "rute": [c.id for c in rute],
            "pelanggan_terlayani": pelanggan_terlayani,
            "jumlah_pelanggan": len(rute),
            # --------------------------------------------
            # JARAK DAN MUATAN
            # --------------------------------------------
            "total_jarak": total_jarak,
            "total_muatan": total_muatan,
            "kapasitas": vehicle.Q,
            # --------------------------------------------
            # ENERGI DAN CHARGING
            # --------------------------------------------
            "total_energi": total_energi,
            "total_charging": total_charging,
            "total_waktu_charging": total_waktu_charging,
            "sisa_baterai": baterai,
            "jumlah_stasiun": jumlah_stasiun,
            "batas_baterai": batas_baterai,
            "baterai_terendah": baterai_terendah,
            "kekurangan_baterai": kekurangan_baterai,
            # --------------------------------------------
            # WAKTU PERJALANAN
            # --------------------------------------------
            "total_tunggu": total_tunggu,
            "total_terlambat": total_terlambat,
            "waktu_akhir": waktu,
            "kembali_depot": kembali_depot,
            # --------------------------------------------
            # BIAYA OPERASIONAL
            # --------------------------------------------
            "biaya_jarak": biaya_jarak,
            "biaya_energi": biaya_energi,
            "biaya_kendaraan": biaya_kendaraan,
            "biaya_sopir": biaya_sopir,
            "total_biaya": total_biaya,
            "total_biaya": total_biaya,
            # --------------------------------------------
            # STATUS BATASAN
            # --------------------------------------------
            "kapasitas_aman": kapasitas_aman,
            "baterai_aman": baterai_aman,
            "baterai_minimum_aman": baterai_minimum_aman,
            "time_window_aman": time_window_aman,
            "depot_aman": depot_aman,
            "semua_pelanggan_terlayani": (
                semua_pelanggan_terlayani
            ),
            "pelanggan_unik": pelanggan_unik,
            "feasible": feasible,
            "alasan_gagal": alasan_gagal,
            # --------------------------------------------
            # DETAIL PERJALANAN
            # --------------------------------------------
            "detail": detail
        }


# ============================================================
# PROGRAM UTAMA
# ============================================================

if __name__ == "__main__":

    import argparse

    # --------------------------------------------------------
    # 0. ARGUMEN COMMAND LINE
    # Contoh:
    #   python -m src.evaluation --rute C1 C4 C6 --kendaraan V1
    # --------------------------------------------------------

    parser = argparse.ArgumentParser(
        description="Simulasi satu rute: Depot -> pelanggan -> Depot"
    )

    parser.add_argument(
        "--rute",
        nargs="+",
        default=["1", "4", "6"],
        help="ID pelanggan berurutan, misal: C1 C4 C6 atau 1 4 6"
    )

    parser.add_argument(
        "--kendaraan",
        default="V1",
        help="Nama kendaraan dari vehicles.csv (V1-V5)"
    )

    parser.add_argument(
        "--data",
        default=None,
        help="File CSV pelanggan (default: file terbaru di data/)"
    )

    parser.add_argument(
        "--tanpa-stasiun",
        action="store_true",
        help="Simulasi tanpa stasiun charging (hanya baterai awal)"
    )

    args = parser.parse_args()

    # --------------------------------------------------------
    # 1. MENENTUKAN FOLDER PROYEK
    # --------------------------------------------------------

    folder_project = (
        Path(__file__).resolve().parent.parent
    )

    folder_data = folder_project / "data"

    # --------------------------------------------------------
    # 2. MENCARI DATASET PELANGGAN
    # --------------------------------------------------------

    if args.data is not None:

        customer_file = Path(args.data)

        if not customer_file.exists():
            customer_file = folder_data / args.data

        if not customer_file.exists():
            raise FileNotFoundError(
                f"File {args.data} tidak ditemukan."
            )

    else:

        daftar_file = list(
            folder_data.glob("customers_seed_*.csv")
        )

        if not daftar_file:

            raise FileNotFoundError(
                "Dataset pelanggan tidak ditemukan. "
                "Jalankan python -m src.data_generator."
            )

        # Mengambil file terakhir dimodifikasi
        customer_file = max(
            daftar_file,
            key=lambda f: f.stat().st_mtime_ns
        )

    vehicle_file = folder_data / "vehicles.csv"

    # --------------------------------------------------------
    # 3. MEMBUAT INSTANCE DARI CSV
    # --------------------------------------------------------

    instance = Instance.from_csv(
        customer_file=customer_file,
        vehicle_file=vehicle_file
    )

    # Mode tanpa stasiun: semua stasiun charging dihapus,
    # kendaraan hanya mengandalkan baterai awal
    if args.tanpa_stasiun:
        instance.stations = []

    # --------------------------------------------------------
    # 4. MEMILIH KENDARAAN DAN PELANGGAN
    # --------------------------------------------------------

    vehicle_by_name = {
        v.name.upper(): v for v in instance.vehicles
    }

    if args.kendaraan.upper() not in vehicle_by_name:
        parser.error(
            f"Kendaraan {args.kendaraan} tidak ada. "
            f"Pilihan: {', '.join(vehicle_by_name)}"
        )

    vehicle = vehicle_by_name[args.kendaraan.upper()]

    # Memilih pelanggan berdasarkan ID (bukan posisi list)
    customer_by_id = {
        c.id: c for c in instance.customers
    }

    rute = []

    for teks in args.rute:

        # Menerima "C1", "P1", atau "1"
        angka = teks.upper().lstrip("CP")

        if not angka.isdigit() or int(angka) not in customer_by_id:
            parser.error(
                f"Pelanggan {teks} tidak ada di dataset."
            )

        rute.append(customer_by_id[int(angka)])

    # --------------------------------------------------------
    # 5. MENJALANKAN SIMULASI
    # --------------------------------------------------------

    simulator = RouteSimulator(instance)

    hasil = simulator.simulate(
        vehicle,
        rute
    )

    # --------------------------------------------------------
    # 6. MENAMPILKAN HASIL
    # --------------------------------------------------------

    print("=" * 60)
    print("SIMULASI MULTI-PELANGGAN + PARTIAL CHARGING")
    print("=" * 60)

    print("Dataset   :", customer_file.name)
    print("Kendaraan :", hasil["vehicle"])

    print(
        "Stasiun   :",
        "TIDAK DIGUNAKAN" if args.tanpa_stasiun
        else f"{len(instance.stations)} stasiun tersedia"
    )

    print("Rute      : Depot", end="")

    for item in hasil["detail"]:
        print(f" -> {item['tujuan']}", end="")

    if not hasil["kembali_depot"]:
        print(" -> [TERHENTI]")
    else:
        print()

    print("-" * 60)
    print("DETAIL PERJALANAN")
    print("-" * 60)

    for item in hasil["detail"]:

        print("Tujuan:", item["tujuan"])

        print(
            "  Jarak          :",
            item["jarak"], "km"
        )

        print(
            "  Tiba           :",
            simulator.menit_ke_waktu(
                item["tiba"]
            )
        )

        # Detail pelanggan
        if item["jenis"] == "pelanggan":

            print(
                "  Mulai layanan  :",
                simulator.menit_ke_waktu(
                    item["mulai"]
                )
            )

            print(
                "  Selesai layanan:",
                simulator.menit_ke_waktu(
                    item["selesai"]
                )
            )

            print(
                "  Tunggu         :",
                round(item["tunggu"], 2),
                "menit"
            )

            print(
                "  Terlambat      :",
                round(item["terlambat"], 2),
                "menit"
            )

        # Detail stasiun
        elif item["jenis"] == "stasiun":

            print(
                "  Energi charging:",
                f'{item["energi_charge"]:.2f} kWh'
            )

            print(
                "  Waktu charging :",
                f'{item["waktu_charge"]:.2f} menit'
            )

        print(
            "  Sisa baterai   :",
            f'{item["baterai"]:.2f} kWh'
        )

        print("-" * 60)

    # --------------------------------------------------------
    # 7. MENAMPILKAN RINGKASAN
    # --------------------------------------------------------

    print("RINGKASAN PERJALANAN")
    print("-" * 60)

    print(
        "Jumlah pelanggan :",
        hasil["jumlah_pelanggan"]
    )

    print(
        "Pelanggan dilayani:",
        hasil["pelanggan_terlayani"]
    )

    print(
        "Total jarak      :",
        round(hasil["total_jarak"], 2),
        "km"
    )

    print(
        "Total muatan     :",
        hasil["total_muatan"]
    )

    print(
        "Kapasitas        :",
        hasil["kapasitas"]
    )

    print(
        "Energi digunakan :",
        f'{hasil["total_energi"]:.2f} kWh'
    )

    print(
        "Energi charging  :",
        f'{hasil["total_charging"]:.2f} kWh'
    )

    print(
        "Waktu charging   :",
        f'{hasil["total_waktu_charging"]:.2f} menit'
    )

    print(
        "Sisa baterai     :",
        f'{hasil["sisa_baterai"]:.2f} kWh'
    )

    print(
        "Kunjungan stasiun:",
        hasil["jumlah_stasiun"]
    )

    print(
        "Batas baterai min:",
        f'{hasil["batas_baterai"]:.2f} kWh '
        f'({config.MIN_BATTERY_RATIO:.0%} x {vehicle.B} kWh)'
    )

    print(
        "Baterai terendah :",
        f'{hasil["baterai_terendah"]:.2f} kWh'
    )

    print(
        "Total tunggu     :",
        round(hasil["total_tunggu"], 2),
        "menit"
    )

    print(
        "Total terlambat  :",
        round(hasil["total_terlambat"], 2),
        "menit"
    )

    print(
        "Waktu akhir      :",
        simulator.menit_ke_waktu(
            hasil["waktu_akhir"]
        )
    )

    # --------------------------------------------------------
    # 8. MENAMPILKAN RINCIAN BIAYA OPERASIONAL
    # --------------------------------------------------------

    print("-" * 60)
    print("RINCIAN BIAYA OPERASIONAL")
    print("-" * 60)

    print(
        "Biaya perjalanan :",
        f'Rp {hasil["biaya_jarak"]:,.0f}'
    )

    print(
        "Biaya energi     :",
        f'Rp {hasil["biaya_energi"]:,.0f}'
    )

    print(
        "Biaya kendaraan  :",
        f'Rp {hasil["biaya_kendaraan"]:,.0f}'.replace(",", ".")
    )

    print(
        "Biaya sopir      :",
        f'Rp {hasil["biaya_sopir"]:,.0f}'.replace(",", ".")
    )

    print("-" * 60)

    print(
        "TOTAL BIAYA      :",
        f'Rp {hasil["total_biaya"]:,.0f}'
    )

    # --------------------------------------------------------
    # 8. MENAMPILKAN STATUS BATASAN
    # --------------------------------------------------------

    print("-" * 60)
    print("STATUS BATASAN")
    print("-" * 60)

    print(
        "Kapasitas aman   :",
        hasil["kapasitas_aman"]
    )

    print(
        "Baterai aman     :",
        hasil["baterai_aman"]
    )

    print(
        "Baterai >= batas :",
        hasil["baterai_minimum_aman"]
    )

    print(
        "Time window aman :",
        hasil["time_window_aman"]
    )

    print(
        "Depot aman       :",
        hasil["depot_aman"]
    )

    print(
        "Pelanggan lengkap:",
        hasil["semua_pelanggan_terlayani"]
    )

    print(
        "Pelanggan unik   :",
        hasil["pelanggan_unik"]
    )

    print("-" * 60)

    print(
        "FEASIBLE         :",
        hasil["feasible"]
    )

    if hasil["alasan_gagal"] is not None:

        print(
            "ALASAN GAGAL    :",
            hasil["alasan_gagal"]
        )

    print("=" * 60)
