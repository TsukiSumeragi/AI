import os
import sys

# Auto-switch to .venv if running with system python
_base_dir = os.path.dirname(os.path.abspath(__file__))
_venv_python = os.path.join(_base_dir, ".venv", "bin", "python")
if os.path.exists(_venv_python) and os.path.abspath(sys.executable) != os.path.abspath(_venv_python):
    os.execv(_venv_python, [_venv_python] + sys.argv)

# If executed directly via 'python app.py' instead of 'streamlit run app.py'
try:
    from streamlit.runtime import exists as _st_runtime_exists
    _in_streamlit = _st_runtime_exists()
except Exception:
    _in_streamlit = False

if not _in_streamlit:
    from streamlit.web import cli as stcli
    sys.argv = ["streamlit", "run", os.path.abspath(__file__)]
    sys.exit(stcli.main())

import time
from datetime import datetime
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium


from core.auth import authenticate_user, get_default_users
from core.ga import DEFAULT_COST_PER_KM, run_genetic_algorithm
from core.map_visualizer import render_route_map
from core.models import Customer, Depot, HazardZone, OptimizationResult, VehicleSpec
from core.state import (
    GLOBAL_STORE,
    load_customers_from_csv_path,
    load_hazards_from_geojson_path,
    parse_customers_csv,
    parse_hazards_geojson,
)

# Page configuration
st.set_page_config(
    page_title="LogisAI — Optimasi Rute Kurir Berbasis Algoritma Genetika",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for modern styling
st.markdown(
    """
    <style>
    /* Metric Card Styling */
    .metric-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.9), rgba(15, 23, 42, 0.9));
        border: 1px solid rgba(59, 130, 246, 0.2);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }
    .metric-label {
        font-size: 0.82rem;
        color: #94a3b8;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .metric-value {
        font-size: 1.55rem;
        font-weight: 700;
        color: #f8fafc;
        margin-top: 4px;
        font-family: monospace;
    }
    .metric-sub {
        font-size: 0.75rem;
        color: #38bdf8;
        margin-top: 4px;
    }

    /* Status Badges */
    .badge-completed {
        background-color: #065f46;
        color: #34d399;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-out {
        background-color: #1e3a8a;
        color: #60a5fa;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .badge-draft {
        background-color: #334155;
        color: #cbd5e1;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
    }

    /* Stop Card */
    .stop-card {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_session_state():
    if "user" not in st.session_state:
        st.session_state.user = {
            "username": "admin",
            "role": "admin",
            "display_name": "Admin Dispatcher",
        }
    if "is_authenticated" not in st.session_state:
        st.session_state.is_authenticated = True
    if "active_tab" not in st.session_state:
        st.session_state.active_tab = "🗺️ Peta & Rute"


init_session_state()


# ---------------- SIDEBAR AUTH & NAVIGATION ----------------
with st.sidebar:
    st.markdown("### 🚛 **LogisAI**")
    st.caption("Optimasi Rute Kurir")
    st.markdown("---")

    # Current User Profile
    if st.session_state.is_authenticated and st.session_state.user:
        current_u = st.session_state.user
        role_label = "👮‍♂️ Dispatcher (Admin)" if current_u["role"] == "admin" else "🛵 Kurir Lapangan"
        st.markdown(f"**Pengguna:** `{current_u['username']}`")
        st.markdown(f"**Peran:** {role_label}")

        col_sw1, col_sw2 = st.columns(2)
        with col_sw1:
            if current_u["role"] == "admin":
                if st.button("Ganti Kurir", use_container_width=True):
                    st.session_state.user = {
                        "username": "kurir01",
                        "role": "courier",
                        "display_name": "Kurir 01",
                    }
                    st.rerun()
            else:
                if st.button("Ganti Admin", use_container_width=True):
                    st.session_state.user = {
                        "username": "admin",
                        "role": "admin",
                        "display_name": "Admin Dispatcher",
                    }
                    st.rerun()

        with col_sw2:
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.is_authenticated = False
                st.session_state.user = None
                st.rerun()

    else:
        st.subheader("Login Akun")
        login_u = st.text_input("Username", value="admin")
        login_p = st.text_input("Password", type="password", value="password123")
        if st.button("Masuk", type="primary", use_container_width=True):
            auth = authenticate_user(login_u, login_p)
            if auth:
                st.session_state.is_authenticated = True
                st.session_state.user = auth
                st.success(f"Selamat datang, {auth['display_name']}!")
                st.rerun()
            else:
                st.error("Kredensial tidak valid.")

        st.caption("Akun Uji Coba:")
        st.caption("• Admin: `admin` / `password123`")
        st.caption("• Kurir: `kurir01` / `courier123`")

    st.markdown("---")
    st.markdown("#### 📊 Ringkasan Data Aktif")
    st.write(f"• Titik Pelanggan: **{len(GLOBAL_STORE.customers)} lokasi**")
    st.write(f"• Zona Hambatan: **{len(GLOBAL_STORE.hazards)} area**")
    tot_cap = sum(s.count * s.capacity for s in GLOBAL_STORE.fleet_specs)
    tot_dem = sum(c.demand for c in GLOBAL_STORE.customers)
    st.write(f"• Muatan / Kapasitas: **{tot_dem:.0f} / {tot_cap:.0f} kg**")
    st.caption("Depot: " + GLOBAL_STORE.depot.name)


# ---------------- MAIN CONTENT ROUTING ----------------
if not st.session_state.is_authenticated or not st.session_state.user:
    st.info("Silakan login melalui menu di sidebar sebelah kiri.")
    st.stop()

current_role = st.session_state.user["role"]


# ==============================================================================
# 1. ADMIN DISPATCHER INTERFACE
# ==============================================================================
if current_role == "admin":
    st.title("🚛 LogisAI — Dispatcher Control Center")
    st.markdown(
        "Optimasi rute kurir armada heterogen (Motor, Van, Truk) dengan Algoritma Genetika, "
        "model konsumsi bahan bakar dinamis (LFCM), dan penghindaran zona kemacetan."
    )

    # Top KPI cards
    res = GLOBAL_STORE.last_result
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Total Jarak Tempuh</div>
                <div class="metric-value">{f"{res.total_distance:.1f} km" if res else "—"}</div>
                <div class="metric-sub">Rute Gabungan Armada</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Bahan Bakar (LFCM)</div>
                <div class="metric-value">{f"{res.total_fuel:.1f} Liter" if res else "—"}</div>
                <div class="metric-sub">Faktor Muatan Dinamis</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        cost_str = f"Rp {res.total_cost:,.0f}".replace(",", ".") if res else "—"
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Estimasi Biaya Operasional</div>
                <div class="metric-value">{cost_str}</div>
                <div class="metric-sub">BBM + Tarif per KM</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Armada Ditugaskan</div>
                <div class="metric-value">{f"{len(res.routes)} unit" if res else "—"}</div>
                <div class="metric-sub">Motor, Van & Kargo</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c5:
        haz_val = f"{res.hazard_hits} titik" if res else "—"
        haz_color = "#ef4444" if res and res.hazard_hits > 0 else "#10b981"
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">Pelanggaran Zona Macet</div>
                <div class="metric-value" style="color: {haz_color};">{haz_val}</div>
                <div class="metric-sub">Penalti Hambatan Spasial</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br/>", unsafe_allow_html=True)

    # Tabs
    tab_map, tab_config, tab_schedule, tab_shipments, tab_live = st.tabs([
        "🗺️ Peta Rute",
        "⚙️ Konfigurasi & Optimasi",
        "📋 Jadwal Armada",
        "📦 Status Paket",
        "🛰️ Pelacakan GPS",
    ])

    # ---------------- TAB 1: PETA RUTE ----------------
    with tab_map:
        st.subheader("Peta Rute & Posisi Kurir")
        st.caption("Menampilkan depot, titik antaran, zona macet, rute optimal, dan posisi GPS kurir.")

        folium_map = render_route_map(
            depot=GLOBAL_STORE.depot,
            customers=GLOBAL_STORE.customers,
            hazards=GLOBAL_STORE.hazards,
            result=GLOBAL_STORE.last_result,
            courier_locations=GLOBAL_STORE.courier_locations,
            shipments=GLOBAL_STORE.shipments,
        )

        st_folium(folium_map, width="100%", height=550, returned_objects=[])

        if res and res.unassigned:
            st.warning(
                f"⚠️ {len(res.unassigned)} pelanggan belum terangkut (kapasitas armada tidak mencukupi). Tambah unit armada di tab Konfigurasi."
            )

    # ---------------- TAB 2: KONFIGURASI & OPTIMASI ----------------
    with tab_config:
        st.subheader("Data & Parameter Optimasi")

        # --- Data Pelanggan (CSV) ---
        st.markdown("### 📂 Data Pelanggan")
        
        # Template download
        template_csv = """name,lat,lng,demand
Toko Contoh,-6.200,106.800,25
Gudang Contoh,-6.250,106.850,100
"""
        st.download_button(
            "⬇️ Unduh Template CSV",
            data=template_csv,
            file_name="template_pelanggan.csv",
            mime="text/csv",
            use_container_width=True,
        )

        uploaded_csv = st.file_uploader(
            "Unggah file CSV pelanggan (kolom: name, lat, lng, demand)",
            type=["csv"],
            key="uploader_csv",
        )
        if uploaded_csv is not None:
            try:
                content = uploaded_csv.getvalue().decode("utf-8")
                parsed_c = parse_customers_csv(content)
                GLOBAL_STORE.customers = parsed_c
                st.success(f"Berhasil memuat {len(parsed_c)} pelanggan.")
            except Exception as e:
                st.error(f"Gagal membaca CSV: {e}")

        col_data1, col_data2 = st.columns(2)
        with col_data1:
            if st.button("🔄 Gunakan Data Default (Jabodetabek)", use_container_width=True):
                GLOBAL_STORE.load_default_data()
                st.success("Data default dimuat.")
                st.rerun()
        with col_data2:
            if st.button("🗑️ Kosongkan Data Pelanggan", use_container_width=True):
                GLOBAL_STORE.customers = []
                st.success("Data pelanggan dikosongkan.")
                st.rerun()

        # Preview data pelanggan
        if GLOBAL_STORE.customers:
            with st.expander(f"Daftar Pelanggan ({len(GLOBAL_STORE.customers)} lokasi)", expanded=True):
                df_cust = pd.DataFrame([
                    {"ID": c.id, "Nama": c.name, "Latitude": c.lat, "Longitude": c.lng, "Muatan (kg)": c.demand}
                    for c in GLOBAL_STORE.customers
                ])
                st.dataframe(df_cust, use_container_width=True, height=250)

        st.divider()

        # --- Zona Hambatan (GeoJSON) ---
        st.markdown("### 🛑 Zona Hambatan (GeoJSON)")
        uploaded_geo = st.file_uploader(
            "Unggah file GeoJSON zona macet/larangan",
            type=["geojson", "json"],
            key="uploader_geo",
        )
        if uploaded_geo is not None:
            try:
                content_g = uploaded_geo.getvalue().decode("utf-8")
                parsed_h = parse_hazards_geojson(content_g)
                GLOBAL_STORE.hazards = parsed_h
                st.success(f"Berhasil memuat {len(parsed_h)} zona hambatan.")
            except Exception as e:
                st.error(f"Gagal membaca GeoJSON: {e}")

        if GLOBAL_STORE.hazards:
            with st.expander(f"Daftar Zona Hambatan ({len(GLOBAL_STORE.hazards)} area)", expanded=False):
                for hz in GLOBAL_STORE.hazards:
                    st.write(f"• **{hz.name}** ({hz.severity}) — {hz.description}")

        st.divider()

        # --- Konfigurasi Armada ---
        st.markdown("### 🚚 Konfigurasi Armada")
        col_f1, col_f2, col_f3 = st.columns(3)

        spec_map = {s.vehicle_type: s for s in GLOBAL_STORE.fleet_specs}

        with col_f1:
            st.markdown("##### 🛵 Kurir Motor")
            motor_spec = spec_map.get("Motor", VehicleSpec("Motor", 4, 60.0, 1500.0))
            motor_count = st.number_input("Jumlah Unit Motor", min_value=0, max_value=20, value=motor_spec.count)
            motor_cap = st.number_input("Kapasitas Motor (kg)", min_value=10.0, max_value=150.0, value=motor_spec.capacity, step=5.0)
            motor_cost = st.number_input("Biaya per KM (Rp)", min_value=500.0, max_value=10000.0, value=motor_spec.cost_per_km, step=100.0)

        with col_f2:
            st.markdown("##### 🚐 Mobil Van")
            van_spec = spec_map.get("Mobil Van", VehicleSpec("Mobil Van", 2, 300.0, 3500.0))
            van_count = st.number_input("Jumlah Unit Van", min_value=0, max_value=20, value=van_spec.count)
            van_cap = st.number_input("Kapasitas Van (kg)", min_value=50.0, max_value=1000.0, value=van_spec.capacity, step=25.0)
            van_cost = st.number_input("Biaya per KM (Rp)", min_value=1000.0, max_value=20000.0, value=van_spec.cost_per_km, step=250.0)

        with col_f3:
            st.markdown("##### 🚛 Truk Kargo")
            truck_spec = spec_map.get("Truk Kargo", VehicleSpec("Truk Kargo", 1, 600.0, 6000.0))
            truck_count = st.number_input("Jumlah Unit Truk", min_value=0, max_value=10, value=truck_spec.count)
            truck_cap = st.number_input("Kapasitas Truk (kg)", min_value=100.0, max_value=5000.0, value=truck_spec.capacity, step=50.0)
            truck_cost = st.number_input("Biaya per KM (Rp)", min_value=2000.0, max_value=50000.0, value=truck_spec.cost_per_km, step=500.0)

        # Update specs in store
        GLOBAL_STORE.fleet_specs = [
            VehicleSpec("Motor", int(motor_count), float(motor_cap), float(motor_cost)),
            VehicleSpec("Mobil Van", int(van_count), float(van_cap), float(van_cost)),
            VehicleSpec("Truk Kargo", int(truck_count), float(truck_cap), float(truck_cost)),
        ]

        st.divider()

        # --- Parameter Optimasi ---
        st.markdown("### ⚙️ Parameter Optimasi")
        col_p1, col_p2, col_p3 = st.columns(3)
        with col_p1:
            ga_pop = st.slider("Ukuran Populasi", min_value=20, max_value=150, value=60, step=10)
        with col_p2:
            ga_gen = st.slider("Jumlah Generasi", min_value=20, max_value=300, value=120, step=10)
        with col_p3:
            ga_mut = st.slider("Probabilitas Mutasi", min_value=0.05, max_value=0.8, value=0.3, step=0.05)

        run_opt_btn = st.button("▶️ Jalankan Optimasi", type="primary", use_container_width=True)

        if run_opt_btn:
            if not GLOBAL_STORE.customers:
                st.error("Data pelanggan kosong. Unggah CSV atau gunakan data default terlebih dahulu.")
            elif not any(s.count > 0 for s in GLOBAL_STORE.fleet_specs):
                st.error("Armada kosong. Atur minimal 1 unit kendaraan.")
            else:
                progress_bar = st.progress(0, text="Menginisialisasi...")
                
                def ga_callback(gen: int, total_gen: int, best: float, avg: float):
                    prog = gen / total_gen
                    progress_bar.progress(prog, text=f"Generasi {gen}/{total_gen} | Best: {best:.1f} | Avg: {avg:.1f}")

                t0 = time.time()
                try:
                    opt_result = run_genetic_algorithm(
                        customers=GLOBAL_STORE.customers,
                        depot=GLOBAL_STORE.depot,
                        fleet_specs=GLOBAL_STORE.fleet_specs,
                        hazards=GLOBAL_STORE.hazards,
                        pop_size=ga_pop,
                        generations=ga_gen,
                        mutation_rate=ga_mut,
                        progress_callback=ga_callback,
                    )
                    duration = time.time() - t0
                    GLOBAL_STORE.set_optimization_result(opt_result)

                    progress_bar.progress(1.0, text=f"Selesai dalam {duration:.2f} detik")
                    st.success(f"Rute optimal: {opt_result.total_distance:.1f} km, BBM: {opt_result.total_fuel:.1f} L")
                    time.sleep(1)
                    st.rerun()

                except Exception as ex:
                    st.error(f"Gagal menjalankan optimasi: {ex}")

        # Grafik konvergensi
        if res and res.history:
            st.markdown("#### 📈 Grafik Konvergensi")
            df_hist = pd.DataFrame(res.history).set_index("gen")
            st.line_chart(df_hist[["best", "avg"]], use_container_width=True, height=260)
            st.caption("Garis `best` = fitness terbaik per generasi (semakin rendah semakin baik).")

    # ---------------- TAB 3: JADWAL & PERFORMA ARMADA ----------------
    with tab_schedule:
        st.subheader("Jadwal Perjalanan & Pembebanan Kendaraan")
        if not res or not res.routes:
            st.info("Belum ada rute optimal. Jalankan optimasi di tab Konfigurasi.")
        else:
            sched_data = []
            for r in res.routes:
                sched_data.append({
                    "Armada": r.vehicle_id,
                    "Tipe": r.vehicle_type,
                    "Kurir": r.assigned_courier,
                    "Jumlah Stop": len(r.stops),
                    "Jarak Tempuh": f"{r.distance:.1f} km",
                    "Muatan (kg)": f"{r.load:.0f} / {r.capacity:.0f}",
                    "Utilisasi": f"{(r.load / r.capacity * 100):.1f}%",
                    "Konsumsi BBM": f"{r.fuel:.2f} L",
                    "Pelanggaran Macet": r.hazard_hits,
                    "Biaya (Rp)": f"Rp {r.cost:,.0f}".replace(",", "."),
                })
            st.dataframe(pd.DataFrame(sched_data), use_container_width=True)

            st.markdown("#### Rincian Perhentian per Kendaraan")
            for r in res.routes:
                with st.expander(f"🚚 {r.vehicle_id} ({r.vehicle_type}) — {len(r.stops)} Titik Antaran", expanded=False):
                    st.write(f"**Kurir Penanggung Jawab:** `{r.assigned_courier}`")
                    st.write(f"**Total Jarak:** {r.distance:.1f} km | **BBM:** {r.fuel:.2f} L | **Biaya:** Rp {r.cost:,.0f}".replace(",", "."))

                    stop_items = []
                    for idx, s in enumerate(r.stops, start=1):
                        sh = GLOBAL_STORE.shipments.get(s.id)
                        status_str = sh.status if sh else "Draft"
                        gmaps_link = f"https://www.google.com/maps/search/?api=1&query={s.lat},{s.lng}"
                        stop_items.append({
                            "No": idx,
                            "Pelanggan": s.name,
                            "Muatan Paket": f"{s.demand} kg",
                            "Koordinat": f"{s.lat:.4f}, {s.lng:.4f}",
                            "Status": status_str,
                            "Google Maps": gmaps_link,
                        })
                    st.dataframe(pd.DataFrame(stop_items), use_container_width=True)

    # ---------------- TAB 4: STATUS PAKET ----------------
    with tab_shipments:
        st.subheader("Status Pengiriman Paket")
        if not GLOBAL_STORE.shipments:
            st.info("Belum ada data paket. Jalankan optimasi terlebih dahulu.")
        else:
            shipments_list = list(GLOBAL_STORE.shipments.values())

            # Filter options
            f_col1, f_col2 = st.columns([1, 2])
            with f_col1:
                status_filter = st.selectbox(
                    "Filter Berdasarkan Status",
                    ["Semua Status", "Draft", "Out For Delivery", "Completed"],
                )
            with f_col2:
                search_query = st.text_input("Cari Nama Pelanggan atau ID", "")

            filtered_shipments = shipments_list
            if status_filter != "Semua Status":
                filtered_shipments = [s for s in filtered_shipments if s.status == status_filter]
            if search_query:
                filtered_shipments = [
                    s for s in filtered_shipments
                    if search_query.lower() in s.name.lower() or search_query.lower() in s.id.lower()
                ]

            shipment_rows = []
            for s in filtered_shipments:
                shipment_rows.append({
                    "ID Paket": s.id,
                    "Nama Pelanggan": s.name,
                    "Muatan (kg)": s.demand,
                    "Status": s.status,
                    "Kurir": s.assigned_courier or "—",
                    "Armada": s.vehicle or "—",
                    "Dimulai": s.started_at or "—",
                    "Terkirim": s.delivered_at or "—",
                    "Terakhir Diperbarui": s.updated_at,
                })

            st.dataframe(pd.DataFrame(shipment_rows), use_container_width=True, height=350)

            st.markdown("#### Ubah Status Paket Manual (Dispatcher Override)")
            c_sel1, c_sel2, c_sel3 = st.columns([2, 2, 1])
            with c_sel1:
                target_pkg = st.selectbox("Pilih Paket", [f"{s.id} - {s.name}" for s in shipments_list])
            with c_sel2:
                new_st = st.selectbox("Status Baru", ["Draft", "Ready For Pickup", "Out For Delivery", "Completed"])
            with c_sel3:
                st.write("")
                st.write("")
                if st.button("Terapkan"):
                    pkg_id = target_pkg.split(" - ")[0]
                    GLOBAL_STORE.shipments[pkg_id].set_status(new_st)
                    st.success(f"Status paket {pkg_id} berhasil diubah ke {new_st}!")
                    st.rerun()

    # ---------------- TAB 5: PELAKAKAN GPS ----------------
    with tab_live:
        st.subheader("Pelacakan GPS Kurir & Simulator")
        st.caption("Pantau posisi kurir real-time atau jalankan simulasi pergerakan rute.")

        col_live_info, col_sim = st.columns([1, 1])
        with col_live_info:
            st.markdown("##### Posisi Terkini")
            if not GLOBAL_STORE.courier_locations:
                st.info("Belum ada data GPS kurir.")
            else:
                loc_records = []
                for cid, loc in GLOBAL_STORE.courier_locations.items():
                    loc_records.append({
                        "Kurir": cid,
                        "Armada": loc.get("vehicle"),
                        "Latitude": f"{loc.get('lat'):.5f}",
                        "Longitude": f"{loc.get('lng'):.5f}",
                        "Kecepatan": f"{loc.get('speed'):.1f} km/h",
                        "Update Terakhir": loc.get("updated_at"),
                    })
                st.dataframe(pd.DataFrame(loc_records), use_container_width=True)

        with col_sim:
            st.markdown("##### 🎮 Simulator Pergerakan Kurir Lapangan")
            if not res or not res.routes:
                st.caption("Jalankan optimasi rute terlebih dahulu untuk mengaktifkan simulator.")
            else:
                sim_courier = st.selectbox("Pilih Kurir untuk Disimulasikan", [r.assigned_courier for r in res.routes if r.assigned_courier])
                matched_route = next((r for r in res.routes if r.assigned_courier == sim_courier), None)

                if matched_route:
                    st.write(f"Armada: **{matched_route.vehicle_id}** | Total Stop: **{len(matched_route.stops)} titik**")

                    c_act1, c_act2 = st.columns(2)
                    with c_act1:
                        if st.button("▶️ Mulai Perjalanan Rute"):
                            GLOBAL_STORE.start_courier_route(sim_courier)
                            # Put courier at Depot
                            GLOBAL_STORE.update_courier_location(
                                courier_id=sim_courier,
                                vehicle=matched_route.vehicle_id,
                                lat=GLOBAL_STORE.depot.lat,
                                lng=GLOBAL_STORE.depot.lng,
                                speed=30.0,
                            )
                            st.success(f"Kurir {sim_courier} telah memulai rute dari Depot!")
                            st.rerun()

                    with c_act2:
                        # Advance step
                        if st.button("⏩ Maju ke Titik Antaran Berikutnya"):
                            # Check next undelivered stop
                            undelivered = [s for s in matched_route.stops if GLOBAL_STORE.shipments[s.id].status != "Completed"]
                            if undelivered:
                                next_stop = undelivered[0]
                                GLOBAL_STORE.update_courier_location(
                                    courier_id=sim_courier,
                                    vehicle=matched_route.vehicle_id,
                                    lat=next_stop.lat,
                                    lng=next_stop.lng,
                                    speed=42.0,
                                )
                                GLOBAL_STORE.mark_delivered(next_stop.id)
                                st.success(f"Kurir tiba di {next_stop.name} dan paket ditandai 'Completed'!")
                                st.rerun()
                            else:
                                # Return to depot
                                GLOBAL_STORE.update_courier_location(
                                    courier_id=sim_courier,
                                    vehicle=matched_route.vehicle_id,
                                    lat=GLOBAL_STORE.depot.lat,
                                    lng=GLOBAL_STORE.depot.lng,
                                    speed=0.0,
                                )
                                st.info("Semua paket telah terkirim! Kurir telah kembali ke Depot.")
                                st.rerun()


# ==============================================================================
# 2. COURIER MOBILE VIEW INTERFACE
# ==============================================================================
elif current_role == "courier":
    active_courier_id = st.session_state.user["username"]
    st.title("🛵 LogisAI — Dashboard Kurir")
    st.caption(f"Tugas harian untuk **{active_courier_id}** ({st.session_state.user['display_name']})")

    # Check if a route is assigned to this courier
    assigned_info = GLOBAL_STORE.courier_routes.get(active_courier_id)
    if not assigned_info:
        st.warning("Belum ada rute yang ditugaskan. Hubungi Dispatcher untuk menjalankan optimasi.")
        st.stop()

    route = assigned_info["route"]
    is_started = active_courier_id in GLOBAL_STORE.courier_started_at

    # Courier summary banner
    c_b1, c_b2, c_b3, c_b4 = st.columns(4)
    with c_b1:
        st.metric("Armada Kendaraan", route.vehicle_id)
    with c_b2:
        st.metric("Total Jarak", f"{route.distance:.1f} km")
    with c_b3:
        st.metric("Muatan Paket", f"{route.load:.0f} kg / {route.capacity:.0f} kg")
    with c_b4:
        delivered_count = sum(1 for s in route.stops if GLOBAL_STORE.shipments[s.id].status == "Completed")
        st.metric("Progres Antaran", f"{delivered_count} / {len(route.stops)}")

    st.markdown("---")

    # Start Route Action
    col_act_left, col_act_right = st.columns([1, 1])
    with col_act_left:
        if not is_started:
            if st.button("▶️ Mulai Rute", type="primary", use_container_width=True):
                GLOBAL_STORE.start_courier_route(active_courier_id)
                GLOBAL_STORE.update_courier_location(
                    courier_id=active_courier_id,
                    vehicle=route.vehicle_id,
                    lat=GLOBAL_STORE.depot.lat,
                    lng=GLOBAL_STORE.depot.lng,
                    speed=25.0,
                )
                st.success("Rute dimulai. Status paket → Out For Delivery")
                st.rerun()
        else:
            started_time = GLOBAL_STORE.courier_started_at.get(active_courier_id, "")
            st.success(f"🟢 Rute Berjalan (Mulai: {started_time})")

    with col_act_right:
        if is_started:
            curr_loc = GLOBAL_STORE.courier_locations.get(active_courier_id)
            if curr_loc:
                st.caption(f"📍 GPS: `{curr_loc['lat']:.5f}, {curr_loc['lng']:.5f}` ({curr_loc.get('speed', 0):.1f} km/h)")
            else:
                st.caption("GPS belum tersedia.")

    st.markdown("### 🗺️ Peta Rute Saya")
    st.caption("Menampilkan depot, titik antaran Anda, zona macet, dan posisi GPS terkini.")

    # Buat hasil terfilter hanya untuk rute kurir aktif agar peta fokus pada tugasnya
    _full_res = GLOBAL_STORE.last_result
    if _full_res is not None:
        courier_only_result = OptimizationResult(
            routes=[route],
            fitness=_full_res.fitness,
            total_distance=route.distance,
            total_fuel=route.fuel,
            total_cost=route.cost,
            hazard_hits=route.hazard_hits,
            unassigned=[],
            history=[],
        )
    else:
        courier_only_result = OptimizationResult(
            routes=[route],
            fitness=0.0,
            total_distance=route.distance,
            total_fuel=route.fuel,
            total_cost=route.cost,
            hazard_hits=route.hazard_hits,
            unassigned=[],
            history=[],
        )

    _courier_only_location = {}
    if active_courier_id in GLOBAL_STORE.courier_locations:
        _courier_only_location = {
            active_courier_id: GLOBAL_STORE.courier_locations[active_courier_id]
        }

    courier_map = render_route_map(
        depot=GLOBAL_STORE.depot,
        customers=route.stops,
        hazards=GLOBAL_STORE.hazards,
        result=courier_only_result,
        courier_locations=_courier_only_location,
        shipments=GLOBAL_STORE.shipments,
    )
    st_folium(courier_map, width="100%", height=450, returned_objects=[])

    st.markdown("### 📋 Daftar Perhentian")

    # List of stops
    for idx, stop in enumerate(route.stops, start=1):
        shipment = GLOBAL_STORE.shipments[stop.id]
        is_done = shipment.status == "Completed"

        status_badge = (
            '<span class="badge-completed">✅ Selesai Terkirim</span>'
            if is_done
            else f'<span class="badge-out">🚚 {shipment.status}</span>'
        )

        with st.container():
            st.markdown(
                f"""
                <div class="stop-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h4 style="margin: 0; color: #f8fafc;">#{idx}. {stop.name}</h4>
                        {status_badge}
                    </div>
                    <div style="margin-top: 8px; font-size: 0.9rem; color: #94a3b8;">
                        📦 <b>Berat Muatan:</b> {stop.demand} kg &nbsp;|&nbsp; 📍 <b>Koordinat:</b> {stop.lat:.5f}, {stop.lng:.5f}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Action buttons for this stop
            btn_col1, btn_col2 = st.columns([1, 1])
            with btn_col1:
                maps_url = f"https://www.google.com/maps/search/?api=1&query={stop.lat},{stop.lng}"
                st.link_button("🗺️ Navigasi (Google Maps)", url=maps_url, use_container_width=True)

            with btn_col2:
                if not is_done:
                    if st.button(
                        f"✅ Tandai Terkirim",
                        key=f"deliver_{stop.id}",
                        disabled=not is_started,
                        use_container_width=True,
                    ):
                        GLOBAL_STORE.mark_delivered(stop.id)
                        GLOBAL_STORE.update_courier_location(
                            courier_id=active_courier_id,
                            vehicle=route.vehicle_id,
                            lat=stop.lat,
                            lng=stop.lng,
                            speed=35.0,
                        )
                        st.success(f"Paket untuk {stop.name} berhasil ditandai selesai!")
                        st.rerun()
                else:
                    deliv_time = shipment.delivered_at or "Selesai"
                    st.caption(f"Terkirim pada: {deliv_time}")

            st.markdown("<div style='margin-bottom: 14px;'></div>", unsafe_allow_html=True)
