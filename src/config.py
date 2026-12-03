# ==========================================
# KONFIGURASI PROYEK RUTE MOBIL LISTRIK
# ==========================================

# 1. PENGATURAN DATA PELANGGAN
DATA_SEED   = 42 # benih acak untuk menghasilkan data pelanggan
N_CUSTOMERS = 20 # jumlah pelanggan

# 2. KOORDINAT PELANGGAN
MIN_COORD = -10 # koordinat minimum untuk pelanggan
MAX_COORD = 10  # koordinat maximum untuk pelanggan

# 3. PERMINTAAN BARANG
MIN_DEMAND = 2
MAX_DEMAND = 7

# ==========================================
# METODE DECODER
# ==========================================

# Pilihan:
# "first_fit"    = hanya memeriksa kapasitas
# "feasibility"  = memeriksa simulasi rute

DECODER_MODE = "feasibility"

# Mengaktifkan perbaikan rute
REPAIR_ENABLED = True


# 4. WAKTU PELAYANAN

# Waktu disimpan dalam satuan menit
# 08:00 = 480 menit
# 10:00 = 600 menit

EARLIEST_START = 480   # waktu mulai paling awal untuk pelanggan (dalam menit)
LATEST_START = 600     # waktu mulai paling lambat untuk pelanggan (dalam menit)

# Durasi jendela waktu pelanggan
MIN_WINDOW = 60     # durasi minimum jendela waktu pelanggan (dalam menit)
MAX_WINDOW = 120    # durasi maksimum jendela waktu pelanggan (dalam menit)

# Lama pelayanan setiap pelanggan
SERVICE_TIME = 10   # waktu pelayanan setiap pelanggan (dalam menit)

# 5. PENGATURAN DEPOT

DEPOT_X = 0
DEPOT_Y = 0

DEPOT_OPEN = 480    # waktu buka depot (dalam menit)
DEPOT_CLOSE = 840   # waktu tutup depot (dalam menit)

# 6. JUMLAH KENDARAAN

N_VEHICLES = 5

# ============================================================
# GENETIC ALGORITHM
# ============================================================
GA_SEED = 0             # Seed pencarian

RANDOM_SEARCH_EVALUATIONS = 60 # Jumlah calon solusi yang diperiksa

POPULATION_SIZE = 60    
ELITE_SIZE = 2
TOURNAMENT_SIZE = 2

CROSSOVER_RATE = 0.9
MUTATION_RATE = 0.3

MAX_EVALUATIONS = 20000

# 8. PENGATURAN PERJALANAN

TRAVEL_TIME_PER_KM = 2
CHARGING_RATE = 0.5

DISTANCE_COST = 1.0
ENERGY_COST = 0.5

MAX_STATIONS_PER_ROUTE = 3

# ==========================================
# KONFIGURASI FITNESS
# ==========================================

# Penalti kelebihan kapasitas per unit
CAPACITY_PENALTY = 1000

# Penalti keterlambatan pelanggan per menit
LATE_PENALTY = 100

# Penalti kekurangan energi per kWh
# (dihitung dari kekurangan terhadap batas baterai minimum)
BATTERY_PENALTY = 1000

# Batas baterai minimum = MIN_BATTERY_RATIO x kapasitas baterai (B)
# Berlaku di setiap titik rute (stasiun, pelanggan, depot).
# 0.2 = 20%. Isi 0.0 untuk menonaktifkan aturan ini.
MIN_BATTERY_RATIO = 0.2

# Penalti pelanggan yang hilang atau duplikat
CUSTOMER_PENALTY = 1000000

# Tambahan untuk tahap Fitness Evaluator:
# Penalti keterlambatan depot per menit
DEPOT_LATE_PENALTY = 100

# Penalti jika rute terhenti sebelum depot
FAILED_ROUTE_PENALTY = 100000

#10. PENGATURAN STASIUN PENGISIAN

STATIONS = [
    (4, 4),     # S1
    (-4, -3),   # S2
    (-7, 8),    # S3
    (4, -6)     # S4
]

# ======================================
# PENGATURAN PENGISIAN BATERAI
# ======================================

# Energi yang dapat diisi setiap menit
CHARGING_RATE = 0.5

# Cadangan energi setelah pengisian
CHARGING_RESERVE_KWH = 5.0

# Maksimal kunjungan stasiun per rute
MAX_STATIONS_PER_ROUTE = 3

# ============================================================
# BIAYA OPERASIONAL (RUPIAH)
# ============================================================

# Biaya perjalanan per kilometer
DISTANCE_COST = 7000.0

# Biaya energi per kWh
ENERGY_COST = 3500.0

# Biaya sopir sekali perjalanan
DRIVER_COST_PER_TRIP = 150000.0 




