
# ============================================================
# BEST FEASIBLE INSERTION REPAIR
# Proyek: HF-EVRPTW-PC
#
# Tujuan:
# Menempatkan pelanggan yang belum ditugaskan
# ke posisi feasible dengan tambahan biaya terkecil.
# ============================================================

from .evaluation import RouteSimulator


class InsertionRepair:

    # --------------------------------------------------------
    # 1. KONSTRUKTOR
    # --------------------------------------------------------

    def __init__(self, instance):

        self.instance = instance

        # Simulator yang sama dengan komponen lainnya
        self.simulator = RouteSimulator(instance)

    # --------------------------------------------------------
    # 2. MENCARI PENYISIPAN TERBAIK
    # --------------------------------------------------------

    def cari_penyisipan(self, customer, routes, loads):

        kandidat_terbaik = None
        jumlah_kandidat = 0
        jumlah_feasible = 0

        # Memeriksa setiap kendaraan
        for indeks_kendaraan, vehicle in enumerate(
            self.instance.vehicles
        ):

            nama = vehicle.name
            rute_lama = routes[nama]

            # --------------------------------------------
            # A. PEMERIKSAAN KAPASITAS
            # --------------------------------------------

            muatan_baru = loads[nama] + customer.q

            if muatan_baru > vehicle.Q:
                continue

            # --------------------------------------------
            # B. MENGHITUNG BIAYA RUTE LAMA
            # --------------------------------------------

            if len(rute_lama) == 0:

                # Kendaraan belum digunakan
                biaya_lama = 0.0

            else:

                simulasi_lama = self.simulator.simulate(
                    vehicle,
                    rute_lama
                )

                # Repair ini hanya bekerja pada
                # rute awal yang feasible
                if not simulasi_lama["feasible"]:
                    raise ValueError(
                        f"Rute awal {nama} tidak feasible. "
                        "Gunakan DECODER_MODE='feasibility'."
                    )

                biaya_lama = simulasi_lama["total_biaya"]

            # --------------------------------------------
            # C. MENCOBA SEMUA POSISI
            # --------------------------------------------

            for posisi in range(len(rute_lama) + 1):

                # Membuat salinan rute
                rute_baru = rute_lama.copy()

                # Menyisipkan pelanggan
                rute_baru.insert(
                    posisi,
                    customer
                )

                jumlah_kandidat += 1

                # ----------------------------------------
                # D. SIMULASI RUTE BARU
                # ----------------------------------------

                simulasi_baru = self.simulator.simulate(
                    vehicle,
                    rute_baru
                )

                # Kandidat ditolak jika tidak feasible
                if not simulasi_baru["feasible"]:
                    continue

                jumlah_feasible += 1

                # ----------------------------------------
                # E. MENGHITUNG TAMBAHAN BIAYA
                # ----------------------------------------

                biaya_baru = simulasi_baru["total_biaya"]

                tambahan_biaya = (
                    biaya_baru - biaya_lama
                )

                kandidat = {
                    "vehicle": vehicle,
                    "vehicle_index": indeks_kendaraan,
                    "posisi": posisi,
                    "rute": rute_baru,
                    "muatan": muatan_baru,
                    "tambahan_biaya": tambahan_biaya,
                    "simulasi": simulasi_baru
                }

                # ----------------------------------------
                # F. MEMILIH KANDIDAT TERBAIK
                # ----------------------------------------

                if kandidat_terbaik is None:

                    kandidat_terbaik = kandidat

                else:

                    # Perbandingan deterministik:
                    # 1. Tambahan biaya terkecil
                    # 2. Indeks kendaraan terkecil
                    # 3. Posisi penyisipan terkecil

                    kunci_baru = (
                        kandidat["tambahan_biaya"],
                        kandidat["vehicle_index"],
                        kandidat["posisi"]
                    )

                    kunci_terbaik = (
                        kandidat_terbaik["tambahan_biaya"],
                        kandidat_terbaik["vehicle_index"],
                        kandidat_terbaik["posisi"]
                    )

                    if kunci_baru < kunci_terbaik:
                        kandidat_terbaik = kandidat

        return {
            "terbaik": kandidat_terbaik,
            "jumlah_kandidat": jumlah_kandidat,
            "jumlah_feasible": jumlah_feasible
        }

    # --------------------------------------------------------
    # 3. MEMPERBAIKI HASIL DECODER
    # --------------------------------------------------------

    def repair(self, decoded):

        # Salin struktur rute agar tidak mengubah
        # dictionary asli dari Decoder
        routes = {
            nama: list(rute)
            for nama, rute in decoded["routes"].items()
        }

        loads = decoded["loads"].copy()

        # Pelanggan yang belum ditugaskan
        unassigned_awal = list(decoded["unassigned"])

        # Menyimpan pelanggan yang tetap gagal
        unassigned_akhir = []

        # Riwayat tindakan repair
        repair_history = []

        # Statistik
        total_kandidat = 0
        total_kandidat_feasible = 0

        # ================================================
        # MEMPROSES SETIAP PELANGGAN UNASSIGNED
        # ================================================

        for customer in unassigned_awal:

            pencarian = self.cari_penyisipan(
                customer,
                routes,
                loads
            )

            total_kandidat += (
                pencarian["jumlah_kandidat"]
            )

            total_kandidat_feasible += (
                pencarian["jumlah_feasible"]
            )

            terbaik = pencarian["terbaik"]

            # --------------------------------------------
            # A. JIKA TIDAK DITEMUKAN POSISI FEASIBLE
            # --------------------------------------------

            if terbaik is None:

                unassigned_akhir.append(customer)

                repair_history.append({
                    "customer_id": customer.id,
                    "berhasil": False,
                    "vehicle": None,
                    "posisi": None,
                    "tambahan_biaya": None,
                    "jumlah_kandidat": (
                        pencarian["jumlah_kandidat"]
                    ),
                    "jumlah_feasible": 0
                })

                continue

            # --------------------------------------------
            # B. MEMASUKKAN PELANGGAN
            # --------------------------------------------

            vehicle = terbaik["vehicle"]
            nama = vehicle.name

            routes[nama] = terbaik["rute"]
            loads[nama] = terbaik["muatan"]

            repair_history.append({
                "customer_id": customer.id,
                "berhasil": True,
                "vehicle": nama,
                "posisi": terbaik["posisi"],
                "tambahan_biaya": (
                    terbaik["tambahan_biaya"]
                ),
                "jumlah_kandidat": (
                    pencarian["jumlah_kandidat"]
                ),
                "jumlah_feasible": (
                    pencarian["jumlah_feasible"]
                )
            })

        # ================================================
        # HASIL PERBAIKAN
        # ================================================

        return {
            "routes": routes,
            "loads": loads,
            "unassigned": unassigned_akhir,

            "repair_history": repair_history,

            "repair_summary": {
                "unassigned_awal": len(unassigned_awal),
                "unassigned_akhir": len(unassigned_akhir),
                "berhasil_dimasukkan": (
                    len(unassigned_awal)
                    - len(unassigned_akhir)
                ),
                "kandidat_diuji": total_kandidat,
                "kandidat_feasible": (
                    total_kandidat_feasible
                )
            }
        }
