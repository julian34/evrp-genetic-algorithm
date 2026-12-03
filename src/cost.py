
# ============================================================
# COST CALCULATOR
# ============================================================

from . import config


class CostCalculator:

    def calculate(
        self,
        vehicle,
        total_jarak,
        total_energi,
        digunakan=True
    ):

        # Kendaraan tidak digunakan
        if not digunakan:

            return {
                "biaya_jarak": 0.0,
                "biaya_energi": 0.0,
                "biaya_kendaraan": 0.0,
                "biaya_sopir": 0.0,
                "total_biaya": 0.0
            }

        # Biaya perjalanan
        biaya_jarak = (
            total_jarak
            * config.DISTANCE_COST
        )

        # Biaya konsumsi energi
        biaya_energi = (
            total_energi
            * config.ENERGY_COST
        )

        # Biaya tetap kendaraan
        biaya_kendaraan = vehicle.cv

        # Biaya tetap sopir
        biaya_sopir = (
            config.DRIVER_COST_PER_TRIP
        )

        # Total biaya perjalanan
        total_biaya = (
            biaya_jarak
            + biaya_energi
            + biaya_kendaraan
            + biaya_sopir
        )

        return {
            "biaya_jarak": biaya_jarak,
            "biaya_energi": biaya_energi,
            "biaya_kendaraan": biaya_kendaraan,
            "biaya_sopir": biaya_sopir,
            "total_biaya": total_biaya
        }
