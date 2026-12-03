
# ============================================================
# UNIT TEST GENETIC ALGORITHM OPERATORS
# ============================================================

import random
import unittest

from src.chromosome import Chromosome
from src.ga_operators import GAOperators


class TestGAOperators(unittest.TestCase):

    def setUp(self):

        self.rng = random.Random(42)

        self.operators = GAOperators(
            self.rng
        )

        self.ids = list(range(1, 21))

    # --------------------------------------------------------
    # TEST 1. ORDER CROSSOVER
    # --------------------------------------------------------

    def test_order_crossover(self):

        parent1 = Chromosome(
            self.ids
        )

        parent2 = Chromosome(
            list(reversed(self.ids))
        )

        child1, child2 = (
            self.operators.order_crossover(
                parent1,
                parent2
            )
        )

        self.assertTrue(
            child1.is_valid(self.ids)
        )

        self.assertTrue(
            child2.is_valid(self.ids)
        )

        self.assertEqual(
            len(child1.genes),
            20
        )

        self.assertEqual(
            len(child2.genes),
            20
        )

    # --------------------------------------------------------
    # TEST 2. SWAP MUTATION
    # --------------------------------------------------------

    def test_swap_mutation(self):

        chromosome = Chromosome(
            self.ids
        )

        mutated = (
            self.operators.swap_mutation(
                chromosome
            )
        )

        # Jumlah gen tetap
        self.assertEqual(
            len(mutated.genes),
            20
        )

        # Semua ID masih tersedia
        self.assertTrue(
            mutated.is_valid(self.ids)
        )

        # Mutation tidak mengubah parent asli
        self.assertEqual(
            chromosome.genes,
            self.ids
        )

        # Dua posisi ditukar, sehingga hasil berbeda
        self.assertNotEqual(
            mutated.genes,
            chromosome.genes
        )

    # --------------------------------------------------------
    # TEST 3. TOURNAMENT SELECTION
    # --------------------------------------------------------

    def test_tournament_selection(self):

        chromosome_a = Chromosome([1, 2, 3])
        chromosome_b = Chromosome([3, 2, 1])

        population = [
            {
                "chromosome": chromosome_a,
                "objective": 100,
                "feasible": True
            },
            {
                "chromosome": chromosome_b,
                "objective": 50,
                "feasible": False
            }
        ]

        # Tournament size 2 mengambil
        # kedua individu dalam populasi ini.
        selected = (
            self.operators.tournament_selection(
                population,
                tournament_size=2
            )
        )

        # Feasible diprioritaskan
        self.assertEqual(
            selected.genes,
            chromosome_a.genes
        )

    # --------------------------------------------------------
    # TEST 4. CROSSOVER TIDAK MERUSAK PARENT
    # --------------------------------------------------------

    def test_parents_not_modified(self):

        parent1 = Chromosome(
            self.ids
        )

        parent2 = Chromosome(
            list(reversed(self.ids))
        )

        original1 = parent1.genes.copy()
        original2 = parent2.genes.copy()

        self.operators.order_crossover(
            parent1,
            parent2
        )

        self.assertEqual(
            parent1.genes,
            original1
        )

        self.assertEqual(
            parent2.genes,
            original2
        )


if __name__ == "__main__":
    unittest.main()
