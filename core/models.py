from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, List, Optional, Tuple


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Customer:
    id: str
    name: str
    lat: float
    lng: float
    demand: float


@dataclass
class Depot:
    name: str = "Depot Jakarta Pusat"
    lat: float = -6.1754
    lng: float = 106.8272


@dataclass
class HazardZone:
    name: str
    coords: List[Tuple[float, float]]  # List of (lng, lat)
    severity: str = "High"
    description: str = ""


@dataclass
class VehicleSpec:
    vehicle_type: str  # "Motor", "Mobil Van", "Truk Kargo"
    count: int
    capacity: float  # kg
    cost_per_km: float  # IDR per km


@dataclass
class RouteStop:
    sequence: int
    customer: Customer
    leg_distance: float
    remaining_load: float


@dataclass
class Route:
    vehicle_id: str
    vehicle_type: str
    capacity: float
    cost_per_km: float
    stops: List[Customer] = field(default_factory=list)
    distance: float = 0.0  # km
    load: float = 0.0  # kg
    fuel: float = 0.0  # Liters (LFCM)
    cost: float = 0.0  # IDR
    hazard_hits: int = 0
    assigned_courier: Optional[str] = None


@dataclass
class OptimizationResult:
    routes: List[Route]
    fitness: float
    total_distance: float
    total_fuel: float
    total_cost: float
    hazard_hits: int
    unassigned: List[Customer]
    history: List[dict[str, Any]] = field(default_factory=list)


SHIPMENT_STAGES = [
    "Draft",
    "Confirmed",
    "Ready For Pickup",
    "Picked Up",
    "At Warehouse",
    "Delivery Routed",
    "Out For Delivery",
    "Completed",
]


@dataclass
class Shipment:
    id: str
    name: str
    lat: float
    lng: float
    demand: float
    status: str = "Draft"
    assigned_courier: Optional[str] = None
    vehicle: Optional[str] = None
    created_at: str = field(default_factory=utc_now_iso)
    started_at: Optional[str] = None
    delivered_at: Optional[str] = None
    updated_at: str = field(default_factory=utc_now_iso)
    history: List[dict[str, str]] = field(default_factory=list)

    def set_status(self, new_status: str) -> None:
        if self.status != new_status:
            now = utc_now_iso()
            self.status = new_status
            self.updated_at = now
            self.history.append({"status": new_status, "at": now})
            if new_status == "Out For Delivery" and not self.started_at:
                self.started_at = now
            elif new_status == "Completed" and not self.delivered_at:
                self.delivered_at = now


@dataclass
class CourierLocation:
    courier: str
    vehicle: str
    lat: float
    lng: float
    accuracy: float = 5.0
    heading: float = 0.0
    speed: float = 0.0
    updated_at: str = field(default_factory=utc_now_iso)
    history: List[dict[str, Any]] = field(default_factory=list)
