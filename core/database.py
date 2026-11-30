from __future__ import annotations

import json
import os
import sqlite3
import threading
from typing import Any, Dict, List, Optional, Tuple

from core.models import (
    Customer,
    Depot,
    HazardZone,
    OptimizationResult,
    Route,
    RouteStop,
    Shipment,
    VehicleSpec,
    utc_now_iso,
)


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "data", "logisai.db")


SCHEMA = """
CREATE TABLE IF NOT EXISTS company (
    company_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    depot_latitude REAL NOT NULL,
    depot_longitude REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS app_user (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    username TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    display_name TEXT,
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS vehicle (
    vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    vehicle_code TEXT NOT NULL,
    vehicle_name TEXT NOT NULL,
    vehicle_type TEXT NOT NULL,
    capacity_kg REAL NOT NULL,
    empty_weight_kg REAL NOT NULL DEFAULT 0,
    fuel_efficiency REAL NOT NULL DEFAULT 0,
    fuel_load_factor REAL NOT NULL DEFAULT 0,
    avg_speed_kmh REAL NOT NULL DEFAULT 30,
    cost_per_km REAL NOT NULL DEFAULT 0,
    last_seen_optimization_id INTEGER,
    UNIQUE (company_id, vehicle_code),
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS node (
    node_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    external_id TEXT NOT NULL,
    node_name TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    demand_kg REAL NOT NULL DEFAULT 0,
    is_depot INTEGER NOT NULL DEFAULT 0,
    last_seen_optimization_id INTEGER,
    UNIQUE (company_id, external_id),
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS hazard_zone (
    zone_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    zone_name TEXT NOT NULL,
    severity TEXT NOT NULL DEFAULT 'High',
    description TEXT DEFAULT '',
    penalty_weight REAL NOT NULL DEFAULT 25.0,
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS hazard_vertex (
    vertex_id INTEGER PRIMARY KEY AUTOINCREMENT,
    zone_id INTEGER NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    sequence_order INTEGER NOT NULL,
    FOREIGN KEY (zone_id) REFERENCES hazard_zone(zone_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS route_optimization (
    optimization_id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL,
    execution_time TEXT NOT NULL,
    total_nodes_processed INTEGER NOT NULL,
    total_fleet_distance_km REAL NOT NULL,
    total_fleet_fuel_liters REAL NOT NULL,
    final_fitness_score REAL NOT NULL,
    total_fleet_cost_idr REAL NOT NULL DEFAULT 0,
    total_hazard_hits INTEGER NOT NULL DEFAULT 0,
    total_time_hours REAL NOT NULL DEFAULT 0,
    history_json TEXT NOT NULL DEFAULT '[]',
    FOREIGN KEY (company_id) REFERENCES company(company_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS optimized_route (
    route_id INTEGER PRIMARY KEY AUTOINCREMENT,
    optimization_id INTEGER NOT NULL,
    vehicle_id INTEGER,
    route_sequence INTEGER NOT NULL,
    courier_id TEXT,
    total_distance_km REAL NOT NULL,
    total_load_kg REAL NOT NULL,
    estimated_fuel_consumed REAL NOT NULL,
    estimated_time_hours REAL NOT NULL DEFAULT 0,
    total_cost_idr REAL NOT NULL DEFAULT 0,
    hazard_hits INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (optimization_id) REFERENCES route_optimization(optimization_id) ON DELETE CASCADE,
    FOREIGN KEY (vehicle_id) REFERENCES vehicle(vehicle_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS route_stop (
    stop_id INTEGER PRIMARY KEY AUTOINCREMENT,
    route_id INTEGER NOT NULL,
    node_id INTEGER NOT NULL,
    stop_order INTEGER NOT NULL,
    leg_distance_km REAL NOT NULL DEFAULT 0,
    current_vehicle_load REAL NOT NULL DEFAULT 0,
    delivery_status TEXT NOT NULL DEFAULT 'Draft',
    delivered_at TEXT,
    started_at TEXT,
    updated_at TEXT,
    status_history TEXT NOT NULL DEFAULT '[]',
    UNIQUE (route_id, stop_order),
    FOREIGN KEY (route_id) REFERENCES optimized_route(route_id) ON DELETE CASCADE,
    FOREIGN KEY (node_id) REFERENCES node(node_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS courier_location (
    location_id INTEGER PRIMARY KEY AUTOINCREMENT,
    route_id INTEGER,
    courier_id TEXT NOT NULL,
    vehicle_code TEXT,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    accuracy REAL NOT NULL DEFAULT 5.0,
    speed REAL NOT NULL DEFAULT 0.0,
    heading REAL NOT NULL DEFAULT 0.0,
    recorded_at TEXT NOT NULL,
    FOREIGN KEY (route_id) REFERENCES optimized_route(route_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_node_company ON node(company_id);
CREATE INDEX IF NOT EXISTS idx_route_optimization_company ON route_optimization(company_id);
CREATE INDEX IF NOT EXISTS idx_optimized_route_optimization ON optimized_route(optimization_id);
CREATE INDEX IF NOT EXISTS idx_route_stop_route ON route_stop(route_id);
CREATE INDEX IF NOT EXISTS idx_courier_location_route ON courier_location(route_id);
"""


class Database:
    """Lapisan persistence SQLite untuk skema ERD LogisAI."""

    def __init__(self, path: Optional[str] = None) -> None:
        self.path = path or os.getenv("LOGISAI_DB_PATH", DEFAULT_DB_PATH)
        if self.path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)

        self._lock = threading.RLock()
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        if self.path != ":memory:":
            self._conn.execute("PRAGMA journal_mode = WAL")
        self.init_schema()

    def init_schema(self) -> None:
        with self._lock, self._conn:
            self._conn.executescript(SCHEMA)

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # ------------------------------------------------------------------
    # Master data
    # ------------------------------------------------------------------
    def ensure_company(
        self, name: str, depot_latitude: float, depot_longitude: float
    ) -> int:
        with self._lock, self._conn:
            row = self._conn.execute(
                "SELECT company_id FROM company ORDER BY company_id LIMIT 1"
            ).fetchone()
            if row:
                company_id = int(row["company_id"])
                self._conn.execute(
                    """
                    UPDATE company
                    SET name = ?, depot_latitude = ?, depot_longitude = ?
                    WHERE company_id = ?
                    """,
                    (name, float(depot_latitude), float(depot_longitude), company_id),
                )
                return company_id

            cursor = self._conn.execute(
                """
                INSERT INTO company (name, depot_latitude, depot_longitude)
                VALUES (?, ?, ?)
                """,
                (name, float(depot_latitude), float(depot_longitude)),
            )
            return int(cursor.lastrowid)

    def seed_users(
        self, users: Dict[str, Tuple[str, str, str]], company_id: int
    ) -> None:
        with self._lock, self._conn:
            for username, (password_hash, role, display_name) in users.items():
                self._conn.execute(
                    """
                    INSERT INTO app_user
                        (company_id, username, role, password_hash, display_name)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(username) DO UPDATE SET
                        company_id = excluded.company_id,
                        role = excluded.role,
                        password_hash = excluded.password_hash,
                        display_name = excluded.display_name
                    """,
                    (company_id, username, role, password_hash, display_name),
                )

    def _upsert_vehicle(
        self,
        company_id: int,
        vehicle_code: str,
        vehicle_type: str,
        capacity: float,
        empty_weight_kg: float,
        fuel_efficiency: float,
        fuel_load_factor: float,
        avg_speed_kmh: float,
        cost_per_km: float,
        optimization_id: Optional[int] = None,
    ) -> None:
        self._conn.execute(
            """
            INSERT INTO vehicle (
                company_id, vehicle_code, vehicle_name, vehicle_type,
                capacity_kg, empty_weight_kg, fuel_efficiency,
                fuel_load_factor, avg_speed_kmh, cost_per_km,
                last_seen_optimization_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(company_id, vehicle_code) DO UPDATE SET
                vehicle_name = excluded.vehicle_name,
                vehicle_type = excluded.vehicle_type,
                capacity_kg = excluded.capacity_kg,
                empty_weight_kg = excluded.empty_weight_kg,
                fuel_efficiency = excluded.fuel_efficiency,
                fuel_load_factor = excluded.fuel_load_factor,
                avg_speed_kmh = excluded.avg_speed_kmh,
                cost_per_km = excluded.cost_per_km,
                last_seen_optimization_id = excluded.last_seen_optimization_id
            """,
            (
                company_id,
                vehicle_code,
                vehicle_code,
                vehicle_type,
                float(capacity),
                float(empty_weight_kg),
                float(fuel_efficiency),
                float(fuel_load_factor),
                float(avg_speed_kmh),
                float(cost_per_km),
                optimization_id,
            ),
        )

    def _upsert_node(
        self,
        company_id: int,
        external_id: str,
        node_name: str,
        latitude: float,
        longitude: float,
        demand_kg: float,
        is_depot: bool,
        optimization_id: Optional[int],
    ) -> None:
        self._conn.execute(
            """
            INSERT INTO node (
                company_id, external_id, node_name, latitude, longitude,
                demand_kg, is_depot, last_seen_optimization_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(company_id, external_id) DO UPDATE SET
                node_name = excluded.node_name,
                latitude = excluded.latitude,
                longitude = excluded.longitude,
                demand_kg = excluded.demand_kg,
                is_depot = excluded.is_depot,
                last_seen_optimization_id = excluded.last_seen_optimization_id
            """,
            (
                company_id,
                external_id,
                node_name,
                float(latitude),
                float(longitude),
                float(demand_kg),
                1 if is_depot else 0,
                optimization_id,
            ),
        )

    def _replace_hazards(
        self, company_id: int, hazards: List[HazardZone]
    ) -> None:
        self._conn.execute("DELETE FROM hazard_zone WHERE company_id = ?", (company_id,))
        for hazard in hazards:
            cursor = self._conn.execute(
                """
                INSERT INTO hazard_zone
                    (company_id, zone_name, severity, description, penalty_weight)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    company_id,
                    hazard.name,
                    hazard.severity,
                    hazard.description,
                    float(hazard.penalty_weight),
                ),
            )
            zone_id = int(cursor.lastrowid)
            for order, (lng, lat) in enumerate(hazard.coords, start=1):
                self._conn.execute(
                    """
                    INSERT INTO hazard_vertex
                        (zone_id, latitude, longitude, sequence_order)
                    VALUES (?, ?, ?, ?)
                    """,
                    (zone_id, float(lat), float(lng), order),
                )

    # ------------------------------------------------------------------
    # Optimization persistence
    # ------------------------------------------------------------------
    def save_optimization(
        self,
        company_id: int,
        result: OptimizationResult,
        depot: Depot,
        fleet_specs: List[VehicleSpec],
        customers: List[Customer],
        hazards: List[HazardZone],
    ) -> int:
        now = utc_now_iso()

        with self._lock, self._conn:
            self._conn.execute(
                """
                UPDATE company
                SET name = ?, depot_latitude = ?, depot_longitude = ?
                WHERE company_id = ?
                """,
                (depot.name, float(depot.lat), float(depot.lng), company_id),
            )

            cursor = self._conn.execute(
                """
                INSERT INTO route_optimization (
                    company_id, execution_time, total_nodes_processed,
                    total_fleet_distance_km, total_fleet_fuel_liters,
                    final_fitness_score, total_fleet_cost_idr,
                    total_hazard_hits, total_time_hours, history_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    company_id,
                    now,
                    len(customers),
                    float(result.total_distance),
                    float(result.total_fuel),
                    float(result.fitness),
                    float(result.total_cost),
                    int(result.hazard_hits),
                    float(result.total_time),
                    json.dumps(result.history, ensure_ascii=False),
                ),
            )
            optimization_id = int(cursor.lastrowid)

            for spec in fleet_specs:
                for idx in range(spec.count):
                    code = f"{spec.vehicle_type} #{idx + 1}"
                    defaults = {
                        "Motor": (0.025, 0.0004, 120.0, 35.0),
                        "Mobil Van": (0.09, 0.00008, 1800.0, 30.0),
                        "Truk Kargo": (0.2, 0.00003, 4500.0, 25.0),
                    }.get(spec.vehicle_type, (0.05, 0.0001, 0.0, 30.0))
                    self._upsert_vehicle(
                        company_id=company_id,
                        vehicle_code=code,
                        vehicle_type=spec.vehicle_type,
                        capacity=spec.capacity,
                        empty_weight_kg=spec.empty_weight_kg or defaults[2],
                        fuel_efficiency=(
                            spec.fuel_base
                            if spec.fuel_base is not None
                            else defaults[0]
                        ),
                        fuel_load_factor=(
                            spec.fuel_load_factor
                            if spec.fuel_load_factor is not None
                            else defaults[1]
                        ),
                        avg_speed_kmh=(
                            spec.avg_speed_kmh
                            if spec.avg_speed_kmh is not None
                            else defaults[3]
                        ),
                        cost_per_km=spec.cost_per_km,
                        optimization_id=optimization_id,
                    )

            self._upsert_node(
                company_id,
                external_id="DEPOT",
                node_name=depot.name,
                latitude=depot.lat,
                longitude=depot.lng,
                demand_kg=0.0,
                is_depot=True,
                optimization_id=optimization_id,
            )
            for customer in customers:
                self._upsert_node(
                    company_id,
                    external_id=customer.id,
                    node_name=customer.name,
                    latitude=customer.lat,
                    longitude=customer.lng,
                    demand_kg=customer.demand,
                    is_depot=False,
                    optimization_id=optimization_id,
                )

            self._replace_hazards(company_id, hazards)

            for route_sequence, route in enumerate(result.routes, start=1):
                vehicle_row = self._conn.execute(
                    """
                    SELECT vehicle_id
                    FROM vehicle
                    WHERE company_id = ? AND vehicle_code = ?
                    """,
                    (company_id, route.vehicle_id),
                ).fetchone()
                vehicle_id = int(vehicle_row["vehicle_id"]) if vehicle_row else None

                route_cursor = self._conn.execute(
                    """
                    INSERT INTO optimized_route (
                        optimization_id, vehicle_id, route_sequence, courier_id,
                        total_distance_km, total_load_kg, estimated_fuel_consumed,
                        estimated_time_hours, total_cost_idr, hazard_hits
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        optimization_id,
                        vehicle_id,
                        route_sequence,
                        route.assigned_courier,
                        float(route.distance),
                        float(route.load),
                        float(route.fuel),
                        float(route.estimated_time),
                        float(route.cost),
                        int(route.hazard_hits),
                    ),
                )
                route_id = int(route_cursor.lastrowid)

                for stop in route.stops:
                    node_row = self._conn.execute(
                        """
                        SELECT node_id
                        FROM node
                        WHERE company_id = ? AND external_id = ?
                        """,
                        (company_id, stop.id),
                    ).fetchone()
                    if not node_row:
                        continue
                    self._conn.execute(
                        """
                        INSERT INTO route_stop (
                            route_id, node_id, stop_order, leg_distance_km,
                            current_vehicle_load, delivery_status, updated_at,
                            status_history
                        )
                        VALUES (?, ?, ?, ?, ?, 'Draft', ?, '[]')
                        """,
                        (
                            route_id,
                            int(node_row["node_id"]),
                            int(stop.sequence),
                            float(stop.leg_distance),
                            float(stop.remaining_load),
                            now,
                        ),
                    )

        return optimization_id

    # ------------------------------------------------------------------
    # Operational updates
    # ------------------------------------------------------------------
    def update_route_stop_status(
        self, customer_id: str, status: str, timestamp: Optional[str] = None
    ) -> bool:
        at = timestamp or utc_now_iso()
        with self._lock, self._conn:
            row = self._conn.execute(
                """
                SELECT rs.stop_id, rs.status_history
                FROM route_stop rs
                JOIN node n ON n.node_id = rs.node_id
                JOIN optimized_route r ON r.route_id = rs.route_id
                WHERE n.external_id = ?
                  AND r.optimization_id = (
                      SELECT MAX(optimization_id) FROM route_optimization
                  )
                ORDER BY rs.stop_id DESC
                LIMIT 1
                """,
                (customer_id,),
            ).fetchone()
            if not row:
                return False

            history = self._read_history(row["status_history"])
            history.append({"status": status, "at": at})
            self._conn.execute(
                """
                UPDATE route_stop
                SET delivery_status = ?,
                    started_at = COALESCE(started_at, ?),
                    delivered_at = COALESCE(delivered_at, ?),
                    updated_at = ?,
                    status_history = ?
                WHERE stop_id = ?
                """,
                (
                    status,
                    at if status == "Out For Delivery" else None,
                    at if status == "Completed" else None,
                    at,
                    json.dumps(history, ensure_ascii=False),
                    int(row["stop_id"]),
                ),
            )
            return True

    def update_route_stops_for_courier(
        self, courier_id: str, status: str, timestamp: Optional[str] = None
    ) -> int:
        at = timestamp or utc_now_iso()
        updated = 0
        with self._lock, self._conn:
            rows = self._conn.execute(
                """
                SELECT rs.stop_id, rs.status_history
                FROM route_stop rs
                JOIN optimized_route r ON r.route_id = rs.route_id
                WHERE r.courier_id = ? AND rs.delivery_status = 'Draft'
                  AND r.optimization_id = (
                      SELECT MAX(optimization_id) FROM route_optimization
                  )
                """,
                (courier_id,),
            ).fetchall()

            for row in rows:
                history = self._read_history(row["status_history"])
                history.append({"status": status, "at": at})
                self._conn.execute(
                    """
                    UPDATE route_stop
                    SET delivery_status = ?,
                        started_at = COALESCE(started_at, ?),
                        updated_at = ?,
                        status_history = ?
                    WHERE stop_id = ?
                    """,
                    (
                        status,
                        at if status == "Out For Delivery" else None,
                        at,
                        json.dumps(history, ensure_ascii=False),
                        int(row["stop_id"]),
                    ),
                )
                updated += 1
        return updated

    def save_courier_location(
        self,
        courier_id: str,
        vehicle: str,
        latitude: float,
        longitude: float,
        accuracy: float = 5.0,
        speed: float = 0.0,
        heading: float = 0.0,
        route_id: Optional[int] = None,
        timestamp: Optional[str] = None,
    ) -> None:
        at = timestamp or utc_now_iso()
        with self._lock, self._conn:
            if route_id is None:
                row = self._conn.execute(
                    """
                    SELECT route_id
                    FROM optimized_route
                    WHERE courier_id = ?
                    ORDER BY route_id DESC
                    LIMIT 1
                    """,
                    (courier_id,),
                ).fetchone()
                route_id = int(row["route_id"]) if row else None

            self._conn.execute(
                """
                INSERT INTO courier_location (
                    route_id, courier_id, vehicle_code, latitude, longitude,
                    accuracy, speed, heading, recorded_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    route_id,
                    courier_id,
                    vehicle,
                    float(latitude),
                    float(longitude),
                    float(accuracy),
                    float(speed),
                    float(heading),
                    at,
                ),
            )

    # ------------------------------------------------------------------
    # Restore latest state
    # ------------------------------------------------------------------
    def load_latest_state(self, company_id: int) -> Optional[Dict[str, Any]]:
        with self._lock:
            company = self._conn.execute(
                "SELECT * FROM company WHERE company_id = ?", (company_id,)
            ).fetchone()
            if not company:
                return None

            optimization = self._conn.execute(
                """
                SELECT *
                FROM route_optimization
                WHERE company_id = ?
                ORDER BY optimization_id DESC
                LIMIT 1
                """,
                (company_id,),
            ).fetchone()
            if not optimization:
                return None

            optimization_id = int(optimization["optimization_id"])
            depot = Depot(
                name=str(company["name"]),
                lat=float(company["depot_latitude"]),
                lng=float(company["depot_longitude"]),
            )

            vehicle_rows = self._conn.execute(
                """
                SELECT *
                FROM vehicle
                WHERE company_id = ? AND last_seen_optimization_id = ?
                ORDER BY vehicle_id
                """,
                (company_id, optimization_id),
            ).fetchall()
            fleet_specs = self._build_fleet_specs(vehicle_rows)

            node_rows = self._conn.execute(
                """
                SELECT *
                FROM node
                WHERE company_id = ? AND is_depot = 0
                  AND last_seen_optimization_id = ?
                ORDER BY node_id
                """,
                (company_id, optimization_id),
            ).fetchall()
            customers = [
                Customer(
                    id=str(row["external_id"]),
                    name=str(row["node_name"]),
                    lat=float(row["latitude"]),
                    lng=float(row["longitude"]),
                    demand=float(row["demand_kg"]),
                )
                for row in node_rows
            ]

            hazards = self._load_hazards(company_id)

            route_rows = self._conn.execute(
                """
                SELECT r.*, v.vehicle_code, v.vehicle_type, v.capacity_kg,
                       v.cost_per_km
                FROM optimized_route r
                LEFT JOIN vehicle v ON v.vehicle_id = r.vehicle_id
                WHERE r.optimization_id = ?
                ORDER BY r.route_sequence
                """,
                (optimization_id,),
            ).fetchall()

            routes: List[Route] = []
            shipments: Dict[str, Shipment] = {}
            courier_routes: Dict[str, dict] = {}
            courier_started_at: Dict[str, str] = {}
            route_ids: List[int] = []

            for route_row in route_rows:
                route_id = int(route_row["route_id"])
                route_ids.append(route_id)
                stop_rows = self._conn.execute(
                    """
                    SELECT rs.*, n.external_id, n.node_name, n.latitude,
                           n.longitude, n.demand_kg
                    FROM route_stop rs
                    JOIN node n ON n.node_id = rs.node_id
                    WHERE rs.route_id = ?
                    ORDER BY rs.stop_order
                    """,
                    (route_id,),
                ).fetchall()

                route_stops: List[RouteStop] = []
                for stop_row in stop_rows:
                    customer = Customer(
                        id=str(stop_row["external_id"]),
                        name=str(stop_row["node_name"]),
                        lat=float(stop_row["latitude"]),
                        lng=float(stop_row["longitude"]),
                        demand=float(stop_row["demand_kg"]),
                    )
                    route_stops.append(
                        RouteStop(
                            sequence=int(stop_row["stop_order"]),
                            customer=customer,
                            leg_distance=float(stop_row["leg_distance_km"]),
                            remaining_load=float(stop_row["current_vehicle_load"]),
                        )
                    )

                    shipment = Shipment(
                        id=customer.id,
                        name=customer.name,
                        lat=customer.lat,
                        lng=customer.lng,
                        demand=customer.demand,
                        status=str(stop_row["delivery_status"]),
                        assigned_courier=route_row["courier_id"],
                        vehicle=route_row["vehicle_code"],
                        created_at=str(optimization["execution_time"]),
                        started_at=stop_row["started_at"],
                        delivered_at=stop_row["delivered_at"],
                        updated_at=stop_row["updated_at"]
                        or str(optimization["execution_time"]),
                        history=self._read_history(stop_row["status_history"]),
                        route_id=route_id,
                    )
                    shipments[customer.id] = shipment

                route = Route(
                    vehicle_id=str(route_row["vehicle_code"] or "Armada"),
                    vehicle_type=str(route_row["vehicle_type"] or "Armada"),
                    capacity=float(route_row["capacity_kg"] or 0.0),
                    cost_per_km=float(route_row["cost_per_km"] or 0.0),
                    stops=route_stops,
                    distance=float(route_row["total_distance_km"]),
                    load=float(route_row["total_load_kg"]),
                    fuel=float(route_row["estimated_fuel_consumed"]),
                    cost=float(route_row["total_cost_idr"]),
                    hazard_hits=int(route_row["hazard_hits"]),
                    assigned_courier=route_row["courier_id"],
                    estimated_time=float(route_row["estimated_time_hours"]),
                )
                routes.append(route)

                if route.assigned_courier:
                    courier_routes[route.assigned_courier] = {
                        "route": route,
                        "depot": depot,
                    }
                    started_values = [
                        str(stop_row["started_at"])
                        for stop_row in stop_rows
                        if stop_row["started_at"]
                    ]
                    if started_values:
                        courier_started_at[route.assigned_courier] = min(started_values)

            # Pelanggan yang tidak masuk rute mana pun pada optimasi terakhir.
            assigned_node_ids = {
                int(row["node_id"])
                for row in self._conn.execute(
                    """
                    SELECT rs.node_id
                    FROM route_stop rs
                    JOIN optimized_route r ON r.route_id = rs.route_id
                    WHERE r.optimization_id = ?
                    """,
                    (optimization_id,),
                ).fetchall()
            }
            for node_row in node_rows:
                external_id = str(node_row["external_id"])
                if external_id in shipments:
                    continue
                if int(node_row["node_id"]) in assigned_node_ids:
                    continue
                shipments[external_id] = Shipment(
                    id=external_id,
                    name=str(node_row["node_name"]),
                    lat=float(node_row["latitude"]),
                    lng=float(node_row["longitude"]),
                    demand=float(node_row["demand_kg"]),
                    status="Draft",
                    created_at=str(optimization["execution_time"]),
                    updated_at=str(optimization["execution_time"]),
                )

            courier_locations = self._load_courier_locations(route_ids)

            result = OptimizationResult(
                routes=routes,
                fitness=float(optimization["final_fitness_score"]),
                total_distance=float(optimization["total_fleet_distance_km"]),
                total_fuel=float(optimization["total_fleet_fuel_liters"]),
                total_cost=float(optimization["total_fleet_cost_idr"]),
                hazard_hits=int(optimization["total_hazard_hits"]),
                unassigned=[],
                history=self._read_history(optimization["history_json"]),
                total_time=float(optimization["total_time_hours"]),
            )

            # Konversi shipment tanpa rute menjadi Customer untuk field unassigned.
            unassigned_customers = [
                Customer(
                    id=shipment.id,
                    name=shipment.name,
                    lat=shipment.lat,
                    lng=shipment.lng,
                    demand=shipment.demand,
                )
                for shipment in shipments.values()
                if shipment.assigned_courier is None
            ]
            result.unassigned = unassigned_customers

            return {
                "depot": depot,
                "customers": customers,
                "hazards": hazards,
                "fleet_specs": fleet_specs,
                "last_result": result,
                "shipments": shipments,
                "courier_routes": courier_routes,
                "courier_started_at": courier_started_at,
                "courier_locations": courier_locations,
            }

    def _build_fleet_specs(self, vehicle_rows: List[sqlite3.Row]) -> List[VehicleSpec]:
        grouped: Dict[str, Dict[str, Any]] = {}
        for row in vehicle_rows:
            vehicle_type = str(row["vehicle_type"])
            if vehicle_type not in grouped:
                grouped[vehicle_type] = {
                    "count": 0,
                    "capacity": float(row["capacity_kg"]),
                    "cost_per_km": float(row["cost_per_km"]),
                    "fuel_base": float(row["fuel_efficiency"]),
                    "fuel_load_factor": float(row["fuel_load_factor"]),
                    "empty_weight_kg": float(row["empty_weight_kg"]),
                    "avg_speed_kmh": float(row["avg_speed_kmh"]),
                }
            grouped[vehicle_type]["count"] += 1

        order = ["Motor", "Mobil Van", "Truk Kargo"]
        specs: List[VehicleSpec] = []
        for vehicle_type in order:
            data = grouped.get(vehicle_type)
            if not data:
                continue
            specs.append(
                VehicleSpec(
                    vehicle_type=vehicle_type,
                    count=int(data["count"]),
                    capacity=float(data["capacity"]),
                    cost_per_km=float(data["cost_per_km"]),
                    fuel_base=float(data["fuel_base"]),
                    fuel_load_factor=float(data["fuel_load_factor"]),
                    empty_weight_kg=float(data["empty_weight_kg"]),
                    avg_speed_kmh=float(data["avg_speed_kmh"]),
                )
            )
        return specs

    def _load_hazards(self, company_id: int) -> List[HazardZone]:
        zones = self._conn.execute(
            "SELECT * FROM hazard_zone WHERE company_id = ? ORDER BY zone_id",
            (company_id,),
        ).fetchall()
        hazards: List[HazardZone] = []
        for zone in zones:
            vertices = self._conn.execute(
                """
                SELECT latitude, longitude
                FROM hazard_vertex
                WHERE zone_id = ?
                ORDER BY sequence_order
                """,
                (int(zone["zone_id"]),),
            ).fetchall()
            hazards.append(
                HazardZone(
                    name=str(zone["zone_name"]),
                    coords=[
                        (float(vertex["longitude"]), float(vertex["latitude"]))
                        for vertex in vertices
                    ],
                    severity=str(zone["severity"]),
                    description=str(zone["description"] or ""),
                    penalty_weight=float(zone["penalty_weight"]),
                )
            )
        return hazards

    def _load_courier_locations(self, route_ids: List[int]) -> Dict[str, dict]:
        if not route_ids:
            return {}

        placeholders = ",".join("?" for _ in route_ids)
        rows = self._conn.execute(
            f"""
            SELECT *
            FROM courier_location
            WHERE route_id IN ({placeholders})
            ORDER BY recorded_at, location_id
            """,
            tuple(route_ids),
        ).fetchall()

        grouped: Dict[str, List[sqlite3.Row]] = {}
        for row in rows:
            grouped.setdefault(str(row["courier_id"]), []).append(row)

        locations: Dict[str, dict] = {}
        for courier_id, courier_rows in grouped.items():
            history = [
                {
                    "lat": float(row["latitude"]),
                    "lng": float(row["longitude"]),
                    "at": str(row["recorded_at"]),
                }
                for row in courier_rows[-60:]
            ]
            latest = courier_rows[-1]
            locations[courier_id] = {
                "courier": courier_id,
                "vehicle": latest["vehicle_code"] or "Armada",
                "lat": float(latest["latitude"]),
                "lng": float(latest["longitude"]),
                "accuracy": float(latest["accuracy"]),
                "speed": float(latest["speed"]),
                "heading": float(latest["heading"]),
                "updated_at": str(latest["recorded_at"]),
                "history": history,
            }
        return locations

    @staticmethod
    def _read_history(raw: Any) -> List[dict[str, str]]:
        if not raw:
            return []
        try:
            value = json.loads(raw)
            return value if isinstance(value, list) else []
        except (TypeError, json.JSONDecodeError):
            return []
