# LogisAI — Optimasi Rute Kurir Berbasis Algoritma Genetika (DEAP)

LogisAI adalah sistem optimasi rute **HFVRP (Heterogeneous Fleet Vehicle Routing Problem)** untuk armada heterogen—Motor, Mobil Van, dan Truk Kargo. Sistem meminimalkan jarak tempuh, konsumsi BBM (LFCM), dan pelanggaran zona hambatan/kemacetan, lalu menyimpan hasil optimasi ke SQLite dan menampilkannya pada peta Leaflet/Folium.

Implementasi ini diselaraskan dengan proposal: **DEAP**, **login berbasis peran**, **GPS `watchPosition`**, **skema basis data ERD**, **inheritance armada**, **input depot**, dan **koefisien BBM yang dapat diatur**.

---

## ✨ Fitur Utama

- **Algoritma Genetika DEAP** (`core/ga.py`)
  - Representasi *Giant TSP Tour* + *Split Algorithm* heterogen.
  - Order Crossover (OX), inversion mutation, tournament selection, dan elitism.
  - Fitness: jarak + bobot BBM + penalti zona hambatan + penalti pelanggan tidak terangkut.
  - Riwayat fitness per generasi dan callback progres Streamlit.
- **Model BBM LFCM** (`core/models.py`)
  - `liter/km = fuel_base + fuel_load_factor × beban_kg`.
  - Koefisien dasar dan faktor muatan dapat diubah dari dashboard.
- **Armada OOP**
  - `ArmadaKendaraan` (abstract) → `KurirMotor`, `KurirMobil`, `TrukKargo`.
  - Setiap tipe memiliki kapasitas, biaya/km, konsumsi BBM, kecepatan rata-rata, dan karakteristik operasional.
- **Autentikasi**
  - Password disimpan sebagai hash **PBKDF2-HMAC-SHA256** dengan salt.
  - Role `admin` dan `courier`; tidak ada auto-login atau pergantian role tanpa kredensial.
  - Akun kurir `kurir01` sampai `kurir50`.
- **GPS real-time**
  - Komponen Streamlit kustom `core/geolocation_component/` memakai `navigator.geolocation.watchPosition`.
  - Posisi dikirim ke server maksimal setiap ±5 detik dan ditampilkan pada peta dispatcher.
  - Memerlukan izin lokasi browser; gunakan `localhost` atau HTTPS.
- **SQLite persistence**
  - Skema ERD: `COMPANY`, `APP_USER`, `VEHICLE`, `NODE`, `HAZARD_ZONE`, `HAZARD_VERTEX`, `ROUTE_OPTIMIZATION`, `OPTIMIZED_ROUTE`, `ROUTE_STOP`, `COURIER_LOCATION`.
  - Hasil optimasi, status pengiriman, dan riwayat posisi kurir tersimpan dan dipulihkan saat aplikasi dibuka kembali.
- **Dashboard**
  - Input depot/hub, upload CSV pelanggan, upload GeoJSON zona hambatan.
  - Konfigurasi jumlah unit, kapasitas, biaya/km, koefisien BBM, populasi, generasi, crossover, dan mutasi.
  - Peta rute, jadwal armada, status paket, serta pelacakan GPS dengan auto-refresh.
- **Courier Mobile View**
  - Rute harian, tombol mulai rute, navigasi Google Maps, GPS real-time, dan penandaan paket terkirim.

---

## 🏛️ Struktur Proyek

| Path | Peran |
|---|---|
| `app.py` | Entry point Streamlit; class `StreamlitDashboard` dan `CourierMobileView`. |
| `core/ga.py` | `AlgoritmaGenetikaDEAP`, split algorithm, fitness, OX, mutation. |
| `core/models.py` | Entity domain, `ArmadaKendaraan` + subclass, `RouteStop`, `Shipment`. |
| `core/state.py` | `StateLogistik` (in-memory + persistence) dan singleton `GLOBAL_STORE`. |
| `core/database.py` | Lapisan SQLite, skema ERD, simpan/pulihkan state. |
| `core/auth.py` | Hash password PBKDF2 dan autentikasi akun demo. |
| `core/map_visualizer.py` | `MapVisualizer` berbasis Folium. |
| `core/geolocation.py` | Deklarasi komponen GPS `watchPosition`. |
| `core/geolocation_component/` | Frontend HTML/JS komponen GPS. |
| `data/customers.csv` | Dataset pelanggan contoh. |
| `data/hazards.geojson` | Zona hambatan contoh (Bitung/Tomang). |
| `tests/test_core.py` | Test auth, GA, model, database, dan restore state. |

---

## 🚀 Menjalankan Aplikasi

### Opsi A — Python Lokal

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`.

### Opsi B — Docker Compose

```bash
docker compose up --build -d
```

Atau Docker langsung:

```bash
docker build -t logisai-monorepo .
docker run -d -p 8501:8501 --name logisai-app logisai-monorepo
```

### Konfigurasi Environment

| Variabel | Default | Keterangan |
|---|---|---|
| `LOGISAI_ADMIN_USERNAME` | `admin` | Username dispatcher. |
| `LOGISAI_ADMIN_PASSWORD` | `password123` | Password admin (di-hash saat runtime). |
| `LOGISAI_COURIER_PASSWORD` | `courier123` | Password semua akun kurir demo. |
| `LOGISAI_COURIER_COUNT` | `50` | Jumlah akun kurir (`kurir01`…`kurirNN`). |
| `LOGISAI_DB_PATH` | `data/logisai.db` | Lokasi file SQLite. |

> Untuk produksi, gunakan password kuat dan pertimbangkan penyimpanan hash di database/secrets, bukan password default.

---

## 🔑 Akun Demo

| Peran | Username | Password |
|---|---|---|
| Admin / Dispatcher | `admin` | `password123` |
| Kurir Lapangan | `kurir01` … `kurir50` | `courier123` |

---

## 🔄 Alur Sistem

```mermaid
graph TD
    Start(["Buka Aplikasi"]) --> Auth{"Sudah login?"}
    Auth -- Belum --> Login["Form Login"]
    Login --> Verify{"Kredensial valid?"}
    Verify -- Tidak --> Login
    Verify -- Ya --> Session["Simpan sesi + role"]
    Auth -- Sudah --> Role{"Role?"}
    Session --> Role

    Role -- Admin --> Dashboard["StreamlitDashboard"]
    Dashboard --> Depot["Input Depot / Hub"]
    Dashboard --> Data["Upload CSV Pelanggan & GeoJSON Hazard"]
    Dashboard --> Fleet["Konfigurasi Armada + Koefisien BBM"]
    Fleet --> GA["AlgoritmaGenetikaDEAP.run()"]
    GA --> Init["Inisialisasi Giant TSP Tour"]
    Init --> Loop{"Generasi selesai?"}
    Loop -- Belum --> Split["Split Kromosom per Kapasitas"]
    Split --> Fitness["Evaluasi Fitness: Jarak + BBM + Hazard + Unassigned"]
    Fitness --> Operators["Seleksi, Crossover OX, Mutasi, Elitism"]
    Operators --> Loop
    Loop -- Ya --> Result["Rute Optimal + ETA + Biaya"]
    Result --> DB[("SQLite")]
    Result --> Map["Peta Folium"]
    Result --> Schedule["Jadwal & Status Paket"]

    Role -- Kurir --> Courier["CourierMobileView"]
    Courier --> StartRoute["Mulai Rute"]
    StartRoute --> GPS["watchPosition GPS"]
    GPS --> DB
    Courier --> Deliver["Tandai Terkirim"]
    Deliver --> DB
    DB --> Monitor["Dispatcher memantau peta & status"]
```

---

## 🧬 UML Implementasi

```mermaid
classDiagram
    class StreamlitDashboard {
        +render()
    }
    class CourierMobileView {
        +render()
    }
    class AlgoritmaGenetikaDEAP {
        -int pop_size
        -float crossover_rate
        -float mutation_rate
        +inisialisasiKromosomGiantTSP() List~int~
        +potongKromosomHeterogen(individual) tuple
        +evaluasiFitness(distance, fuel, hazard_hits, unassigned) float
        +terapkanPenaltiZonaMacet(hazard_hits) float
        +crossover(ind1, ind2) tuple
        +mutation(individual) tuple
        +run() OptimizationResult
    }
    class StateLogistik {
        +Depot depot
        +List~Customer~ customers
        +List~VehicleSpec~ fleet_specs
        +set_depot(name, lat, lng)
        +set_optimization_result(result)
        +start_courier_route(courier_id)
        +update_courier_location(...)
        +mark_delivered(customer_id)
        +update_shipment_status(customer_id, status)
    }
    class MapVisualizer {
        +gambar_zona_macet()
        +gambar_depot()
        +gambar_rute_polyline()
        +gambar_posisi_kurir()
        +render() Map
    }
    class ArmadaKendaraan {
        <<abstract>>
        -String id_armada
        -Float kapasitas_maks_kg
        -Float fuel_base
        -Float fuel_load_factor
        +hitungKonsumsiBBM(jarak, beban) Float
        +hitungEstimasiBiaya(jarak, beban) Float
        +estimasiWaktuJam(jarak) Float
    }
    class KurirMotor {
        +Boolean bisa_masuk_gang_sempit
        +hitungEstimasiBiaya()
    }
    class KurirMobil {
        +Float volume_bagasi_kubik
        +hitungEstimasiBiaya()
    }
    class TrukKargo {
        +Boolean kena_aturan_jam_operasional
        +Float penalti_dimensi_besar
        +hitungEstimasiBiaya()
    }
    class Customer {
        +String id
        +String name
        +Float lat
        +Float lng
        +Float demand
    }
    class RouteStop {
        +int sequence
        +Customer customer
        +Float leg_distance
        +Float remaining_load
    }
    class Route {
        +String vehicle_id
        +String vehicle_type
        +List~RouteStop~ stops
        +Float distance
        +Float fuel
        +Float cost
        +Float estimated_time
        +String assigned_courier
    }
    class OptimizationResult {
        +List~Route~ routes
        +Float fitness
        +Float total_distance
        +Float total_fuel
        +Float total_cost
        +Int hazard_hits
        +List~Customer~ unassigned
        +List~dict~ history
    }

    StreamlitDashboard --> AlgoritmaGenetikaDEAP : memicu optimasi
    CourierMobileView --> StateLogistik : update status/GPS
    StreamlitDashboard --> StateLogistik : baca/tulis state
    StreamlitDashboard --> MapVisualizer : render peta
    AlgoritmaGenetikaDEAP --> ArmadaKendaraan : memakai armada
    AlgoritmaGenetikaDEAP --> Route : menghasilkan
    Route *-- RouteStop : berisi
    RouteStop --> Customer : mengunjungi
    ArmadaKendaraan <|-- KurirMotor
    ArmadaKendaraan <|-- KurirMobil
    ArmadaKendaraan <|-- TrukKargo
```

---

## 🗄️ Skema Basis Data (SQLite)

```mermaid
erDiagram
    COMPANY {
        int company_id PK
        string name
        decimal depot_latitude
        decimal depot_longitude
    }
    APP_USER {
        int user_id PK
        int company_id FK
        string username
        string role
        string password_hash
        string display_name
    }
    VEHICLE {
        int vehicle_id PK
        int company_id FK
        string vehicle_code
        string vehicle_name
        string vehicle_type
        decimal capacity_kg
        decimal empty_weight_kg
        decimal fuel_efficiency
        decimal fuel_load_factor
        decimal avg_speed_kmh
        decimal cost_per_km
        int last_seen_optimization_id
    }
    NODE {
        int node_id PK
        int company_id FK
        string external_id
        string node_name
        decimal latitude
        decimal longitude
        decimal demand_kg
        boolean is_depot
        int last_seen_optimization_id
    }
    HAZARD_ZONE {
        int zone_id PK
        int company_id FK
        string zone_name
        string severity
        string description
        decimal penalty_weight
    }
    HAZARD_VERTEX {
        int vertex_id PK
        int zone_id FK
        decimal latitude
        decimal longitude
        int sequence_order
    }
    ROUTE_OPTIMIZATION {
        int optimization_id PK
        int company_id FK
        datetime execution_time
        int total_nodes_processed
        decimal total_fleet_distance_km
        decimal total_fleet_fuel_liters
        decimal final_fitness_score
        decimal total_fleet_cost_idr
        int total_hazard_hits
        decimal total_time_hours
        text history_json
    }
    OPTIMIZED_ROUTE {
        int route_id PK
        int optimization_id FK
        int vehicle_id FK
        int route_sequence
        string courier_id
        decimal total_distance_km
        decimal total_load_kg
        decimal estimated_fuel_consumed
        decimal estimated_time_hours
        decimal total_cost_idr
        int hazard_hits
    }
    ROUTE_STOP {
        int stop_id PK
        int route_id FK
        int node_id FK
        int stop_order
        decimal leg_distance_km
        decimal current_vehicle_load
        string delivery_status
        datetime delivered_at
        datetime started_at
        datetime updated_at
        text status_history
    }
    COURIER_LOCATION {
        int location_id PK
        int route_id FK
        string courier_id
        string vehicle_code
        decimal latitude
        decimal longitude
        decimal accuracy
        decimal speed
        decimal heading
        datetime recorded_at
    }

    COMPANY ||--|{ APP_USER : memiliki
    COMPANY ||--|{ VEHICLE : memiliki
    COMPANY ||--|{ NODE : mengelola
    COMPANY ||--|{ HAZARD_ZONE : mendefinisikan
    COMPANY ||--|{ ROUTE_OPTIMIZATION : menjalankan
    HAZARD_ZONE ||--|{ HAZARD_VERTEX : terdiri_dari
    ROUTE_OPTIMIZATION ||--|{ OPTIMIZED_ROUTE : menghasilkan
    VEHICLE ||--o{ OPTIMIZED_ROUTE : ditugaskan
    OPTIMIZED_ROUTE ||--|{ ROUTE_STOP : berisi
    NODE ||--o{ ROUTE_STOP : dikunjungi
    OPTIMIZED_ROUTE ||--o{ COURIER_LOCATION : merekam
```

---

## 🧪 Pengujian

```bash
python -m unittest discover -s tests -v
```

Test mencakup:
- Hash/verifikasi password dan akun `kurir01`–`kurir50`.
- Inheritance armada dan LFCM.
- Algoritma DEAP, RouteStop, dan fitness.
- Simpan/pulihkan optimasi SQLite.
- Update status pengiriman dan lokasi kurir.
- Restore state oleh `StateLogistik`.

---

## 📌 Catatan Keselarasan dengan Proposal

| Klaim proposal | Status implementasi |
|---|---|
| DEAP | ✅ `core/ga.py` memakai `deap.base`, `creator`, `tools`. |
| Giant TSP + Split Algorithm | ✅ `inisialisasi_kromosom_giant_tsp`, `potong_kromosom_heterogen`. |
| Crossover & mutation | ✅ OX dan inversion mutation; slider crossover/mutasi. |
| LFCM | ✅ `hitung_konsumsi_bbm`; koefisien dapat diatur di UI. |
| Penalti zona macet | ✅ Ray-casting + penalti fitness. |
| Inheritance armada | ✅ `ArmadaKendaraan` → `KurirMotor`, `KurirMobil`, `TrukKargo`. |
| `hitungEstimasiBiaya` | ✅ Diimplementasikan pada setiap subclass. |
| Login & role | ✅ Form login, PBKDF2, role admin/courier, tanpa auto-login. |
| GPS `watchPosition` | ✅ Komponen kustom `core/geolocation_component/`. |
| Database ERD | ✅ SQLite dengan tabel dan relasi ERD; persistence + restore. |
| Input depot | ✅ Tersedia di tab Konfigurasi. |
| `RouteStop` & ETA | ✅ `RouteStop` menyimpan urutan, leg distance, sisa muatan; `Route.estimated_time`. |
| `StreamlitDashboard` / `CourierMobileView` | ✅ Boundary class di `app.py` dengan method `render()`. |

---

## 📄 Lisensi

Proyek ini dibuat untuk keperluan akademik/Proyek Kecerdasan Buatan.
