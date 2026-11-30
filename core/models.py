from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple


FUEL_COST_PER_LITER: float = 13500.0
DEFAULT_HAZARD_PENALTY_WEIGHT: float = 25.0


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Customer:
    id: str
    name: str
    lat: float
    lng: float
    demand: float

    # Alias nama field agar selaras dengan class diagram proposal.
    @property
    def idPelanggan(self) -> str:
        return self.id

    @property
    def latitude(self) -> float:
        return self.lat

    @property
    def longitude(self) -> float:
        return self.lng

    @property
    def demandKg(self) -> float:
        return self.demand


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
    penalty_weight: float = DEFAULT_HAZARD_PENALTY_WEIGHT


@dataclass
class VehicleSpec:
    """Konfigurasi armada yang diatur dispatcher dari dashboard."""

    vehicle_type: str  # "Motor", "Mobil Van", "Truk Kargo"
    count: int
    capacity: float  # kg
    cost_per_km: float  # IDR per km
    fuel_base: Optional[float] = None  # L/km saat kosong
    fuel_load_factor: Optional[float] = None  # L/km per kg muatan
    empty_weight_kg: float = 0.0
    avg_speed_kmh: Optional[float] = None


# Nilai default LFCM & karakteristik operasional tiap tipe armada.
VEHICLE_DEFAULTS: Dict[str, Dict[str, float]] = {
    "Motor": {
        "capacity": 60.0,
        "cost_per_km": 1500.0,
        "fuel_base": 0.025,
        "fuel_load_factor": 0.0004,
        "empty_weight_kg": 120.0,
        "avg_speed_kmh": 35.0,
    },
    "Mobil Van": {
        "capacity": 300.0,
        "cost_per_km": 3500.0,
        "fuel_base": 0.09,
        "fuel_load_factor": 0.00008,
        "empty_weight_kg": 1800.0,
        "avg_speed_kmh": 30.0,
    },
    "Truk Kargo": {
        "capacity": 600.0,
        "cost_per_km": 6000.0,
        "fuel_base": 0.2,
        "fuel_load_factor": 0.00003,
        "empty_weight_kg": 4500.0,
        "avg_speed_kmh": 25.0,
    },
}


class ArmadaKendaraan(ABC):
    """Abstract base class armada heterogen (HFVRP).

    Setiap subclass memiliki karakteristik kapasitas, konsumsi BBM, dan
    biaya operasional sendiri. Model konsumsi BBM mengikuti LFCM:

        liter/km = fuel_base + fuel_load_factor * beban_kg
    """

    vehicle_type: str = "Armada"

    def __init__(
        self,
        id_armada: str,
        kapasitas_maks_kg: float,
        biaya_per_km: float,
        fuel_base: float,
        fuel_load_factor: float,
        empty_weight_kg: float = 0.0,
        avg_speed_kmh: float = 30.0,
        fuel_cost_per_liter: float = FUEL_COST_PER_LITER,
    ) -> None:
        self.id_armada = id_armada
        self.kapasitas_maks_kg = float(kapasitas_maks_kg)
        self.biaya_per_km = float(biaya_per_km)
        self.fuel_base = float(fuel_base)
        self.fuel_load_factor = float(fuel_load_factor)
        self.empty_weight_kg = float(empty_weight_kg)
        self.avg_speed_kmh = max(1.0, float(avg_speed_kmh))
        self.fuel_cost_per_liter = float(fuel_cost_per_liter)

    # Alias agar kode lama/DB mudah membaca istilah Inggris.
    @property
    def vehicle_id(self) -> str:
        return self.id_armada

    @property
    def capacity(self) -> float:
        return self.kapasitas_maks_kg

    @property
    def cost_per_km(self) -> float:
        return self.biaya_per_km

    # Alias camelCase sesuai class diagram proposal.
    @property
    def idArmada(self) -> str:
        return self.id_armada

    @property
    def kapasitasMaksKg(self) -> float:
        return self.kapasitas_maks_kg

    @property
    def rasioKonsumsiBBM(self) -> float:
        return self.fuel_base

    def hitung_konsumsi_bbm(self, jarak_km: float, beban_kg: float) -> float:
        """LFCM: konsumsi BBM dipengaruhi jarak dan muatan aktual."""
        return jarak_km * (self.fuel_base + self.fuel_load_factor * max(0.0, beban_kg))

    def estimasi_waktu_jam(self, jarak_km: float) -> float:
        return jarak_km / self.avg_speed_kmh

    @abstractmethod
    def hitung_estimasi_biaya(self, jarak_km: float, beban_kg: float) -> float:
        """Total biaya operasional (tarif km + BBM) untuk satu leg."""
        raise NotImplementedError


class KurirMotor(ArmadaKendaraan):
    vehicle_type = "Motor"
    bisa_masuk_gang_sempit = True

    def hitung_estimasi_biaya(self, jarak_km: float, beban_kg: float) -> float:
        fuel = self.hitung_konsumsi_bbm(jarak_km, beban_kg)
        return (jarak_km * self.biaya_per_km) + (fuel * self.fuel_cost_per_liter)


class KurirMobil(ArmadaKendaraan):
    vehicle_type = "Mobil Van"
    volume_bagasi_kubik = 4.0

    def hitung_estimasi_biaya(self, jarak_km: float, beban_kg: float) -> float:
        fuel = self.hitung_konsumsi_bbm(jarak_km, beban_kg)
        return (jarak_km * self.biaya_per_km) + (fuel * self.fuel_cost_per_liter)


class TrukKargo(ArmadaKendaraan):
    vehicle_type = "Truk Kargo"
    kena_aturan_jam_operasional = True
    penalti_dimensi_besar = 0.10

    def hitung_estimasi_biaya(self, jarak_km: float, beban_kg: float) -> float:
        fuel = self.hitung_konsumsi_bbm(jarak_km, beban_kg)
        tarif = jarak_km * self.biaya_per_km * (1.0 + self.penalti_dimensi_besar)
        return tarif + (fuel * self.fuel_cost_per_liter)


VEHICLE_CLASS_BY_TYPE = {
    "Motor": KurirMotor,
    "Mobil Van": KurirMobil,
    "Truk Kargo": TrukKargo,
}


@dataclass
class RouteStop:
    """Satu pemberhentian pada rute beserta muatan kendaraan saat itu."""

    sequence: int
    customer: Customer
    leg_distance: float
    remaining_load: float

    # Properti delegasi agar konsumen lama tetap bisa memakai stop.id, stop.lat, dst.
    @property
    def id(self) -> str:
        return self.customer.id

    @property
    def name(self) -> str:
        return self.customer.name

    @property
    def lat(self) -> float:
        return self.customer.lat

    @property
    def lng(self) -> float:
        return self.customer.lng

    @property
    def demand(self) -> float:
        return self.customer.demand


@dataclass
class Route:
    vehicle_id: str
    vehicle_type: str
    capacity: float
    cost_per_km: float
    stops: List[RouteStop] = field(default_factory=list)
    distance: float = 0.0  # km
    load: float = 0.0  # kg
    fuel: float = 0.0  # Liters (LFCM)
    cost: float = 0.0  # IDR
    hazard_hits: int = 0
    assigned_courier: Optional[str] = None
    estimated_time: float = 0.0  # hours

    # Alias camelCase sesuai class diagram proposal.
    @property
    def urutanKunjungan(self) -> List[RouteStop]:
        return self.stops

    @property
    def estimasiWaktu(self) -> float:
        return self.estimated_time

    @property
    def jarakTempuh(self) -> float:
        return self.distance

    @property
    def biayaOperasional(self) -> float:
        return self.cost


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
    total_time: float = 0.0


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
    route_id: Optional[int] = None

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
    route_id: Optional[int] = None


# Alias nama entity agar selaras dengan class diagram proposal.
Pelanggan = Customer
RuteKurir = Route
ZonaMacet = HazardZone

