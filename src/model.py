
# =====================================================
# MODEL OBJECT-ORIENTED PROGRAMMING
# Proyek: Rute Mobil Listrik
# =====================================================

import csv
from pathlib import Path

from . import config


# =====================================================
# 1. CLASS NODE
# =====================================================

class Node:

    def __init__(self, x, y):

        self.x = x
        self.y = y

    # Menghitung jarak Manhattan
    def distance_to(self, other):

        dx = abs(self.x - other.x)
        dy = abs(self.y - other.y)

        return dx + dy


# =====================================================
# 2. CLASS DEPOT
# =====================================================

class Depot(Node):

    def __init__(self, x, y, buka, tutup):

        # Memanggil konstruktor Node
        super().__init__(x, y)

        self.buka = buka
        self.tutup = tutup


# =====================================================
# 3. CLASS CUSTOMER
# =====================================================

class Customer(Node):

    def __init__(self, id, x, y, q, a, b):

        # Mengambil atribut Node
        super().__init__(x, y)

        self.id = id
        self.q = q
        self.a = a
        self.b = b


# =====================================================
# 4. CLASS STATION
# =====================================================

class Station(Node):

    def __init__(self, name, x, y):

        super().__init__(x, y)

        self.name = name


# =====================================================
# 5. CLASS VEHICLE
# =====================================================

class Vehicle:

    def __init__(self, name, Q, B, h, cv):

        # Nama kendaraan
        self.name = name

        # Kapasitas muatan
        self.Q = Q

        # Kapasitas baterai dalam kWh
        self.B = B

        # Konsumsi energi dalam kWh/km
        self.h = h

        # Biaya penggunaan kendaraan
        self.cv = cv


# =====================================================
# 6. CLASS INSTANCE
# =====================================================

class Instance:

    def __init__(
        self,
        depot,
        customers,
        stations,
        vehicles
    ):

        self.depot = depot
        self.customers = customers
        self.stations = stations
        self.vehicles = vehicles

    # -------------------------------------------------
    # MEMBACA DATA DARI CSV
    # -------------------------------------------------

    @classmethod
    def from_csv(cls, customer_file, vehicle_file):

        customers = []
        vehicles = []
        stations = []

        # ---------------------------------------------
        # A. MEMBACA PELANGGAN
        # ---------------------------------------------

        with open(
            customer_file,
            "r",
            encoding="utf-8",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                customer = Customer(
                    id=int(row["id"]),
                    x=int(row["x"]),
                    y=int(row["y"]),
                    q=int(row["q"]),
                    a=row["a"],
                    b=row["b"]
                )

                customers.append(customer)

        # ---------------------------------------------
        # B. MEMBACA KENDARAAN
        # ---------------------------------------------

        with open(
            vehicle_file,
            "r",
            encoding="utf-8",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                vehicle = Vehicle(
                    name=row["name"],
                    Q=int(row["Q"]),
                    B=float(row["B"]),
                    h=float(row["h"]),
                    cv=float(row["cv"])
                )

                vehicles.append(vehicle)

        # ---------------------------------------------
        # C. MEMBUAT DEPOT DARI CONFIG
        # ---------------------------------------------

        depot = Depot(
            x=config.DEPOT_X,
            y=config.DEPOT_Y,
            buka=config.DEPOT_OPEN,
            tutup=config.DEPOT_CLOSE
        )

        # ---------------------------------------------
        # D. MEMBUAT STASIUN DARI CONFIG
        # ---------------------------------------------

        for i, posisi in enumerate(config.STATIONS):

            station = Station(
                name=f"S{i + 1}",
                x=posisi[0],
                y=posisi[1]
            )

            stations.append(station)

        # ---------------------------------------------
        # E. MENGEMBALIKAN INSTANCE
        # ---------------------------------------------

        return cls(
            depot=depot,
            customers=customers,
            stations=stations,
            vehicles=vehicles
        )


# =====================================================
# 7. PROGRAM UTAMA UNTUK PENGUJIAN
# =====================================================

if __name__ == "__main__":

    # Menentukan folder proyek
    folder_project = Path(__file__).resolve().parent.parent
    folder_data = folder_project / "data"

    # Mencari CSV pelanggan
    daftar_csv = list(
        folder_data.glob("customers_seed_*.csv")
    )

    if not daftar_csv:
        raise FileNotFoundError(
            "Dataset pelanggan belum dibuat."
        )

    # Mengambil dataset terakhir dimodifikasi
    customer_file = max(
        daftar_csv,
        key=lambda f: f.stat().st_mtime_ns
    )

    # File kendaraan
    vehicle_file = folder_data / "vehicles.csv"

    # Membuat instance dari CSV
    instance = Instance.from_csv(
        customer_file=customer_file,
        vehicle_file=vehicle_file
    )

    # Menampilkan informasi
    print("=" * 50)
    print("PENGUJIAN MODEL OOP")
    print("=" * 50)

    print("Dataset:", customer_file.name)

    print(
        "Jumlah pelanggan:",
        len(instance.customers)
    )

    print(
        "Jumlah stasiun:",
        len(instance.stations)
    )

    print(
        "Jumlah kendaraan:",
        len(instance.vehicles)
    )

    # Menghitung total permintaan pelanggan
    total_permintaan = sum(
        customer.q
        for customer in instance.customers
    )

    # Menghitung total kapasitas kendaraan
    total_kapasitas = sum(
        vehicle.Q
        for vehicle in instance.vehicles
    )

    # Mengambil pelanggan pertama
    pelanggan = instance.customers[0]

    # Menghitung jarak depot ke pelanggan
    jarak = instance.depot.distance_to(pelanggan)

    print("Total permintaan :", total_permintaan)
    print("Total kapasitas  :", total_kapasitas)
    print("-" * 50)
    print("Pelanggan pertama:", pelanggan.id)
    print("Koordinat:", pelanggan.x, pelanggan.y)
    print("Permintaan:", pelanggan.q)
    print("Time Window:", pelanggan.a, "-", pelanggan.b)
    print(f"Jarak dari depot: {jarak} Km")
    print("=" * 50)
