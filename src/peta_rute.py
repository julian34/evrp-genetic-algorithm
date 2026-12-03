
# ============================================================
# VISUALISASI RUTE MULTI-KENDARAAN
# Proyek HF-EVRPTW-PC
# ============================================================

import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from . import config
from .model import Instance
from .chromosome import Chromosome
from .solution import SolutionEvaluator


# ============================================================
# 1. MENENTUKAN FOLDER PROYEK
# ============================================================

FOLDER_PROJECT = Path(__file__).resolve().parent.parent
FOLDER_DATA = FOLDER_PROJECT / "data"
FOLDER_GAMBAR = FOLDER_PROJECT / "figures"


# ============================================================
# 2. MEMILIH DATASET PELANGGAN
# ============================================================

def pilih_dataset(nama_file=None):

    # Jika nama file diberikan melalui terminal
    if nama_file is not None:

        path = Path(nama_file)

        # Jika hanya nama file, cari di folder data
        if not path.is_file():
            path = FOLDER_DATA / nama_file

        if not path.is_file():
            raise FileNotFoundError(
                f"Dataset tidak ditemukan: {nama_file}"
            )

        return path

    # Jika tidak ada nama file, cari CSV terbaru
    daftar_file = list(
        FOLDER_DATA.glob("customers_seed_*.csv")
    )

    if not daftar_file:
        raise FileNotFoundError(
            "Dataset pelanggan tidak ditemukan."
        )

    return max(
        daftar_file,
        key=lambda f: f.stat().st_mtime_ns
    )


# ============================================================
# 3. MEMBUAT PETA RUTE
# ============================================================

def gambar_peta(
    instance,
    hasil,
    nama_dataset,
    nama_output=None
):

    # Membuat folder figures jika belum ada
    FOLDER_GAMBAR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Warna setiap kendaraan
    warna_kendaraan = [
        "tab:blue",
        "tab:orange",
        "tab:purple",
        "tab:brown",
        "tab:pink"
    ]

    # Mencari pelanggan berdasarkan ID
    customer_by_id = {
        customer.id: customer
        for customer in instance.customers
    }

    # Mencari stasiun berdasarkan nama
    station_by_name = {
        station.name: station
        for station in instance.stations
    }

    # Membuat gambar
    fig, ax = plt.subplots(figsize=(12, 9))

    # --------------------------------------------------------
    # A. MENGGAMBAR SEMUA PELANGGAN
    # --------------------------------------------------------

    for customer in instance.customers:

        ax.scatter(
            customer.x,
            customer.y,
            color="lightgray",
            edgecolor="black",
            linewidth=0.5,
            s=75,
            zorder=3
        )

        ax.annotate(
            f"P{customer.id}",
            (customer.x, customer.y),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=8
        )

    # --------------------------------------------------------
    # B. MENGGAMBAR SEMUA STASIUN
    # --------------------------------------------------------

    for station in instance.stations:

        ax.scatter(
            station.x,
            station.y,
            color="green",
            marker="s",
            s=140,
            edgecolor="black",
            linewidth=0.5,
            zorder=5
        )

        ax.annotate(
            station.name,
            (station.x, station.y),
            xytext=(7, -12),
            textcoords="offset points",
            fontsize=9
        )

    # --------------------------------------------------------
    # C. MENGGAMBAR DEPOT
    # --------------------------------------------------------

    depot = instance.depot

    ax.scatter(
        depot.x,
        depot.y,
        color="red",
        marker="*",
        s=350,
        edgecolor="black",
        linewidth=0.7,
        zorder=7
    )

    ax.annotate(
        "Depot",
        (depot.x, depot.y),
        xytext=(8, 8),
        textcoords="offset points",
        fontsize=10,
        fontweight="bold"
    )

    # --------------------------------------------------------
    # D. MENGGAMBAR RUTE SETIAP KENDARAAN
    # --------------------------------------------------------

    for indeks, vehicle in enumerate(instance.vehicles):

        # Ambil hasil kendaraan
        info = hasil["vehicles"][vehicle.name]

        # Kendaraan yang tidak digunakan dilewati
        if not info["digunakan"]:
            continue

        warna = warna_kendaraan[
            indeks % len(warna_kendaraan)
        ]

        # Ambil detail simulasi
        simulasi = info["detail_fitness"]["simulasi"]

        # Perjalanan dimulai dari depot
        posisi_sekarang = depot

        # Label rute pada legenda
        status = (
            "Feasible"
            if info["feasible"]
            else "Infeasible"
        )

        ax.plot(
            [],
            [],
            color=warna,
            linewidth=2.5,
            label=f"{vehicle.name} - {status}"
        )

        # Memproses perjalanan yang benar-benar terjadi
        for langkah in simulasi["detail"]:

            nama_tujuan = langkah["tujuan"]
            jenis = langkah["jenis"]

            # Menentukan objek tujuan
            if jenis == "depot":

                tujuan = depot

            elif jenis == "stasiun":

                tujuan = station_by_name[nama_tujuan]

            elif jenis == "pelanggan":

                # Nama pelanggan memiliki format P1, P2...
                id_pelanggan = int(nama_tujuan[1:])

                tujuan = customer_by_id[id_pelanggan]

            else:
                continue

            # Menggambar garis perjalanan
            ax.plot(
                [
                    posisi_sekarang.x,
                    tujuan.x
                ],
                [
                    posisi_sekarang.y,
                    tujuan.y
                ],
                color=warna,
                linewidth=2,
                alpha=0.8,
                zorder=2
            )

            # Menambahkan arah perjalanan
            ax.annotate(
                "",
                xy=(tujuan.x, tujuan.y),
                xytext=(
                    posisi_sekarang.x,
                    posisi_sekarang.y
                ),
                arrowprops={
                    "arrowstyle": "->",
                    "color": warna,
                    "lw": 1.5,
                    "alpha": 0.8
                },
                zorder=2
            )

            # Menandai pelanggan yang sudah dikunjungi
            if jenis == "pelanggan":

                ax.scatter(
                    tujuan.x,
                    tujuan.y,
                    color=warna,
                    s=85,
                    edgecolor="white",
                    linewidth=0.8,
                    zorder=4
                )

            # Memperbarui posisi
            posisi_sekarang = tujuan

        # Menandai lokasi berhenti apabila rute gagal
        if not simulasi["kembali_depot"]:

            ax.scatter(
                posisi_sekarang.x,
                posisi_sekarang.y,
                marker="X",
                s=180,
                color=warna,
                edgecolor="black",
                zorder=8
            )

    # --------------------------------------------------------
    # E. MENANDAI PELANGGAN BELUM DITUGASKAN
    # --------------------------------------------------------

    for customer_id in hasil["unassigned"]:

        customer = customer_by_id[customer_id]

        ax.scatter(
            customer.x,
            customer.y,
            marker="x",
            color="red",
            s=150,
            linewidth=2,
            zorder=9
        )

    # --------------------------------------------------------
    # F. PENGATURAN PETA
    # --------------------------------------------------------

    ax.set_title(
        "Visualisasi Rute Multi-Kendaraan\n"
        f"Dataset: {nama_dataset}",
        fontsize=13
    )

    ax.set_xlabel("Koordinat X")
    ax.set_ylabel("Koordinat Y")

    ax.grid(
        True,
        linestyle="--",
        alpha=0.35
    )

    ax.set_aspect("equal", adjustable="datalim")

    ax.margins(0.15)

    ax.legend(
        loc="upper left",
        fontsize=9
    )

    # Ringkasan hasil optimasi
    teks_info = (
        f"Objective: {hasil['objective']:.2f}\n"
        f"Biaya: {hasil['total_biaya']:.2f}\n"
        f"Penalti: {hasil['total_penalti']:.2f}\n"
        f"Feasible: {hasil['feasible']}\n"
        f"Unassigned: {len(hasil['unassigned'])}"
    )

    ax.text(
        0.99,
        0.02,
        teks_info,
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9,
        bbox={
            "boxstyle": "round",
            "facecolor": "white",
            "edgecolor": "gray",
            "alpha": 0.95
        },
        color="black"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # G. MENYIMPAN GAMBAR
    # --------------------------------------------------------

    if nama_output is None:

        # Nama default jika dipanggil dari solution.py
        nama_gambar = (
            f"rute_{Path(nama_dataset).stem}"
            f"_ga_seed_{config.GA_SEED}.png"
        )

    else:

        # Nama khusus dari Random Search atau GA
        nama_gambar = nama_output

        # Memastikan ekstensi PNG tersedia
        if not nama_gambar.lower().endswith(".png"):
            nama_gambar += ".png"

    # Lokasi penyimpanan
    lokasi_gambar = FOLDER_GAMBAR / nama_gambar

    # Menyimpan peta
    plt.savefig(
        lokasi_gambar,
        dpi=300,
        bbox_inches="tight"
    )

    print("Peta disimpan:", lokasi_gambar)

    # Menampilkan peta
    plt.show()


# ============================================================
# 4. PROGRAM UTAMA
# ============================================================

if __name__ == "__main__":

    # Membaca nama dataset dari terminal
    parser = argparse.ArgumentParser(
        description="Visualisasi rute kendaraan listrik"
    )

    parser.add_argument(
        "--dataset",
        type=str,
        default=None,
        help="Nama file CSV pelanggan"
    )

    args = parser.parse_args()

    # Memilih file pelanggan
    customer_file = pilih_dataset(
        args.dataset
    )

    # File kendaraan
    vehicle_file = FOLDER_DATA / "vehicles.csv"

    # Membaca seluruh data menjadi objek
    instance = Instance.from_csv(
        customer_file=customer_file,
        vehicle_file=vehicle_file
    )

    # Mengambil seluruh ID pelanggan
    customer_ids = [
        customer.id
        for customer in instance.customers
    ]

    # Membuat satu kromosom acak
    chromosome = Chromosome.random(
        customer_ids=customer_ids,
        seed=config.GA_SEED
    )

    # Mengevaluasi kromosom
    evaluator = SolutionEvaluator(instance)

    hasil = evaluator.evaluate(chromosome)

    # Menampilkan informasi terminal
    print("=" * 60)
    print("VISUALISASI RUTE MULTI-KENDARAAN")
    print("=" * 60)

    print("Dataset   :", customer_file.name)
    print("Seed GA   :", config.GA_SEED)
    print("Kromosom  :", chromosome.genes)

    for nama, info in hasil["vehicles"].items():

        print("-" * 40)
        print("Kendaraan :", nama)
        print("Rute      :", info["rute"])
        print("Feasible  :", info["feasible"])

    print("-" * 60)
    print("Objective :", round(hasil["objective"], 2))
    print("Feasible  :", hasil["feasible"])
    print("Unassigned:", hasil["unassigned"])

    # Menggambar hasil pada peta
    gambar_peta(
        instance,
        hasil,
        customer_file.name
    )
