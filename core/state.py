from __future__ import annotations

import csv
import json
import os
from typing import Dict, List, Optional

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
            customers.append(
                Customer(
                    id=f"C{counter:02d}",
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

        if geom_type == "Polygon" and coords:
            poly_coords = [(float(pt[0]), float(pt[1])) for pt in coords[0]]
            hazards.append(
                HazardZone(
                    name=name,
                    coords=poly_coords,
                    severity=severity,
                    description=desc,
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
                    )
                )

    return hazards


def load_hazards_from_geojson_path(file_path: str) -> List[HazardZone]:
    with open(file_path, "r", encoding="utf-8") as f:
        return parse_hazards_geojson(f.read())


class GlobalStore:
    def __init__(self):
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
        self.load_default_data()

    def load_default_data(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        csv_path = os.path.join(base_dir, "data", "customers.csv")
        geojson_path = os.path.join(base_dir, "data", "hazards.geojson")

        if os.path.exists(csv_path):
            self.customers = load_customers_from_csv_path(csv_path)

        if os.path.exists(geojson_path):
            self.hazards = load_hazards_from_geojson_path(geojson_path)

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

    def start_courier_route(self, courier_id: str) -> None:
        now = utc_now_iso()
        self.courier_started_at[courier_id] = now
        for shipment in self.shipments.values():
            if shipment.assigned_courier == courier_id and shipment.status == "Draft":
                shipment.set_status("Out For Delivery")

    def update_courier_location(
        self,
        courier_id: str,
        vehicle: str,
        lat: float,
        lng: float,
        accuracy: float = 5.0,
        speed: float = 25.0,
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
            "updated_at": now,
            "history": history,
        }

    def mark_delivered(self, customer_id: str) -> bool:
        if customer_id in self.shipments:
            self.shipments[customer_id].set_status("Completed")
            return True
        return False


# Global singleton instance
GLOBAL_STORE = GlobalStore()
