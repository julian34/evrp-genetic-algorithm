
# ============================================================
# PENGUJIAN DECODER
# ============================================================

import unittest

from src.model import (
    Depot,
    Customer,
    Vehicle,
    Instance
)

from src.chromosome import Chromosome
from src.decoder import Decoder

class TestDecoder(unittest.TestCase):

    # --------------------------------------------------------
    # 1. DATA CONTOH UNTUK PENGUJIAN
    # --------------------------------------------------------

    def setUp(self):

        depot = Depot(
            x=0,
            y=0,
            buka=480,
            tutup=840
        )

        # Dua pelanggan dengan time window ketat
        customers = [
            Customer(
                id=1,
                x=2,
                y=0,
                q=4,
                a="08:00",
                b="08:12"
            ),

            Customer(
                id=2,
                x=3,
                y=0,
                q=5,
                a="08:00",
                b="08:12"
            )
        ]

        vehicles = [
            Vehicle(
                name="V1",
                Q=30,
                B=100,
                h=1.0,
                cv=30
            ),

            Vehicle(
                name="V2",
                Q=25,
                B=100,
                h=1.0,
                cv=25
            )
        ]

        self.instance = Instance(
            depot=depot,
            customers=customers,
            stations=[],
            vehicles=vehicles
        )

        self.chromosome = Chromosome([1, 2])

    # --------------------------------------------------------
    # 2. TEST FIRST-FIT
    # --------------------------------------------------------

    def test_first_fit(self):

        decoder = Decoder(
            self.instance,
            mode="first_fit"
        )

        hasil = decoder.decode(
            self.chromosome
        )

        # First-Fit memasukkan keduanya ke V1
        self.assertEqual(
            [c.id for c in hasil["routes"]["V1"]],
            [1, 2]
        )

        self.assertEqual(
            hasil["routes"]["V2"],
            []
        )

    # --------------------------------------------------------
    # 3. TEST FEASIBILITY-AWARE
    # --------------------------------------------------------

    def test_feasibility_decoder(self):

        decoder = Decoder(
            self.instance,
            mode="feasibility"
        )

        hasil = decoder.decode(
            self.chromosome
        )

        # Setiap pelanggan harus terlayani
        ids = []

        for rute in hasil["routes"].values():
            ids.extend(c.id for c in rute)

        self.assertEqual(
            sorted(ids),
            [1, 2]
        )

        # Tidak ada pelanggan yang belum ditugaskan
        self.assertEqual(
            len(hasil["unassigned"]),
            0
        )

        # Setiap rute aktif harus feasible
        for vehicle in self.instance.vehicles:

            rute = hasil["routes"][vehicle.name]

            if rute:

                simulasi = decoder.simulator.simulate(
                    vehicle,
                    rute
                )

                self.assertTrue(
                    simulasi["feasible"]
                )

    # --------------------------------------------------------
    # 4. TEST KROMOSOM TIDAK VALID
    # --------------------------------------------------------

    def test_invalid_chromosome(self):

        decoder = Decoder(
            self.instance,
            mode="feasibility"
        )

        chromosome = Chromosome([1, 1])

        with self.assertRaises(ValueError):
            decoder.decode(chromosome)

if __name__ == "__main__":
    unittest.main()