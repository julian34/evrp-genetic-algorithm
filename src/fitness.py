
# ============================================================
# FITNESS EVALUATOR
# Proyek: HF-EVRPTW-PC
# ============================================================

from collections import Counter
from pathlib import Path

from . import config
from .model import Instance
from .evaluation import RouteSimulator


# ============================================================
# CLASS FITNESS EVALUATOR
# ============================================================

class FitnessEvaluator:

    # --------------------------------------------------------
    # 1. KONSTRUKTOR
    # --------------------------------------------------------

    def __init__(self, instance):

        # Menyimpan data proyek
        self.instance = instance

        # Membuat simulator rute
        self.simulator = RouteSimulator(instance)

    # --------------------------------------------------------
    # 2. MENGHITUNG FITNESS SATU RUTE
    # --------------------------------------------------------

    def evaluate_route(self, vehicle, rute):

        # Jika hanya satu pelanggan, buat menjadi list
        if not isinstance(rute, (list, tuple)):
            rute = [rute]

        # Rute kosong tidak menggunakan kendaraan
        if len(rute) == 0:
            raise ValueError(
                "Gunakan minimal satu pelanggan."
            )

        # ==============================================
        # A. MENJALANKAN SIMULASI
        # ==============================================

        hasil = self.simulator.simulate(
            vehicle,
            rute
        )

        # ==============================================
        # B. BIAYA OPERASIONAL
        # ==============================================

        biaya_operasional = hasil["total_biaya"]

        # ==============================================
        # C. PENALTI KELEBIHAN KAPASITAS
        # ==============================================

        kelebihan_muatan = max(
            0,
            hasil["total_muatan"] - vehicle.Q
        )

        penalti_kapasitas = (
            kelebihan_muatan
            * config.CAPACITY_PENALTY
        )

        # ==============================================
        # D. PENALTI TIME WINDOW PELANGGAN
        # ==============================================

        penalti_waktu = (
            hasil["total_terlambat"]
            * config.LATE_PENALTY
        )

        # ==============================================
        # E. PENALTI KETERLAMBATAN DEPOT
        # ==============================================

        # Depot tutup berdasarkan Instance
        batas_depot = self.instance.depot.tutup

        # Hanya dihitung apabila benar-benar
        # kembali ke depot
        if hasil["kembali_depot"]:

            terlambat_depot = max(
                0.0,
                hasil["waktu_akhir"] - batas_depot
            )

        else:
            terlambat_depot = 0.0

        penalti_depot = (
            terlambat_depot
            * config.DEPOT_LATE_PENALTY
        )

        # ==============================================
        # E2. PENALTI BATERAI DI BAWAH BATAS MINIMUM
        # Kekurangan (kWh) = batas minimum (20% x B)
        #                   - baterai terendah selama rute
        # ==============================================

        kekurangan_baterai = hasil["kekurangan_baterai"]

        penalti_baterai = (
            kekurangan_baterai
            * config.BATTERY_PENALTY
        )

        # ==============================================
        # F. MEMERIKSA PELANGGAN YANG BELUM DILAYANI
        # ==============================================

        # ID pelanggan yang direncanakan
        id_rencana = [
            customer.id for customer in rute
        ]

        # ID pelanggan yang benar-benar dilayani
        id_terlayani = hasil["pelanggan_terlayani"]

        jumlah_rencana = Counter(id_rencana)
        jumlah_terlayani = Counter(id_terlayani)

        # Menghitung kunjungan yang belum terlaksana
        jumlah_tidak_terlayani = sum(
            max(
                0,
                jumlah_rencana[id_pelanggan]
                - jumlah_terlayani[id_pelanggan]
            )
            for id_pelanggan in jumlah_rencana
        )

        penalti_tidak_terlayani = (
            jumlah_tidak_terlayani
            * config.CUSTOMER_PENALTY
        )

        # ==============================================
        # G. MEMERIKSA PELANGGAN DUPLIKAT
        # ==============================================

        jumlah_duplikat = sum(
            jumlah - 1
            for jumlah in jumlah_rencana.values()
            if jumlah > 1
        )

        penalti_duplikat = (
            jumlah_duplikat
            * config.CUSTOMER_PENALTY
        )

        # ==============================================
        # H. PENALTI RUTE TERHENTI
        # ==============================================

        if not hasil["kembali_depot"]:

            penalti_gagal = (
                config.FAILED_ROUTE_PENALTY
            )

        else:
            penalti_gagal = 0.0

        # ==============================================
        # I. TOTAL PENALTI
        # ==============================================

        total_penalti = (
            penalti_kapasitas
            + penalti_waktu
            + penalti_depot
            + penalti_baterai
            + penalti_tidak_terlayani
            + penalti_duplikat
            + penalti_gagal
        )

        # ==============================================
        # J. FUNGSI OBJEKTIF
        # ==============================================

        objective = (
            biaya_operasional + total_penalti
        )

        # ==============================================
        # K. MENGEMBALIKAN HASIL
        # ==============================================

        return {
            "vehicle": vehicle.name,
            "rute": id_rencana,
            "biaya_operasional": biaya_operasional,
            "penalti_kapasitas": penalti_kapasitas,
            "penalti_waktu": penalti_waktu,
            "penalti_depot": penalti_depot,
            "penalti_baterai": penalti_baterai,
            "kekurangan_baterai": kekurangan_baterai,
            "penalti_tidak_terlayani": (
                penalti_tidak_terlayani
            ),
            "penalti_duplikat": penalti_duplikat,
            "penalti_gagal": penalti_gagal,
            "jumlah_tidak_terlayani": (
                jumlah_tidak_terlayani
            ),
            "jumlah_duplikat": jumlah_duplikat,
            "terlambat_depot": terlambat_depot,
            "total_penalti": total_penalti,
            "objective": objective,
            "feasible": (
                hasil["feasible"]
                and jumlah_tidak_terlayani == 0
                and jumlah_duplikat == 0
            ),
            "simulasi": hasil
        }


# ============================================================
# PROGRAM UTAMA
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # 1. MENENTUKAN LOKASI PROYEK
    # --------------------------------------------------------

    folder_project = (
        Path(__file__).resolve().parent.parent
    )

    folder_data = folder_project / "data"

    # --------------------------------------------------------
    # 2. MENCARI DATASET
    # --------------------------------------------------------

    daftar_file = list(
        folder_data.glob("customers_seed_*.csv")
    )

    if not daftar_file:
        raise FileNotFoundError(
            "Dataset tidak ditemukan. "
            "Jalankan data_generator terlebih dahulu."
        )

    customer_file = max(
        daftar_file,
        key=lambda file: file.stat().st_mtime_ns
    )

    vehicle_file = folder_data / "vehicles.csv"

    # --------------------------------------------------------
    # 3. MEMBACA DATASET
    # --------------------------------------------------------

    instance = Instance.from_csv(
        customer_file=customer_file,
        vehicle_file=vehicle_file
    )

    # --------------------------------------------------------
    # 4. MEMILIH KENDARAAN
    # --------------------------------------------------------

    vehicle = instance.vehicles[0]

    # --------------------------------------------------------
    # 5. MEMILIH PELANGGAN
    # --------------------------------------------------------

    rute = [
        instance.customers[0],
        instance.customers[3],
        instance.customers[5]
    ]

    # --------------------------------------------------------
    # 6. MEMBUAT FITNESS EVALUATOR
    # --------------------------------------------------------

    evaluator = FitnessEvaluator(instance)

    # --------------------------------------------------------
    # 7. MENGHITUNG FITNESS
    # --------------------------------------------------------

    hasil = evaluator.evaluate_route(
        vehicle,
        rute
    )

    # --------------------------------------------------------
    # 8. MENAMPILKAN HASIL
    # --------------------------------------------------------

    print("=" * 60)
    print("FITNESS EVALUATOR - HF-EVRPTW-PC")
    print("=" * 60)

    print("Dataset  :", customer_file.name)
    print("Kendaraan:", hasil["vehicle"])
    print("Rute     :", hasil["rute"])

    print("-" * 60)
    print("BIAYA OPERASIONAL")
    print("-" * 60)

    print(
        "Biaya operasional :",
        f'{hasil["biaya_operasional"]:.2f}'
    )

    print("-" * 60)
    print("PENALTI")
    print("-" * 60)

    print(
        "Penalti kapasitas :",
        f'{hasil["penalti_kapasitas"]:.2f}'
    )

    print(
        "Penalti waktu     :",
        f'{hasil["penalti_waktu"]:.2f}'
    )

    print(
        "Penalti depot     :",
        f'{hasil["penalti_depot"]:.2f}'
    )

    print(
        "Penalti pelanggan :",
        f'{hasil["penalti_tidak_terlayani"]:.2f}'
    )

    print(
        "Penalti duplikat  :",
        f'{hasil["penalti_duplikat"]:.2f}'
    )

    print(
        "Penalti gagal     :",
        f'{hasil["penalti_gagal"]:.2f}'
    )

    print("-" * 60)
    print("RINGKASAN")
    print("-" * 60)

    print(
        "Total penalti     :",
        f'{hasil["total_penalti"]:.2f}'
    )

    print(
        "Nilai objective   :",
        f'{hasil["objective"]:.2f}'
    )

    print(
        "Feasible          :",
        hasil["feasible"]
    )

    print("=" * 60)
