
# ============================================================
# UNIT TEST - BEST FEASIBLE INSERTION REPAIR
# ============================================================

import unittest

from src.model import (
    Depot,
    Customer,
    Vehicle,
    Instance
)

from src.repair import InsertionRepair


class TestInsertionRepair(unittest.TestCase):

    def setUp(self):

        # Depot buka 08:00 dan tutup 14:00
        depot = Depot(
            x=0,
            y=0,
            buka=480,
            tutup=840
        )

        # P1 berada lebih jauh dari depot
        self.p1 = Customer(
            id=1,
            x=5,
            y=0,
            q=4,
            a="08:00",
            b="09:00"
        )

        # P2 memiliki batas waktu lebih awal
        self.p2 = Customer(
            id=2,
            x=1,
            y=0,
            q=3,
            a="08:00",
            b="08:10"
        )

        self.v1 = Vehicle(
            name="V1",
            Q=10,
            B=100,
            h=1.0,
            cv=30
        )

        self.instance = Instance(
            depot=depot,
            customers=[self.p1, self.p2],
            stations=[],
            vehicles=[self.v1]
        )

        self.repair = InsertionRepair(
            self.instance
        )

    # --------------------------------------------------------
    # TEST 1. PENYISIPAN DI AWAL RUTE
    # --------------------------------------------------------

    def test_insertion_at_beginning(self):

        # Rute awal hanya memiliki P1
        decoded = {
            "routes": {
                "V1": [self.p1]
            },
            "loads": {
                "V1": 4
            },
            "unassigned": [self.p2]
        }

        hasil = self.repair.repair(decoded)

        # P2 harus ditempatkan sebelum P1
        ids = [
            c.id
            for c in hasil["routes"]["V1"]
        ]

        self.assertEqual(ids, [2, 1])

        self.assertEqual(
            len(hasil["unassigned"]),
            0
        )

        self.assertEqual(
            hasil["loads"]["V1"],
            7
        )

        # Rute hasil repair harus feasible
        simulasi = self.repair.simulator.simulate(
            self.v1,
            hasil["routes"]["V1"]
        )

        self.assertTrue(simulasi["feasible"])

        # Repair berhasil memasukkan satu pelanggan
        self.assertEqual(
            hasil["repair_summary"][
                "berhasil_dimasukkan"
            ],
            1
        )

    # --------------------------------------------------------
    # TEST 2. TIDAK MENGUBAH DATA INPUT
    # --------------------------------------------------------

    def test_does_not_modify_original(self):

        decoded = {
            "routes": {
                "V1": [self.p1]
            },
            "loads": {
                "V1": 4
            },
            "unassigned": [self.p2]
        }

        self.repair.repair(decoded)

        # Rute asli tetap berisi P1
        self.assertEqual(
            [c.id for c in decoded["routes"]["V1"]],
            [1]
        )

        self.assertEqual(
            decoded["loads"]["V1"],
            4
        )

    # --------------------------------------------------------
    # TEST 3. PELANGGAN YANG TIDAK MUNGKIN DILAYANI
    # --------------------------------------------------------

    def test_unassigned_remains_if_infeasible(self):

        # Pelanggan harus dilayani sebelum depot buka
        pelanggan_sulit = Customer(
            id=3,
            x=1,
            y=0,
            q=2,
            a="07:00",
            b="07:50"
        )

        decoded = {
            "routes": {
                "V1": [self.p1]
            },
            "loads": {
                "V1": 4
            },
            "unassigned": [pelanggan_sulit]
        }

        hasil = self.repair.repair(decoded)

        self.assertEqual(
            [c.id for c in hasil["unassigned"]],
            [3]
        )

        self.assertEqual(
            hasil["repair_summary"][
                "berhasil_dimasukkan"
            ],
            0
        )

        # Pelanggan tidak boleh dipaksakan masuk
        self.assertEqual(
            [c.id for c in hasil["routes"]["V1"]],
            [1]
        )


if __name__ == "__main__":
    unittest.main()
