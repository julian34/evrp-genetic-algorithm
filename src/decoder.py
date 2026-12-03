
# ============================================================
# DECODER HF-EVRPTW-PC
#
# Metode:
# 1. First-Fit
# 2. Feasibility-Aware Decoder
# ============================================================

from . import config
from .evaluation import RouteSimulator

class Decoder:

    # --------------------------------------------------------
    # 1. KONSTRUKTOR
    # --------------------------------------------------------

    def __init__(self, instance, mode=None):

        # Menyimpan data kendaraan dan pelanggan
        self.instance = instance

        # Mengambil metode dari config.py
        if mode is None:
            mode = config.DECODER_MODE

        # Menyimpan metode yang digunakan
        self.mode = mode

        # Memastikan nama metode benar
        if self.mode not in ("first_fit", "feasibility"):
            raise ValueError(
                "Mode Decoder harus 'first_fit' "
                "atau 'feasibility'."
            )

        # Membuat simulator rute
        self.simulator = RouteSimulator(instance)

    # --------------------------------------------------------
    # 2. MENYIAPKAN DATA
    # --------------------------------------------------------

    def siapkan_data(self):

        # Menghubungkan ID dengan objek pelanggan
        customer_by_id = {
            customer.id: customer
            for customer in self.instance.customers
        }

        # List pelanggan untuk setiap kendaraan
        routes = {
            vehicle.name: []
            for vehicle in self.instance.vehicles
        }

        # Muatan awal setiap kendaraan
        loads = {
            vehicle.name: 0
            for vehicle in self.instance.vehicles
        }

        return customer_by_id, routes, loads

    # --------------------------------------------------------
    # 3. DECODER FIRST-FIT
    # --------------------------------------------------------

    def decode_first_fit(self, chromosome):

        customer_by_id, routes, loads = (
            self.siapkan_data()
        )

        unassigned = []

        for customer_id in chromosome.genes:

            if customer_id not in customer_by_id:
                raise ValueError(
                    f"Pelanggan {customer_id} tidak ada."
                )

            customer = customer_by_id[customer_id]

            assigned = False

            for vehicle in self.instance.vehicles:

                new_load = (
                    loads[vehicle.name] + customer.q
                )

                # Hanya memeriksa kapasitas
                if new_load <= vehicle.Q:

                    routes[vehicle.name].append(
                        customer
                    )

                    loads[vehicle.name] = new_load

                    assigned = True
                    break

            if not assigned:
                unassigned.append(customer)

        return {
            "routes": routes,
            "loads": loads,
            "unassigned": unassigned
        }

    # --------------------------------------------------------
    # 4. FEASIBILITY-AWARE DECODER
    # --------------------------------------------------------

    def decode_feasibility(self, chromosome):

        customer_by_id, routes, loads = (
            self.siapkan_data()
        )

        unassigned = []

        # Menyimpan hasil simulasi rute aktif
        route_results = {}

        # ====================================================
        # MEMPROSES PELANGGAN SESUAI KROMOSOM
        # ====================================================

        for customer_id in chromosome.genes:

            if customer_id not in customer_by_id:
                raise ValueError(
                    f"Pelanggan {customer_id} tidak ada."
                )

            customer = customer_by_id[customer_id]

            # Menyimpan kandidat penempatan
            kandidat = []

            # =================================================
            # A. MENCOBA SETIAP KENDARAAN
            # =================================================

            for index, vehicle in enumerate(
                self.instance.vehicles
            ):

                nama = vehicle.name

                # Memeriksa kapasitas terlebih dahulu
                new_load = loads[nama] + customer.q

                if new_load > vehicle.Q:
                    continue

                # Membuat rute percobaan
                calon_rute = (
                    routes[nama] + [customer]
                )

                # Simulasi calon rute
                hasil_simulasi = (
                    self.simulator.simulate(
                        vehicle,
                        calon_rute
                    )
                )

                # Jika rute tidak feasible,
                # jangan gunakan kandidat ini
                if not hasil_simulasi["feasible"]:
                    continue

                # =============================================
                # B. MENGHITUNG TAMBAHAN BIAYA
                # =============================================

                biaya_baru = (
                    hasil_simulasi["total_biaya"]
                )

                # Biaya rute sebelum pelanggan ditambahkan
                if nama in route_results:

                    biaya_lama = (
                        route_results[nama]["total_biaya"]
                    )

                else:
                    biaya_lama = 0.0

                tambahan_biaya = (
                    biaya_baru - biaya_lama
                )

                # Menyimpan kandidat feasible
                kandidat.append({
                    "vehicle": vehicle,
                    "index": index,
                    "rute": calon_rute,
                    "load": new_load,
                    "simulasi": hasil_simulasi,
                    "tambahan_biaya": tambahan_biaya
                })

            # =================================================
            # C. MEMILIH KANDIDAT TERBAIK
            # =================================================

            if kandidat:

                # Pilih tambahan biaya paling kecil
                # Jika sama, utamakan urutan kendaraan
                kandidat.sort(
                    key=lambda k: (
                        k["tambahan_biaya"],
                        k["index"]
                    )
                )

                terbaik = kandidat[0]

                nama = terbaik["vehicle"].name

                # Memasukkan pelanggan ke kendaraan
                routes[nama] = terbaik["rute"]

                # Memperbarui muatan
                loads[nama] = terbaik["load"]

                # Menyimpan hasil simulasi terbaru
                route_results[nama] = (
                    terbaik["simulasi"]
                )

            else:

                # Tidak ada kendaraan feasible
                unassigned.append(customer)

        # ====================================================
        # D. MENGEMBALIKAN HASIL
        # ====================================================

        return {
            "routes": routes,
            "loads": loads,
            "unassigned": unassigned
        }

    # --------------------------------------------------------
    # 5. METHOD UTAMA DECODER
    # --------------------------------------------------------

    def decode(self, chromosome):

        # Memeriksa ID pelanggan yang seharusnya ada
        customer_ids = [
            c.id for c in self.instance.customers
        ]

        # Memastikan kromosom valid
        if not chromosome.is_valid(customer_ids):
            raise ValueError(
                "Kromosom tidak valid."
            )

        # Memilih metode sesuai konfigurasi
        if self.mode == "first_fit":

            return self.decode_first_fit(chromosome)

        elif self.mode == "feasibility":

            return self.decode_feasibility(chromosome)

# ============================================================
# AKHIR FILE
# ============================================================