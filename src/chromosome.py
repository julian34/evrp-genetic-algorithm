
# ====================================================
# CHROMOSOME
# Representasi solusi Genetic Algorithm
# ====================================================

import random


class Chromosome:

    # 1. Konstruktor
    def __init__(self, genes):

        # Menyimpan urutan ID pelanggan
        self.genes = list(genes)

    # 2. Membuat kromosom acak
    @classmethod
    def random(cls, customer_ids, seed):

        # Generator angka acak
        rng = random.Random(seed)

        # Salin ID pelanggan
        genes = list(customer_ids)

        # Acak urutannya
        rng.shuffle(genes)

        # Buat objek Chromosome
        return cls(genes)

    # 3. Memeriksa validitas kromosom
    def is_valid(self, customer_ids):

        # Semua ID yang seharusnya tersedia
        expected = list(customer_ids)

        # Jumlah gen harus sesuai
        if len(self.genes) != len(expected):
            return False

        # Tidak boleh ada ID duplikat
        if len(self.genes) != len(set(self.genes)):
            return False

        # Semua pelanggan harus tercakup
        return set(self.genes) == set(expected)

    # 4. Menampilkan kromosom
    def __str__(self):

        return str(self.genes)


# ====================================================
# PROGRAM PENGUJIAN SEDERHANA
# ====================================================

if __name__ == "__main__":

    ids = [1, 2, 3, 4, 5, 6]

    chromosome = Chromosome.random(
        customer_ids=ids,
        seed=42
    )

    print("Kromosom:", chromosome)
    print("Valid:", chromosome.is_valid(ids))
