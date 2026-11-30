from __future__ import annotations

import csv
import json
import os
from typing import Dict, List, Optional

from core.auth import get_default_users
from core.database import Database
from core.models import (
    Customer,
    Depot,
    HazardZone,
    OptimizationResult,
    Shipment,
    VehicleSpec,
    utc_now_iso,
)


def parse_customers_csv(csv_text: str) -> List[Customer]:
    customers: List[Customer] = []
    lines = csv_text.strip().splitlines()
    if not lines:
        return customers

    reader = csv.reader(lines)
    header = [h.strip().lower() for h in next(reader, [])]

    def find_idx(candidates: List[str]) -> int:
        for idx, col in enumerate(header):
            if any(cand in col for cand in candidates):
                return idx
        return -1

    id_idx = find_idx(["id", "kode", "customer_id"])
    name_idx = find_idx(["name", "nama", "pelanggan", "customer"])
    lat_idx = find_idx(["lat", "latitude", "lintang"])
    lng_idx = find_idx(["lng", "lon", "longitude", "bujur"])
    demand_idx = find_idx(["demand", "berat", "muatan", "kg"])

    if lat_idx == -1 or lng_idx == -1:
        raise ValueError("File CSV harus memiliki kolom 'lat' dan 'lng'.")

    counter = 1
    for row in reader:
        if not row or len(row) <= max(lat_idx, lng_idx):
            continue
        try:
            lat = float(row[lat_idx])
            lng = float(row[lng_idx])
            name = row[name_idx].strip() if name_idx != -1 and row[name_idx].strip() else f"Pelanggan {counter}"
            demand = float(row[demand_idx]) if demand_idx != -1 and row[demand_idx].strip() else 10.0
            provided_id = (
                row[id_idx].strip()
                if id_idx != -1 and id_idx < len(row) and row[id_idx].strip()
                else ""
            )
            customers.append(
                Customer(
                    id=provided_id or f"C{counter:02d}",
                    name=name,
                    lat=lat,
                    lng=lng,
                    demand=demand,
                )
            )
            counter += 1
        except (ValueError, IndexError):
            continue

    return customers


def load_customers_from_csv_path(file_path: str) -> List[Customer]:
    with open(file_path, "r", encoding="utf-8") as f:
        return parse_customers_csv(f.read())


def parse_hazards_geojson(geojson_text: str) -> List[HazardZone]:
    hazards: List[HazardZone] = []
    data = json.loads(geojson_text)
    features = data.get("features", []) if data.get("type") == "FeatureCollection" else [data]

    for idx, feat in enumerate(features, start=1):
        props = feat.get("properties", {})
        geom = feat.get("geometry", feat)
        geom_type = geom.get("type")
        coords = geom.get("coordinates", [])
        name = props.get("name", f"Zona Bahaya {idx}")
        severity = props.get("severity", "High")
        desc = props.get("description", "")
        penalty = float(props.get("penalty_weight", 25.0))

        if geom_type == "Polygon" and coords:
            poly_coords = [(float(pt[0]), float(pt[1])) for pt in coords[0]]
            hazards.append(
                HazardZone(
                    name=name,
                    coords=poly_coords,
                    severity=severity,
                    description=desc,
                    penalty_weight=penalty,
                )
            )
        elif geom_type == "MultiPolygon" and coords:
            for part in coords:
                poly_coords = [(float(pt[0]), float(pt[1])) for pt in part[0]]
                hazards.append(
                    HazardZone(
                        name=name,
                        coords=poly_coords,
                        severity=severity,
                        description=desc,
                        penalty_weight=penalty,
                    )
                )

    return hazards


def load_hazards_from_geojson_path(file_path: str) -> List[HazardZone]:
    with open(file_path, "r", encoding="utf-8") as f:
        return parse_hazards_geojson(f.read())


class StateLogistik:
    """State logistik terpadu (in-memory + persistence SQLite)."""

    def __init__(self, db_path: Optional[str] = None):
        self.depot: Depot = Depot(name="Depot Jakarta Pusat (Hub)", lat=-6.1754, lng=106.8272)
        self.customers: List[Customer] = []
        self.hazards: List[HazardZone] = []
        self.fleet_specs: List[VehicleSpec] = [
            VehicleSpec(vehicle_type="Motor", count=4, capacity=60.0, cost_per_km=1500.0),
            VehicleSpec(vehicle_type="Mobil Van", count=2, capacity=300.0, cost_per_km=3500.0),
            VehicleSpec(vehicle_type="Truk Kargo", count=1, capacity=600.0, cost_per_km=6000.0),
        ]
        self.last_result: Optional[OptimizationResult] = None
        self.shipments: Dict[str, Shipment] = {}
        self.courier_routes: Dict[str, dict] = {}
        self.courier_started_at: Dict[str, str] = {}
        self.courier_locations: Dict[str, dict] = {}
        self.db: Optional[Database] = None
        self.company_id: Optional[int] = None
        self.db_error: Optional[str] = None

        self._init_database(db_path)
        self.load_default_data()
        self._restore_from_db()

    # ------------------------------------------------------------------
    # Database lifecycle
    # ------------------------------------------------------------------
    def _init_database(self, db_path: Optional[str]) -> None:
        try:
            self.db = Database(db_path)
            self.company_id = self.db.ensure_company(
                self.depot.name, self.depot.lat, self.depot.lng
            )
            self.db.seed_users(get_default_users(), self.company_id)
        except Exception as exc:  # pragma: no cover - defensive for demo environments
            self.db = None
            self.company_id = None
            self.db_error = str(exc)

    def _restore_from_db(self) -> None:
        if not self.db or self.company_id is None:
            return
        try:
            state = self.db.load_latest_state(self.company_id)
        except Exception as exc:  # pragma: no cover
            self.db_error = str(exc)
            return

        if not state:
            return

        self.depot = state["depot"]
        self.customers = state["customers"]
        self.hazards = state["hazards"]
        if state["fleet_specs"]:
            self.fleet_specs = state["fleet_specs"]
        self.last_result = state["last_result"]
        self.shipments = state["shipments"]
        self.courier_routes = state["courier_routes"]
        self.courier_started_at = state["courier_started_at"]
        self.courier_locations = state["courier_locations"]

    # ------------------------------------------------------------------
    # Data loading & depot
    # ------------------------------------------------------------------
    def load_default_data(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(base_dir, "data", "customers.csv")
        geojson_path = os.path.join(base_dir, "data", "hazards.geojson")

        if os.path.exists(csv_path):
            self.customers = load_customers_from_csv_path(csv_path)

        if os.path.exists(geojson_path):
            self.hazards = load_hazards_from_geojson_path(geojson_path)

    def set_depot(self, name: str, lat: float, lng: float) -> None:
        self.depot = Depot(name=name, lat=float(lat), lng=float(lng))
        if self.db and self.company_id is not None:
            try:
                self.company_id = self.db.ensure_company(
                    self.depot.name, self.depot.lat, self.depot.lng
                )
            except Exception as exc:  # pragma: no cover
                self.db_error = str(exc)

    # ------------------------------------------------------------------
    # Optimization result & shipment lifecycle
    # ------------------------------------------------------------------
    def set_optimization_result(self, result: OptimizationResult):
        self.last_result = result
        self.shipments.clear()
        self.courier_routes.clear()
        self.courier_started_at.clear()
        self.courier_locations.clear()

        # Initialize shipments and route assignments
        for route in result.routes:
            courier_id = route.assigned_courier or "kurir01"
            self.courier_routes[courier_id] = {
                "route": route,
                "depot": self.depot,
            }
            for stop in route.stops:
                shipment = Shipment(
                    id=stop.id,
                    name=stop.name,
                    lat=stop.lat,
                    lng=stop.lng,
                    demand=stop.demand,
                    status="Draft",
                    assigned_courier=courier_id,
                    vehicle=route.vehicle_id,
                )
                self.shipments[stop.id] = shipment

        for unassigned in result.unassigned:
            self.shipments[unassigned.id] = Shipment(
                id=unassigned.id,
                name=unassigned.name,
                lat=unassigned.lat,
                lng=unassigned.lng,
                demand=unassigned.demand,
                status="Draft",
                assigned_courier=None,
                vehicle=None,
            )

        if self.db and self.company_id is not None:
            try:
                self.db.save_optimization(
                    company_id=self.company_id,
                    result=result,
                    depot=self.depot,
                    fleet_specs=self.fleet_specs,
                    customers=self.customers,
                    hazards=self.hazards,
                )
            except Exception as exc:  # pragma: no cover
                self.db_error = str(exc)

    def start_courier_route(self, courier_id: str) -> None:
        now = utc_now_iso()
        self.courier_started_at[courier_id] = now
        for shipment in self.shipments.values():
            if shipment.assigned_courier == courier_id and shipment.status == "Draft":
                shipment.set_status("Out For Delivery")

        if self.db:
            try:
                self.db.update_route_stops_for_courier(
                    courier_id, "Out For Delivery", now
                )
            except Exception as exc:  # pragma: no cover
                self.db_error = str(exc)

    def update_courier_location(
        self,
        courier_id: str,
        vehicle: str,
        lat: float,
        lng: float,
        accuracy: float = 5.0,
        speed: float = 25.0,
        heading: float = 0.0,
    ) -> None:
        now = utc_now_iso()
        prev = self.courier_locations.get(courier_id, {})
        history = prev.get("history", [])
        history.append({"lat": lat, "lng": lng, "at": now})
        if len(history) > 60:
            history.pop(0)

        self.courier_locations[courier_id] = {
            "courier": courier_id,
            "vehicle": vehicle,
            "lat": lat,
            "lng": lng,
            "accuracy": accuracy,
            "speed": speed,
            "heading": heading,
            "updated_at": now,
            "history": history,
        }

        if self.db:
            try:
                self.db.save_courier_location(
                    courier_id=courier_id,
                    vehicle=vehicle,
                    latitude=lat,
                    longitude=lng,
                    accuracy=accuracy,
                    speed=speed,
                    heading=heading,
                    timestamp=now,
                )
            except Exception as exc:  # pragma: no cover
                self.db_error = str(exc)

    def mark_delivered(self, customer_id: str) -> bool:
        shipment = self.shipments.get(customer_id)
        if not shipment:
            return False

        shipment.set_status("Completed")
        if self.db:
            try:
                self.db.update_route_stop_status(
                    customer_id, "Completed", shipment.delivered_at
                )
            except Exception as exc:  # pragma: no cover
                self.db_error = str(exc)
        return True

    def update_shipment_status(self, customer_id: str, new_status: str) -> bool:
        shipment = self.shipments.get(customer_id)
        if not shipment:
            return False

        shipment.set_status(new_status)
        if self.db:
            try:
                self.db.update_route_stop_status(
                    customer_id, new_status, shipment.updated_at
                )
            except Exception as exc:  # pragma: no cover
                self.db_error = str(exc)
        return True


# Alias agar kompatibel dengan kode lama dan nama class di UML.
GlobalStore = StateLogistik

# Global singleton instance
GLOBAL_STORE = StateLogistik()
