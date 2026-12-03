
# ============================================================
# GENETIC ALGORITHM - HF-EVRPTW-PC
#
# Operator:
# - Random Initialization
# - Tournament Selection
# - Order Crossover (OX)
# - Swap Mutation
# - Elitism
#
# Output:
# - History CSV
# - Solusi terbaik JSON
# - Grafik konvergensi
# - Peta solusi terbaik
# ============================================================

import argparse
import csv
import json
import random

from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt

from . import config
from .model import Instance
from .chromosome import Chromosome
from .solution import SolutionEvaluator
from .ga_operators import GAOperators


# ============================================================
# 1. GENETIC ALGORITHM
# ============================================================

class GeneticAlgorithm:

    def __init__(
        self,
        instance,
        seed=0,
        population_size=60,
        elite_size=2,
        tournament_size=2,
        crossover_rate=0.9,
        mutation_rate=0.3
    ):

        if population_size < 2:
            raise ValueError(
                "Population size minimal 2."
            )

        if not 0 <= elite_size < population_size:
            raise ValueError(
                "Elite size tidak valid."
            )

        if not 1 <= tournament_size <= population_size:
            raise ValueError(
                "Tournament size tidak valid."
            )

        if not 0 <= crossover_rate <= 1:
            raise ValueError(
                "Crossover rate harus antara 0 dan 1."
            )

        if not 0 <= mutation_rate <= 1:
            raise ValueError(
                "Mutation rate harus antara 0 dan 1."
            )

        self.instance = instance
        self.seed = seed

        self.population_size = population_size
        self.elite_size = elite_size
        self.tournament_size = tournament_size

        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate

        self.rng = random.Random(seed)

        self.operators = GAOperators(self.rng)

        self.evaluator = SolutionEvaluator(instance)

        self.customer_ids = [
            customer.id
            for customer in instance.customers
        ]

        if len(self.customer_ids) != len(set(self.customer_ids)):
            raise ValueError(
                "Dataset memiliki ID pelanggan duplikat."
            )

        if not self.customer_ids:
            raise ValueError(
                "Dataset pelanggan tidak boleh kosong."
            )

    # --------------------------------------------------------
    # 2. MEMBUAT SATU KROMOSOM ACAK
    # --------------------------------------------------------

    def random_chromosome(self):

        genes = self.customer_ids.copy()

        self.rng.shuffle(genes)

        return Chromosome(genes)

    # --------------------------------------------------------
    # 3. EVALUASI SATU INDIVIDU
    # --------------------------------------------------------

    def evaluate_individual(self, chromosome):

        if not chromosome.is_valid(self.customer_ids):
            raise ValueError(
                "Kromosom GA tidak valid."
            )

        result = self.evaluator.evaluate(chromosome)

        return {
            "chromosome": Chromosome(
                chromosome.genes.copy()
            ),
            "objective": result["objective"],
            "feasible": result["feasible"],
            "result": result
        }

    # --------------------------------------------------------
    # 4. MEMBANDINGKAN INDIVIDU
    # --------------------------------------------------------

    @staticmethod
    def ranking(individual):

        # Solusi feasible didahulukan.
        # Kemudian pilih objective paling kecil.
        return (
            not individual["feasible"],
            individual["objective"]
        )

    # --------------------------------------------------------
    # 5. MENJALANKAN GA
    # --------------------------------------------------------

    def run(self, max_evaluations, log_every=10):

        if max_evaluations < self.population_size:
            raise ValueError(
                "MAX_EVALUATIONS harus >= POPULATION_SIZE."
            )

        if log_every < 1:
            raise ValueError(
                "log_every minimal 1."
            )

        # Reset RNG supaya pemanggilan run
        # dapat direproduksi menggunakan seed sama.
        self.rng = random.Random(self.seed)
        self.operators = GAOperators(self.rng)

        population = []

        evaluations = 0
        generation = 0

        feasible_count = 0

        best_overall = None
        best_feasible = None

        history = []

        # ================================================
        # A. FUNGSI INTERNAL PENCATATAN EVALUASI
        # ================================================

        def evaluate_and_record(chromosome):

            nonlocal evaluations
            nonlocal feasible_count
            nonlocal best_overall
            nonlocal best_feasible

            individual = self.evaluate_individual(
                chromosome
            )

            evaluations += 1

            # Menyimpan objective paling kecil,
            # terlepas dari status feasible
            if (
                best_overall is None
                or individual["objective"]
                < best_overall["objective"]
            ):
                best_overall = individual

            # Menyimpan feasible terbaik
            if individual["feasible"]:

                feasible_count += 1

                if (
                    best_feasible is None
                    or individual["objective"]
                    < best_feasible["objective"]
                ):
                    best_feasible = individual

            # Menggunakan feasible terbaik jika ada
            if best_feasible is not None:
                best_display = best_feasible
            else:
                best_display = best_overall

            history.append({
                "evaluasi": evaluations,
                "generasi": generation,
                "objective": individual["objective"],
                "feasible": individual["feasible"],
                "best_objective": (
                    best_display["objective"]
                ),
                "best_feasible_objective": (
                    best_feasible["objective"]
                    if best_feasible is not None
                    else ""
                ),
                "total_biaya": (
                    individual["result"]["total_biaya"]
                ),
                "total_penalti": (
                    individual["result"]["total_penalti"]
                ),
                "jumlah_unassigned": len(
                    individual["result"]["unassigned"]
                )
            })

            if (
                evaluations == 1
                or evaluations % log_every == 0
                or evaluations == max_evaluations
            ):

                print(
                    f"Evaluasi {evaluations:5d}/"
                    f"{max_evaluations} | "
                    f"Generasi {generation:4d} | "
                    f"Objective: "
                    f"{individual['objective']:12.2f} | "
                    f"Best: "
                    f"{best_display['objective']:12.2f} | "
                    f"Feasible: {individual['feasible']}"
                )

            return individual

        # ================================================
        # B. INISIALISASI POPULASI
        # ================================================

        print("-" * 70)
        print("INISIALISASI POPULASI")
        print("-" * 70)

        for _ in range(self.population_size):

            chromosome = self.random_chromosome()

            individual = evaluate_and_record(
                chromosome
            )

            population.append(individual)

        # ================================================
        # C. LOOP EVOLUSI
        # ================================================

        while evaluations < max_evaluations:

            generation += 1

            # Mengurutkan populasi
            population.sort(
                key=self.ranking
            )

            # --------------------------------------------
            # C1. ELITISM
            # --------------------------------------------

            next_population = population[
                :self.elite_size
            ].copy()

            # --------------------------------------------
            # C2. SELECTION + CROSSOVER + MUTATION
            # --------------------------------------------

            while (
                len(next_population)
                < self.population_size
                and evaluations < max_evaluations
            ):

                # Memilih dua induk
                parent1 = (
                    self.operators.tournament_selection(
                        population,
                        self.tournament_size
                    )
                )

                parent2 = (
                    self.operators.tournament_selection(
                        population,
                        self.tournament_size
                    )
                )

                # ----------------------------------------
                # CROSSOVER
                # ----------------------------------------

                if self.rng.random() < self.crossover_rate:

                    child1, child2 = (
                        self.operators.order_crossover(
                            parent1,
                            parent2
                        )
                    )

                else:

                    # Menyalin induk tanpa crossover
                    child1 = Chromosome(
                        parent1.genes.copy()
                    )

                    child2 = Chromosome(
                        parent2.genes.copy()
                    )

                # ----------------------------------------
                # MUTATION
                # ----------------------------------------

                if self.rng.random() < self.mutation_rate:

                    child1 = (
                        self.operators.swap_mutation(
                            child1
                        )
                    )

                if self.rng.random() < self.mutation_rate:

                    child2 = (
                        self.operators.swap_mutation(
                            child2
                        )
                    )

                # ----------------------------------------
                # EVALUASI ANAK
                # ----------------------------------------

                for child in (child1, child2):

                    if (
                        len(next_population)
                        >= self.population_size
                        or evaluations >= max_evaluations
                    ):
                        break

                    individual = evaluate_and_record(
                        child
                    )

                    next_population.append(
                        individual
                    )

            # Populasi terakhir bisa tidak lengkap
            # jika batas evaluasi tercapai.
            population = next_population

        # ================================================
        # D. MEMILIH HASIL AKHIR
        # ================================================

        if best_feasible is not None:

            selected = best_feasible
            selected_type = "Best Feasible"

        else:

            selected = best_overall
            selected_type = "Best Overall (Infeasible)"

        return {
            "best_individual": selected,
            "best_overall": best_overall,
            "best_feasible": best_feasible,
            "selected_type": selected_type,
            "evaluations": evaluations,
            "generations": generation,
            "feasible_count": feasible_count,
            "history": history,
            "population": population
        }


# ============================================================
# 6. MENYIMPAN HISTORY CSV
# ============================================================

def save_history(history, filepath):

    if not history:
        return

    columns = [
        "evaluasi",
        "generasi",
        "objective",
        "feasible",
        "best_objective",
        "best_feasible_objective",
        "total_biaya",
        "total_penalti",
        "jumlah_unassigned"
    ]

    with filepath.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=columns
        )

        writer.writeheader()
        writer.writerows(history)


# ============================================================
# 7. MENYIMPAN SOLUSI JSON
# ============================================================

def save_solution(result, filepath, metadata):

    individual = result["best_individual"]

    solution = individual["result"]

    vehicle_results = {}

    for name, info in solution["vehicles"].items():

        vehicle_data = {
            "rute": info["rute"],
            "muatan": info["muatan"],
            "objective": info["objective"],
            "feasible": info["feasible"],
            "digunakan": info["digunakan"]
        }

        if info["digunakan"]:

            simulation = (
                info["detail_fitness"]["simulasi"]
            )

            vehicle_data["total_jarak"] = (
                simulation["total_jarak"]
            )

            vehicle_data["jumlah_stasiun"] = (
                simulation["jumlah_stasiun"]
            )

            vehicle_data["total_terlambat"] = (
                simulation["total_terlambat"]
            )

            vehicle_data["detail"] = simulation["detail"]

        vehicle_results[name] = vehicle_data

    payload = {
        "metadata": metadata,
        "selected_type": result["selected_type"],
        "evaluations": result["evaluations"],
        "generations": result["generations"],
        "feasible_count": result["feasible_count"],
        "chromosome": (
            individual["chromosome"].genes
        ),
        "objective": individual["objective"],
        "feasible": individual["feasible"],
        "total_biaya": solution["total_biaya"],
        "total_penalti": solution["total_penalti"],
        "unassigned": solution["unassigned"],
        "repair_summary": solution["repair_summary"],
        "vehicles": vehicle_results
    }

    with filepath.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            payload,
            file,
            indent=4,
            ensure_ascii=False
        )


# ============================================================
# 8. GRAFIK KONVERGENSI
# ============================================================

def plot_convergence(history, filepath):

    x = [
        item["evaluasi"]
        for item in history
    ]

    y = [
        item["best_objective"]
        for item in history
    ]

    plt.figure(figsize=(10, 5))

    plt.plot(
        x,
        y,
        linewidth=2,
        label="Best Objective"
    )

    plt.xlabel("Jumlah Evaluasi")
    plt.ylabel("Nilai Objective")

    plt.title(
        "Konvergensi Genetic Algorithm"
    )

    plt.grid(
        True,
        alpha=0.3
    )

    plt.legend()
    plt.tight_layout()

    plt.savefig(
        filepath,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# ============================================================
# 9. PROGRAM UTAMA
# ============================================================

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Genetic Algorithm HF-EVRPTW-PC"
    )

    parser.add_argument(
        "--dataset",
        type=str,
        default=None
    )

    parser.add_argument(
        "--evaluations",
        type=int,
        default=config.MAX_EVALUATIONS
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=config.GA_SEED
    )

    parser.add_argument(
        "--log-every",
        type=int,
        default=10
    )

    args = parser.parse_args()

    # --------------------------------------------
    # FOLDER
    # --------------------------------------------

    project_folder = (
        Path(__file__).resolve().parent.parent
    )

    data_folder = project_folder / "data"
    results_folder = project_folder / "results"
    figures_folder = project_folder / "figures"

    results_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    figures_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------
    # DATASET
    # --------------------------------------------

    if args.dataset:

        customer_file = Path(args.dataset)

        if not customer_file.is_file():
            customer_file = data_folder / args.dataset

    else:

        files = list(
            data_folder.glob("customers_seed_*.csv")
        )

        if not files:
            raise FileNotFoundError(
                "Dataset pelanggan tidak ditemukan."
            )

        customer_file = max(
            files,
            key=lambda f: f.stat().st_mtime_ns
        )

    if not customer_file.is_file():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {customer_file}"
        )

    vehicle_file = data_folder / "vehicles.csv"

    instance = Instance.from_csv(
        customer_file=customer_file,
        vehicle_file=vehicle_file
    )

    # --------------------------------------------
    # MEMBUAT GA
    # --------------------------------------------

    ga = GeneticAlgorithm(
        instance=instance,
        seed=args.seed,
        population_size=config.POPULATION_SIZE,
        elite_size=config.ELITE_SIZE,
        tournament_size=config.TOURNAMENT_SIZE,
        crossover_rate=config.CROSSOVER_RATE,
        mutation_rate=config.MUTATION_RATE
    )

    print("=" * 70)
    print("GENETIC ALGORITHM - HF-EVRPTW-PC")
    print("=" * 70)

    print("Dataset        :", customer_file.name)
    print("Seed           :", args.seed)
    print("Population     :", config.POPULATION_SIZE)
    print("Elite          :", config.ELITE_SIZE)
    print("Tournament     :", config.TOURNAMENT_SIZE)
    print("Crossover rate :", config.CROSSOVER_RATE)
    print("Mutation rate  :", config.MUTATION_RATE)
    print("Evaluations    :", args.evaluations)
    print("Decoder        :", config.DECODER_MODE)
    print("Repair         :", config.REPAIR_ENABLED)

    # --------------------------------------------
    # MENJALANKAN ALGORITMA
    # --------------------------------------------

    result = ga.run(
        max_evaluations=args.evaluations,
        log_every=args.log_every
    )

    # --------------------------------------------
    # NAMA FILE
    # --------------------------------------------

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    run_name = (
        f"ga_{customer_file.stem}"
        f"_seed_{args.seed}"
        f"_eval_{args.evaluations}"
        f"_{timestamp}"
    )

    history_file = (
        results_folder / f"{run_name}_history.csv"
    )

    solution_file = (
        results_folder / f"{run_name}_best.json"
    )

    convergence_file = (
        figures_folder / f"{run_name}_convergence.png"
    )

    # --------------------------------------------
    # MENYIMPAN OUTPUT
    # --------------------------------------------

    save_history(
        result["history"],
        history_file
    )

    plot_convergence(
        result["history"],
        convergence_file
    )

    metadata = {
        "dataset": customer_file.name,
        "seed": args.seed,
        "population_size": config.POPULATION_SIZE,
        "elite_size": config.ELITE_SIZE,
        "tournament_size": config.TOURNAMENT_SIZE,
        "crossover_rate": config.CROSSOVER_RATE,
        "mutation_rate": config.MUTATION_RATE,
        "decoder_mode": config.DECODER_MODE,
        "repair_enabled": config.REPAIR_ENABLED
    }

    save_solution(
        result,
        solution_file,
        metadata
    )

    # --------------------------------------------
    # RINGKASAN
    # --------------------------------------------

    best = result["best_individual"]
    solution = best["result"]

    print("=" * 70)
    print("HASIL AKHIR GENETIC ALGORITHM")
    print("=" * 70)

    print(
        "Evaluasi        :",
        result["evaluations"]
    )

    print(
        "Generasi        :",
        result["generations"]
    )

    print(
        "Jumlah feasible :",
        result["feasible_count"]
    )

    print(
        "Jenis solusi    :",
        result["selected_type"]
    )

    print(
        "Best objective  :",
        f'{best["objective"]:.2f}'
    )

    print(
        "Feasible        :",
        best["feasible"]
    )

    print(
        "Kromosom        :",
        best["chromosome"].genes
    )

    print(
        "Unassigned      :",
        solution["unassigned"]
    )

    print("-" * 70)

    for name, info in solution["vehicles"].items():

        print(
            f"{name}: {info['rute']} | "
            f"Objective: {info['objective']:.2f} | "
            f"Feasible: {info['feasible']}"
        )

    print("-" * 70)

    print("History  :", history_file)
    print("JSON     :", solution_file)
    print("Grafik   :", convergence_file)

    # --------------------------------------------
    # PETA DARI HASIL GA YANG SAMA
    # --------------------------------------------

    from .peta_rute import gambar_peta

    gambar_peta(
        instance=instance,
        hasil=solution,
        nama_dataset=customer_file.name
    )
