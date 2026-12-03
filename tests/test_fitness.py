
# ================================================
# PENGUJIAN FITNESS EVALUATOR
# ================================================

import unittest
from unittest.mock import Mock

from src import config
from src.model import Depot, Customer, Vehicle, Instance
from src.fitness import FitnessEvaluator


class TestFitnessEvaluator(unittest.TestCase):

    def setUp(self):

        # Membuat depot pengujian
        depot = Depot(
            x=0,
            y=0,
            buka=480,
            tutup=840
        )

        # Membuat satu pelanggan pengujian
        self.customer = Customer(
            id=1,
            x=2,
            y=6,
            q=4,
            a="08:30",
            b="10:00"
        )

        # Membuat kendaraan pengujian
        self.vehicle = Vehicle(
            name="V1",
            Q=30,
            B=60,
            h=1.2,
            cv=30
        )

        # Membuat instance
        instance = Instance(
            depot=depot,
            customers=[self.customer],
            stations=[],
            vehicles=[self.vehicle]
        )

        # Membuat evaluator
        self.evaluator = FitnessEvaluator(instance)

    def test_fitness_tanpa_pelanggaran(self):

        # Hasil simulasi buatan untuk menguji
        # rumus fitness secara terpisah
        hasil_simulasi = {
            "total_biaya": 50.0,
            "total_muatan": 4,
            "total_terlambat": 0,
            "kembali_depot": True,
            "waktu_akhir": 600,
            "pelanggan_terlayani": [1],
            "kekurangan_baterai": 0.0,
            "feasible": True
        }

        self.evaluator.simulator.simulate = Mock(
            return_value=hasil_simulasi
        )

        hasil = self.evaluator.evaluate_route(
            self.vehicle,
            [self.customer]
        )

        self.assertEqual(
            hasil["objective"],
            50.0
        )

        self.assertTrue(hasil["feasible"])

    def test_penalti_keterlambatan(self):

        hasil_simulasi = {
            "total_biaya": 50.0,
            "total_muatan": 4,
            "total_terlambat": 10,
            "kembali_depot": True,
            "waktu_akhir": 600,
            "pelanggan_terlayani": [1],
            "kekurangan_baterai": 0.0,
            "feasible": False
        }

        self.evaluator.simulator.simulate = Mock(
            return_value=hasil_simulasi
        )

        hasil = self.evaluator.evaluate_route(
            self.vehicle,
            [self.customer]
        )

        nilai_diharapkan = (
            50.0 + 10 * config.LATE_PENALTY
        )

        self.assertEqual(
            hasil["objective"],
            nilai_diharapkan
        )

        self.assertFalse(hasil["feasible"])

    def test_penalti_baterai_di_bawah_batas(self):

        # Batas 20% x 60 = 12 kWh, baterai terendah 9 kWh
        # Kekurangan = 3 kWh
        hasil_simulasi = {
            "total_biaya": 50.0,
            "total_muatan": 4,
            "total_terlambat": 0,
            "kembali_depot": True,
            "waktu_akhir": 600,
            "pelanggan_terlayani": [1],
            "kekurangan_baterai": 3.0,
            "feasible": False
        }

        self.evaluator.simulator.simulate = Mock(
            return_value=hasil_simulasi
        )

        hasil = self.evaluator.evaluate_route(
            self.vehicle,
            [self.customer]
        )

        self.assertEqual(
            hasil["penalti_baterai"],
            3.0 * config.BATTERY_PENALTY
        )

        self.assertEqual(
            hasil["objective"],
            50.0 + 3.0 * config.BATTERY_PENALTY
        )

        self.assertFalse(hasil["feasible"])


if __name__ == "__main__":
    unittest.main()
