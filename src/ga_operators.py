
# ============================================================
# GENETIC ALGORITHM OPERATORS
# HF-EVRPTW-PC
# ============================================================

import random

from .chromosome import Chromosome


class GAOperators:

    # --------------------------------------------------------
    # 1. KONSTRUKTOR
    # --------------------------------------------------------

    def __init__(self, rng=None):

        # RNG dibagikan oleh algoritma utama agar
        # seluruh proses dapat direproduksi.
        self.rng = rng if rng is not None else random.Random(0)

    # --------------------------------------------------------
    # 2. TOURNAMENT SELECTION
    # --------------------------------------------------------

    def tournament_selection(self, population, tournament_size):

        if not population:
            raise ValueError("Populasi tidak boleh kosong.")

        if not 1 <= tournament_size <= len(population):
            raise ValueError(
                "Ukuran tournament tidak valid."
            )

        # Memilih sejumlah individu secara acak,
        # tanpa mengambil individu yang sama dua kali.
        peserta = self.rng.sample(
            population,
            tournament_size
        )

        # Prioritas:
        # 1. Individu feasible
        # 2. Objective terkecil
        terbaik = min(
            peserta,
            key=lambda individu: (
                not individu["feasible"],
                individu["objective"]
            )
        )

        return terbaik["chromosome"]

    # --------------------------------------------------------
    # 3. ORDER CROSSOVER (OX)
    # --------------------------------------------------------

    def order_crossover(self, parent1, parent2):

        genes1 = parent1.genes
        genes2 = parent2.genes

        n = len(genes1)

        if n != len(genes2):
            raise ValueError(
                "Panjang kedua induk harus sama."
            )

        if (
            len(set(genes1)) != n
            or len(set(genes2)) != n
            or set(genes1) != set(genes2)
        ):
            raise ValueError(
                "Kedua induk harus merupakan "
                "permutasi pelanggan yang sama."
            )

        if n < 2:
            return (
                Chromosome(genes1),
                Chromosome(genes2)
            )

        # Memilih dua titik potong
        awal, akhir = sorted(
            self.rng.sample(range(n), 2)
        )

        # --------------------------------------------
        # FUNGSI MEMBUAT SATU ANAK
        # --------------------------------------------

        def buat_anak(utama, pasangan):

            anak = [None] * n

            # Menyalin segmen dari induk utama
            anak[awal:akhir + 1] = (
                utama[awal:akhir + 1]
            )

            sudah_ada = set(
                utama[awal:akhir + 1]
            )

            # Membaca induk kedua secara melingkar
            # mulai setelah titik potong kedua
            urutan_baca = [
                pasangan[(akhir + 1 + i) % n]
                for i in range(n)
            ]

            # Mengambil gen yang belum digunakan
            sisa_gen = [
                gene
                for gene in urutan_baca
                if gene not in sudah_ada
            ]

            # Posisi kosong diisi secara melingkar
            posisi_kosong = [
                (akhir + 1 + i) % n
                for i in range(n)
                if anak[(akhir + 1 + i) % n] is None
            ]

            for posisi, gene in zip(
                posisi_kosong,
                sisa_gen
            ):
                anak[posisi] = gene

            return Chromosome(anak)

        child1 = buat_anak(genes1, genes2)
        child2 = buat_anak(genes2, genes1)

        return child1, child2

    # --------------------------------------------------------
    # 4. SWAP MUTATION
    # --------------------------------------------------------

    def swap_mutation(self, chromosome):

        genes = chromosome.genes.copy()

        if len(genes) < 2:
            return Chromosome(genes)

        # Memilih dua posisi berbeda
        posisi1, posisi2 = self.rng.sample(
            range(len(genes)),
            2
        )

        # Menukar kedua pelanggan
        genes[posisi1], genes[posisi2] = (
            genes[posisi2],
            genes[posisi1]
        )

        return Chromosome(genes)
