
# ============================================================
# SOLUTION EVALUATOR + INSERTION REPAIR
# Proyek HF-EVRPTW-PC
# ============================================================

from pathlib import Path

from . import config
from .model import Instance
from .chromosome import Chromosome
from .decoder import Decoder
from .fitness import FitnessEvaluator
from .repair import InsertionRepair


class SolutionEvaluator:

    # --------------------------------------------------------
    # 1. KONSTRUKTOR
    # --------------------------------------------------------

    def __init__(self, instance):

        self.instance = instance

        # Decoder sesuai pengaturan config.py
        self.decoder = Decoder(instance)

        # Komponen perbaikan rute
        self.repair = InsertionRepair(instance)

        # Penghitung objective
        self.fitness = FitnessEvaluator(instance)

    # --------------------------------------------------------
    # 2. EVALUASI SATU KROMOSOM
    # --------------------------------------------------------

    def evaluate(self, chromosome):

        # ================================================
        # A. VALIDASI KROMOSOM
        # ================================================

        customer_ids = [
            customer.id
            for customer in self.instance.customers
        ]

        if not chromosome.is_valid(customer_ids):
            raise ValueError(
                "Kromosom tidak valid. "
                "Setiap pelanggan harus muncul sekali."
            )

        # ================================================
        # B. MENJALANKAN DECODER
        # ================================================

        decoded = self.decoder.decode(chromosome)

        jumlah_unassigned_awal = len(
            decoded["unassigned"]
        )

        # ================================================
        # C. MENJALANKAN INSERTION REPAIR
        # ================================================

        gunakan_repair = (
            config.REPAIR_ENABLED
            and self.decoder.mode == "feasibility"
        )

        if gunakan_repair:

            decoded = self.repair.repair(decoded)

            repair_history = decoded["repair_history"]
            repair_summary = decoded["repair_summary"]

        else:

            repair_history = []

            repair_summary = {
                "unassigned_awal": jumlah_unassigned_awal,
                "unassigned_akhir": jumlah_unassigned_awal,
                "berhasil_dimasukkan": 0,
                "kandidat_diuji": 0,
                "kandidat_feasible": 0
            }

        # ================================================
        # D. MENGAMBIL HASIL RUTE
        # ================================================

        routes = decoded["routes"]
        loads = decoded["loads"]
        unassigned = decoded["unassigned"]

        # ================================================
        # E. NILAI AWAL
        # ================================================

        total_objective = 0.0
        total_biaya = 0.0
        total_penalti = 0.0

        semua_feasible = True

        hasil_kendaraan = {}

        # ================================================
        # F. EVALUASI SETIAP KENDARAAN
        # ================================================

        for vehicle in self.instance.vehicles:

            nama = vehicle.name
            rute = routes[nama]

            # Kendaraan tidak digunakan
            if len(rute) == 0:

                hasil_kendaraan[nama] = {
                    "rute": [],
                    "muatan": 0,
                    "objective": 0.0,
                    "feasible": True,
                    "digunakan": False
                }

                continue

            # Mengevaluasi rute setelah repair
            hasil = self.fitness.evaluate_route(
                vehicle,
                rute
            )

            total_objective += hasil["objective"]

            total_biaya += (
                hasil["biaya_operasional"]
            )

            total_penalti += (
                hasil["total_penalti"]
            )

            if not hasil["feasible"]:
                semua_feasible = False

            hasil_kendaraan[nama] = {
                "rute": [
                    customer.id for customer in rute
                ],
                "muatan": loads[nama],
                "objective": hasil["objective"],
                "feasible": hasil["feasible"],
                "digunakan": True,
                "detail_fitness": hasil
            }

        # ================================================
        # G. PENALTI PELANGGAN BELUM DITUGASKAN
        # ================================================

        jumlah_unassigned = len(unassigned)

        penalti_unassigned = (
            jumlah_unassigned
            * config.CUSTOMER_PENALTY
        )

        total_penalti += penalti_unassigned
        total_objective += penalti_unassigned

        if jumlah_unassigned > 0:
            semua_feasible = False

        # ================================================
        # H. MEMERIKSA CAKUPAN SELURUH PELANGGAN
        # ================================================

        seluruh_id_rute = []

        for rute in routes.values():

            seluruh_id_rute.extend(
                customer.id for customer in rute
            )

        seluruh_id_unassigned = [
            customer.id for customer in unassigned
        ]

        # Tidak boleh ada duplikasi antara assigned
        # dan unassigned maupun antar kendaraan
        seluruh_id = (
            seluruh_id_rute + seluruh_id_unassigned
        )

        if (
            len(seluruh_id) != len(customer_ids)
            or set(seluruh_id) != set(customer_ids)
            or len(set(seluruh_id)) != len(seluruh_id)
        ):
            raise ValueError(
                "Kesalahan cakupan pelanggan: "
                "ada pelanggan hilang atau duplikat."
            )

        # ================================================
        # I. HASIL SOLUSI
        # ================================================

        return {
            "chromosome": chromosome.genes.copy(),
            "vehicles": hasil_kendaraan,
            "unassigned": seluruh_id_unassigned,

            "penalti_unassigned": penalti_unassigned,

            "total_biaya": total_biaya,
            "total_penalti": total_penalti,
            "objective": total_objective,

            "feasible": semua_feasible,

            "decoder_mode": self.decoder.mode,
            "repair_enabled": gunakan_repair,

            "repair_history": repair_history,
            "repair_summary": repair_summary
        }


# ============================================================
# PROGRAM UTAMA
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # 1. FOLDER PROYEK
    # --------------------------------------------------------

    project_folder = (
        Path(__file__).resolve().parent.parent
    )

    data_folder = project_folder / "data"

    # --------------------------------------------------------
    # 2. MEMILIH DATASET
    # --------------------------------------------------------

    daftar_file = list(
        data_folder.glob("customers_seed_*.csv")
    )

    if not daftar_file:
        raise FileNotFoundError(
            "Dataset pelanggan tidak ditemukan."
        )

    customer_file = max(
        daftar_file,
        key=lambda f: f.stat().st_mtime_ns
    )

    vehicle_file = data_folder / "vehicles.csv"

    # --------------------------------------------------------
    # 3. MEMBUAT INSTANCE
    # --------------------------------------------------------

    instance = Instance.from_csv(
        customer_file=customer_file,
        vehicle_file=vehicle_file
    )

    customer_ids = [
        customer.id
        for customer in instance.customers
    ]

    # --------------------------------------------------------
    # 4. MEMBUAT KROMOSOM
    # --------------------------------------------------------

    import argparse

    parser = argparse.ArgumentParser(
        description="Evaluasi satu kromosom (urutan semua pelanggan)"
    )

    parser.add_argument(
        "--kromosom",
        nargs="+",
        default=None,
        help="Urutan SEMUA ID pelanggan, misal: 1 4 6 2 3 ... "
             "(boleh pakai C1/P1). Jika kosong, dibuat acak."
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=config.GA_SEED,
        help="Seed kromosom acak (dipakai jika --kromosom kosong)"
    )

    args = parser.parse_args()

    if args.kromosom is None:

        # Kromosom acak
        chromosome = Chromosome.random(
            customer_ids=customer_ids,
            seed=args.seed
        )

    else:

        # Kromosom ditentukan sendiri
        genes = []

        for teks in args.kromosom:

            angka = teks.upper().lstrip("CP")

            if not angka.isdigit():
                parser.error(f"Gen {teks} bukan ID pelanggan.")

            genes.append(int(angka))

        chromosome = Chromosome(genes)

        if not chromosome.is_valid(customer_ids):

            kurang = sorted(set(customer_ids) - set(genes))
            asing = sorted(set(genes) - set(customer_ids))
            dobel = sorted(
                {g for g in genes if genes.count(g) > 1}
            )

            parser.error(
                "Kromosom tidak valid. Harus berisi "
                f"{len(customer_ids)} ID unik. "
                f"Kurang: {kurang} | Tidak dikenal: {asing} "
                f"| Duplikat: {dobel}"
            )

    # --------------------------------------------------------
    # 5. EVALUASI SOLUSI
    # --------------------------------------------------------

    evaluator = SolutionEvaluator(instance)

    hasil = evaluator.evaluate(chromosome)

    # --------------------------------------------------------
    # 6. INFORMASI UMUM
    # --------------------------------------------------------

    print("=" * 65)
    print("SOLUTION EVALUATOR + INSERTION REPAIR")
    print("=" * 65)

    print("Dataset       :", customer_file.name)
    print("Seed GA       :", args.seed if args.kromosom is None else "- (manual)")
    print("Decoder       :", hasil["decoder_mode"])
    print("Repair aktif  :", hasil["repair_enabled"])
    print("Kromosom     :", hasil["chromosome"])

    # --------------------------------------------------------
    # 7. HASIL SETIAP KENDARAAN
    # --------------------------------------------------------

    print("-" * 65)
    print("RUTE KENDARAAN")
    print("-" * 65)

    for nama, info in hasil["vehicles"].items():

        print(f"Kendaraan : {nama}")
        print(f"Rute      : {info['rute']}")
        print(f"Muatan    : {info['muatan']}")

        print(
            f"Objective : {info['objective']:.2f}"
        )

        print(f"Feasible  : {info['feasible']}")
        print("-" * 40)

    # --------------------------------------------------------
    # 8. HASIL INSERTION REPAIR
    # --------------------------------------------------------

    print("HASIL INSERTION REPAIR")
    print("-" * 65)

    summary = hasil["repair_summary"]

    print(
        "Unassigned awal  :",
        summary["unassigned_awal"]
    )

    print(
        "Berhasil repair  :",
        summary["berhasil_dimasukkan"]
    )

    print(
        "Unassigned akhir :",
        summary["unassigned_akhir"]
    )

    print(
        "Kandidat diuji   :",
        summary["kandidat_diuji"]
    )

    print(
        "Kandidat feasible:",
        summary["kandidat_feasible"]
    )

    for item in hasil["repair_history"]:

        print("-" * 40)

        print("Pelanggan :", f"P{item['customer_id']}")
        print("Berhasil  :", item["berhasil"])

        if item["berhasil"]:

            print("Kendaraan :", item["vehicle"])
            print("Posisi    :", item["posisi"])

            print(
                "Tambah biaya:",
                f'{item["tambahan_biaya"]:.2f}'
            )

        else:

            print(
                "Tidak ditemukan penyisipan feasible."
            )

    # --------------------------------------------------------
    # 9. RINGKASAN
    # --------------------------------------------------------

    print("=" * 65)
    print("RINGKASAN SOLUSI")
    print("=" * 65)

    print("Unassigned :", hasil["unassigned"])

    print(
        "Total biaya:",
        f'{hasil["total_biaya"]:.2f}'
    )

    print(
        "Penalti    :",
        f'{hasil["total_penalti"]:.2f}'
    )

    print(
        "Objective  :",
        f'{hasil["objective"]:.2f}'
    )

    print("Feasible   :", hasil["feasible"])

    # --------------------------------------------------------
    # 10. MEMBUAT PETA
    # --------------------------------------------------------

    from .peta_rute import gambar_peta

    gambar_peta(
        instance=instance,
        hasil=hasil,
        nama_dataset=customer_file.name
    )
