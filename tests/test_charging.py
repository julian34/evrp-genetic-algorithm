
# ================================================
# UNIT TEST CHARGING POLICY
# ================================================

import unittest

from src.model import Depot, Customer, Station, Vehicle
from src.charging import ChargingPolicy


class TestChargingPolicy(unittest.TestCase):

    # Membuat data khusus pengujian
    def setUp(self):

        self.depot = Depot(
            x=0,
            y=0,
            buka=480,
            tutup=840
        )

        self.customer = Customer(
            id=1,
            x=20,
            y=0,
            q=4,
            a="08:00",
            b="12:00"
        )

        self.station = Station(
            name="S1",
            x=10,
            y=0
        )

        self.vehicle = Vehicle(
            name="V1",
            Q=30,
            B=30,
            h=1.0,
            cv=30
        )

        # Instance kecil untuk pengujian
        from src.model import Instance

        self.instance = Instance(
            depot=self.depot,
            customers=[self.customer],
            stations=[self.station],
            vehicles=[self.vehicle]
        )

        self.policy = ChargingPolicy(
            self.instance
        )

    # --------------------------------------------
    # TEST 1: KEBUTUHAN ENERGI
    # --------------------------------------------

    def test_energi_perjalanan(self):

        energi = self.policy.energi_perjalanan(
            self.depot,
            self.customer,
            self.vehicle
        )

        self.assertEqual(energi, 20.0)

    # --------------------------------------------
    # TEST 2: BATERAI LANGSUNG TIDAK AMAN
    # --------------------------------------------

    def test_look_ahead(self):

        # Energi menuju pelanggan = 20 kWh
        # Energi pelanggan menuju S1 = 10 kWh
        # Total minimum = 30 kWh
        # Baterai tersedia = 25 kWh

        aman = self.policy.perjalanan_langsung_aman(
            self.depot,
            self.customer,
            self.vehicle,
            baterai=25
        )

        self.assertFalse(aman)

    # --------------------------------------------
    # TEST 3: STASIUN DAPAT DIJANGKAU
    # --------------------------------------------

    def test_cari_stasiun(self):

        rencana = self.policy.cari_stasiun(
            self.depot,
            self.customer,
            self.vehicle,
            baterai=25
        )

        self.assertIsNotNone(rencana)
        self.assertEqual(
            rencana["station"].name,
            "S1"
        )

        # Depot -> S1 = 10 kWh
        # Baterai tiba = 25 - 10 = 15 kWh (>= batas 6 kWh)
        # S1 -> Customer = 10 kWh
        # Customer -> S1 = 10 kWh
        # Kebutuhan minimum = 20 kWh
        # Batas baterai 20% x 30 = 6 kWh
        # Cadangan 5 kWh
        # Target = min(30, 20 + 6 + 5) = 30 kWh
        # Pengisian = 30 - 15 = 15 kWh

        self.assertAlmostEqual(
            rencana["energi_charge"],
            15.0
        )

        self.assertAlmostEqual(
            rencana["waktu_charge"],
            30.0
        )

    # --------------------------------------------
    # TEST 4: STASIUN TIDAK TERJANGKAU
    # --------------------------------------------

    def test_stasiun_tidak_terjangkau(self):

        rencana = self.policy.cari_stasiun(
            self.depot,
            self.customer,
            self.vehicle,
            baterai=5
        )

        self.assertIsNone(rencana)

    # --------------------------------------------
    # TEST 5: BATAS BATERAI MINIMUM 20%
    # --------------------------------------------

    def test_batas_minimum(self):

        # 20% x 30 kWh = 6 kWh
        self.assertAlmostEqual(
            self.policy.batas_minimum(self.vehicle),
            6.0
        )

    def test_look_ahead_dengan_batas_minimum(self):

        # Kebutuhan 20 + 10 = 30 kWh cukup jika batas 0,
        # tetapi dengan batas 6 kWh diperlukan 36 kWh
        aman = self.policy.perjalanan_langsung_aman(
            self.depot,
            self.customer,
            self.vehicle,
            baterai=30
        )

        self.assertFalse(aman)


if __name__ == "__main__":
    unittest.main()
