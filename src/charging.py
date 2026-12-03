
# ================================================
# CHARGING POLICY - LOOK AHEAD
# ================================================

from . import config


class ChargingPolicy:

    def __init__(self, instance):
        self.instance = instance

    # 0. Batas baterai minimum kendaraan (kWh)
    #    E_min = MIN_BATTERY_RATIO x B, misal 20% x 60 = 12 kWh
    @staticmethod
    def batas_minimum(vehicle):

        return config.MIN_BATTERY_RATIO * vehicle.B

    # 1. Menghitung kebutuhan energi perjalanan
    def energi_perjalanan(self, asal, tujuan, vehicle):

        jarak = asal.distance_to(tujuan)

        return jarak * vehicle.h

    # 2. Menghitung energi untuk keluar dari tujuan
    def energi_keluar(self, tujuan, vehicle):

        # Jika tujuan depot, perjalanan sudah selesai
        if tujuan is self.instance.depot:
            return 0.0

        # Setelah melayani pelanggan, kendaraan
        # harus dapat menjangkau depot atau stasiun
        lokasi_aman = (
            [self.instance.depot]
            + self.instance.stations
        )

        kebutuhan = [
            self.energi_perjalanan(
                tujuan, lokasi, vehicle
            )
            for lokasi in lokasi_aman
        ]

        return min(kebutuhan)

    # 3. Memeriksa apakah perjalanan langsung aman
    def perjalanan_langsung_aman(
        self, posisi, tujuan, vehicle, baterai
    ):

        energi_menuju = self.energi_perjalanan(
            posisi, tujuan, vehicle
        )

        energi_setelah = self.energi_keluar(
            tujuan, vehicle
        )

        # Baterai tidak boleh turun di bawah batas minimum
        kebutuhan = (
            energi_menuju
            + energi_setelah
            + self.batas_minimum(vehicle)
        )

        return kebutuhan <= baterai + 1e-9

    # 4. Mencari stasiun dan menentukan pengisian
    def cari_stasiun(
        self, posisi, tujuan, vehicle, baterai
    ):

        kandidat = []

        batas = self.batas_minimum(vehicle)

        for station in self.instance.stations:

            energi_ke_stasiun = self.energi_perjalanan(
                posisi, station, vehicle
            )

            # Stasiun harus bisa dicapai sekarang
            # tanpa baterai turun di bawah batas minimum
            if energi_ke_stasiun + batas > baterai + 1e-9:
                continue

            baterai_tiba = baterai - energi_ke_stasiun

            energi_ke_tujuan = self.energi_perjalanan(
                station, tujuan, vehicle
            )

            energi_keluar = self.energi_keluar(
                tujuan, vehicle
            )

            # Setelah pengisian, kendaraan harus
            # mampu mencapai tujuan dan keluar
            kebutuhan_minimum = (
                energi_ke_tujuan + energi_keluar
            )

            # Kebutuhan + batas minimum harus muat di baterai
            if kebutuhan_minimum + batas > vehicle.B + 1e-9:
                continue

            # Target = kebutuhan + batas minimum + cadangan
            target = min(
                vehicle.B,
                kebutuhan_minimum
                + batas
                + config.CHARGING_RESERVE_KWH
            )

            energi_charge = max(
                0.0,
                target - baterai_tiba
            )

            waktu_charge = (
                energi_charge / config.CHARGING_RATE
            )

            tambahan_jarak = (
                posisi.distance_to(station)
                + station.distance_to(tujuan)
                - posisi.distance_to(tujuan)
            )

            kandidat.append({
                "station": station,
                "energi_charge": energi_charge,
                "waktu_charge": waktu_charge,
                "tambahan_jarak": tambahan_jarak
            })

        if not kandidat:
            return None

        # Memilih detour terkecil
        # Jika sama, pilih waktu charging terkecil
        kandidat.sort(
            key=lambda k: (
                k["tambahan_jarak"],
                k["waktu_charge"],
                k["station"].name
            )
        )

        return kandidat[0]
