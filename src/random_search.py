
# ============================================================
# RANDOM SEARCH - BASELINE GENETIC ALGORITHM
# ============================================================

import argparse
import csv
import random

from pathlib import Path
from datetime import datetime

import matplotlib.pyplot as plt

from . import config
from .model import Instance
from .chromosome import Chromosome
from .solution import SolutionEvaluator
from .peta_rute import gambar_peta


# ============================================================
# CLASS RANDOM SEARCH
# ============================================================

class RandomSearch:

    # --------------------------------------------------------
    # 1. KONSTRUKTOR
    # --------------------------------------------------------

    def __init__(self, instance, seed=0):

        # Menyimpan instance
        self.instance = instance

        # Menyimpan seed pencarian
        self.seed = seed

        # Membuat generator random khusus Random Search
        self.rng = random.Random(seed)

        # Membuat evaluator solusi
        self.evaluator = SolutionEvaluator(instance)

    # --------------------------------------------------------
    # 2. MENJALANKAN RANDOM SEARCH
    # --------------------------------------------------------

    def run(self, max_evaluations):

        if max_evaluations < 1:
            raise ValueError(
                "Jumlah evaluasi harus minimal 1."
            )

        # Reset random agar hasil setiap run dapat diulang
        self.rng = random.Random(self.seed)

        # Mengambil ID semua pelanggan
        customer_ids = [
            customer.id
            for customer in self.instance.customers
        ]

        # Menyimpan solusi terbaik
        best_chromosome = None
        best_result = None

        # Menyimpan solusi feasible terbaik
        best_feasible_chromosome = None
        best_feasible_result = None

        # Menyimpan riwayat evaluasi
        history = []

        # Menghitung jumlah solusi feasible
        jumlah_feasible = 0

        # ====================================================
        # LOOP RANDOM SEARCH
        # ====================================================

        for evaluasi in range(1, max_evaluations + 1):

            # -----------------------------------------------
            # A. MEMBUAT KROMOSOM ACAK
            # -----------------------------------------------

            genes = customer_ids.copy()

            # Mengacak urutan pelanggan
            self.rng.shuffle(genes)

            chromosome = Chromosome(genes)

            # -----------------------------------------------
            # B. MEMERIKSA KROMOSOM
            # -----------------------------------------------

            if not chromosome.is_valid(customer_ids):
                raise ValueError(
                    "Kromosom hasil random tidak valid."
                )

            # -----------------------------------------------
            # C. MENGHITUNG FITNESS
            # -----------------------------------------------

            result = self.evaluator.evaluate(chromosome)

            objective = result["objective"]

            feasible = result["feasible"]

            # -----------------------------------------------
            # D. MEMPERBARUI SOLUSI TERBAIK
            # -----------------------------------------------

            if (
                best_result is None
                or objective < best_result["objective"]
            ):

                best_result = result

                best_chromosome = chromosome

            # -----------------------------------------------
            # E. MENYIMPAN SOLUSI FEASIBLE TERBAIK
            # -----------------------------------------------

            if feasible:

                jumlah_feasible += 1

                if (
                    best_feasible_result is None
                    or objective
                    < best_feasible_result["objective"]
                ):

                    best_feasible_result = result

                    best_feasible_chromosome = chromosome

            # -----------------------------------------------
            # F. MENYIMPAN RIWAYAT
            # -----------------------------------------------

            history.append({
                "evaluasi": evaluasi,
                "objective": objective,
                "best_objective": best_result["objective"],
                "feasible": feasible,
                "total_biaya": result["total_biaya"],
                "total_penalti": result["total_penalti"],
                "jumlah_unassigned": len(
                    result["unassigned"]
                )
            })

            # -----------------------------------------------
            # G. MENAMPILKAN PROGRES
            # -----------------------------------------------

            print(
                f"Evaluasi {evaluasi:4d}/"
                f"{max_evaluations} | "
                f"Objective: {objective:12.2f} | "
                f"Best: {best_result['objective']:12.2f} | "
                f"Feasible: {feasible}"
            )

        # ====================================================
        # HASIL AKHIR RANDOM SEARCH
        # ====================================================

        return {
            "best_chromosome": best_chromosome,
            "best_result": best_result,
            "best_feasible_chromosome": (
                best_feasible_chromosome
            ),
            "best_feasible_result": best_feasible_result,
            "jumlah_feasible": jumlah_feasible,
            "jumlah_evaluasi": max_evaluations,
            "history": history
        }


# ============================================================
# FUNGSI MENYIMPAN RIWAYAT KE CSV
# ============================================================

def simpan_history(history, lokasi_file):

    with open(
        lokasi_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        kolom = [
            "evaluasi",
            "objective",
            "best_objective",
            "feasible",
            "total_biaya",
            "total_penalti",
            "jumlah_unassigned"
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=kolom
        )

        writer.writeheader()
        writer.writerows(history)


# ============================================================
# FUNGSI MEMBUAT GRAFIK KONVERGENSI
# ============================================================

def gambar_konvergensi(history, lokasi_file):

    evaluasi = [
        item["evaluasi"]
        for item in history
    ]

    best_objective = [
        item["best_objective"]
        for item in history
    ]

    plt.figure(figsize=(10, 5))

    plt.plot(
        evaluasi,
        best_objective,
        linewidth=2,
        label="Best Objective"
    )

    plt.title("Konvergensi Random Search")
    plt.xlabel("Jumlah Evaluasi")
    plt.ylabel("Nilai Objective")

    plt.grid(True, alpha=0.3)
    plt.legend()

    plt.tight_layout()

    plt.savefig(
        lokasi_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# ============================================================
# PROGRAM UTAMA
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # 1. MEMBACA ARGUMEN TERMINAL
    # --------------------------------------------------------

    parser = argparse.ArgumentParser(
        description="Random Search HF-EVRPTW-PC"
    )

    parser.add_argument(
        "--dataset",
        type=str,
        default=None,
        help="Nama file dataset pelanggan"
    )

    parser.add_argument(
        "--evaluations",
        type=int,
        default=config.RANDOM_SEARCH_EVALUATIONS,
        help="Jumlah evaluasi Random Search"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=config.GA_SEED,
        help="Seed Random Search"
    )

    args = parser.parse_args()

    # --------------------------------------------------------
    # 2. MENENTUKAN FOLDER
    # --------------------------------------------------------

    folder_project = (
        Path(__file__).resolve().parent.parent
    )

    folder_data = folder_project / "data"

    folder_results = folder_project / "results"
    folder_figures = folder_project / "figures"

    folder_results.mkdir(
        parents=True,
        exist_ok=True
    )

    folder_figures.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # 3. MEMILIH DATASET
    # --------------------------------------------------------

    if args.dataset is not None:

        customer_file = Path(args.dataset)

        if not customer_file.is_file():
            customer_file = folder_data / args.dataset

    else:

        daftar_file = list(
            folder_data.glob("customers_seed_*.csv")
        )

        if not daftar_file:
            raise FileNotFoundError(
                "Dataset pelanggan belum tersedia."
            )

        customer_file = max(
            daftar_file,
            key=lambda file: file.stat().st_mtime_ns
        )

    if not customer_file.is_file():
        raise FileNotFoundError(
            f"File tidak ditemukan: {customer_file}"
        )

    # --------------------------------------------------------
    # 4. MEMBUAT INSTANCE
    # --------------------------------------------------------

    instance = Instance.from_csv(
        customer_file=customer_file,
        vehicle_file=folder_data / "vehicles.csv"
    )

    # --------------------------------------------------------
    # 5. MEMBUAT RANDOM SEARCH
    # --------------------------------------------------------

    search = RandomSearch(
        instance=instance,
        seed=args.seed
    )

    print("=" * 65)
    print("RANDOM SEARCH - HF-EVRPTW-PC")
    print("=" * 65)

    print("Dataset   :", customer_file.name)
    print("Seed      :", args.seed)
    print("Evaluasi  :", args.evaluations)

    print("-" * 65)

    # --------------------------------------------------------
    # 6. MENJALANKAN PENCARIAN
    # --------------------------------------------------------

    hasil = search.run(
        max_evaluations=args.evaluations
    )

    # --------------------------------------------------------
    # 7. MENENTUKAN SOLUSI UNTUK VISUALISASI
    # --------------------------------------------------------

    # Utamakan solusi feasible jika tersedia.
    # Jika tidak, tampilkan objective terbaik.
    if hasil["best_feasible_result"] is not None:

        solusi_peta = hasil["best_feasible_result"]

        kromosom_peta = (
            hasil["best_feasible_chromosome"]
        )

        jenis_solusi = "Best Feasible"

    else:

        solusi_peta = hasil["best_result"]

        kromosom_peta = hasil["best_chromosome"]

        jenis_solusi = "Best Overall (Infeasible)"

    # --------------------------------------------------------
    # 8. MEMBUAT IDENTITAS HASIL
    # --------------------------------------------------------

    waktu_generate = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    nama_hasil = (
        f"random_search_"
        f"{customer_file.stem}_"
        f"seed_{args.seed}_"
        f"{waktu_generate}"
    )

    # --------------------------------------------------------
    # 9. MENYIMPAN HISTORY
    # --------------------------------------------------------

    file_history = (
        folder_results / f"{nama_hasil}.csv"
    )

    simpan_history(
        hasil["history"],
        file_history
    )

    # --------------------------------------------------------
    # 10. MENYIMPAN GRAFIK KONVERGENSI
    # --------------------------------------------------------

    file_grafik = (
        folder_figures / f"{nama_hasil}_konvergensi.png"
    )

    gambar_konvergensi(
        hasil["history"],
        file_grafik
    )

    # --------------------------------------------------------
    # 11. MENAMPILKAN RINGKASAN
    # --------------------------------------------------------

    print("=" * 65)
    print("HASIL AKHIR RANDOM SEARCH")
    print("=" * 65)

    print(
        "Total evaluasi      :",
        hasil["jumlah_evaluasi"]
    )

    print(
        "Jumlah feasible     :",
        hasil["jumlah_feasible"]
    )

    print(
        "Best objective      :",
        f'{hasil["best_result"]["objective"]:.2f}'
    )

    if hasil["best_feasible_result"] is not None:

        print(
            "Best feasible       :",
            f'{hasil["best_feasible_result"]["objective"]:.2f}'
        )

    else:

        print(
            "Best feasible       : Tidak ditemukan"
        )

    print("Solusi visualisasi  :", jenis_solusi)
    print("Kromosom            :", kromosom_peta.genes)

    print("-" * 65)

    # Menampilkan rute setiap kendaraan
    # ==============================================
    # DIAGNOSTIK SOLUSI TERBAIK
    # ==============================================

    for nama, info in solusi_peta["vehicles"].items():

        print("=" * 60)
        print("KENDARAAN:", nama)
        print("RUTE     :", info["rute"])
        print("FEASIBLE :", info["feasible"])

        # Kendaraan tidak digunakan
        if not info["digunakan"]:
            print("Status: Kendaraan tidak digunakan")
            continue

        # Mengambil hasil FitnessEvaluator
        fitness = info["detail_fitness"]

        # Mengambil hasil RouteSimulator
        simulasi = fitness["simulasi"]

        print("-" * 60)
        print("BIAYA DAN PENALTI")

        print(
            "Biaya operasional :",
            round(fitness["biaya_operasional"], 2)
        )

        print(
            "Penalti waktu     :",
            round(fitness["penalti_waktu"], 2)
        )

        print(
            "Penalti depot     :",
            round(fitness["penalti_depot"], 2)
        )

        print(
            "Penalti kapasitas :",
            round(fitness["penalti_kapasitas"], 2)
        )

        print(
            "Penalti gagal     :",
            round(fitness["penalti_gagal"], 2)
        )

        print(
            "Penalti pelanggan :",
            round(fitness["penalti_tidak_terlayani"], 2)
        )

        print("-" * 60)
        print("KONDISI PERJALANAN")

        print(
            "Jarak             :",
            simulasi["total_jarak"], "km"
        )

        print(
            "Total keterlambatan:",
            round(simulasi["total_terlambat"], 2),
            "menit"
        )

        print(
            "Jumlah stasiun    :",
            simulasi["jumlah_stasiun"]
        )

        print(
            "Kembali depot     :",
            simulasi["kembali_depot"]
        )

        print(
            "Waktu akhir       :",
            round(simulasi["waktu_akhir"], 2),
            "menit"
        )

        print(
            "Kapasitas aman    :",
            simulasi["kapasitas_aman"]
        )

        print(
            "Time window aman  :",
            simulasi["time_window_aman"]
        )

        print(
            "Depot aman        :",
            simulasi["depot_aman"]
        )

        print(
            "Alasan gagal      :",
            simulasi["alasan_gagal"]
        )


        print(
            f"{nama}: {info['rute']} "
            f"| Objective: {info['objective']:.2f} "
            f"| Feasible: {info['feasible']}"
        )

    print("-" * 65)

    print("History CSV :", file_history)
    print("Grafik      :", file_grafik)

    # --------------------------------------------------------
    # 12. MEMBUAT PETA SOLUSI TERPILIH
    # --------------------------------------------------------

    gambar_peta(
        instance=instance,
        hasil=solusi_peta,
        nama_dataset=customer_file.name,
        nama_output=f"{nama_hasil}_peta.png"
    )
