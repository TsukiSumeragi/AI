import hmac
import math
import os
import random
import secrets
import time
from datetime import datetime, timezone
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

app = FastAPI(title="LogisAI - Genetic Algorithm VRP Backend")
bearer = HTTPBearer(auto_error=False)
SESSION_TTL_SECONDS = 8 * 60 * 60
GPS_HISTORY_LIMIT = 120
SHIPMENT_STAGES = (
    "Draft",
    "Confirmed",
    "Ready For Pickup",
    "Picked Up",
    "At Warehouse",
    "Delivery Routed",
    "Out For Delivery",
    "Completed",
)
VEHICLE_TYPES = ("Motor", "Mobil Van", "Truk Kargo")
COST_PER_KM = {"Motor": 1500.0, "Mobil Van": 3500.0, "Truk Kargo": 6000.0}
FUEL_COST_PER_LITER = 13500.0
FUEL_MODEL = {
    "Motor": (0.025, 0.0004),
    "Mobil Van": (0.09, 0.00008),
    "Truk Kargo": (0.2, 0.00003),
}

_sessions: dict[str, dict] = {}
_assignments: dict[str, dict] = {}
_assignment_depots: dict[str, dict] = {}
_optimized_routes: dict[str, dict] = {}
_route_assignees: dict[str, str] = {}
_optimization_depot: dict | None = None
_delivered: dict[str, set[str]] = {}
_shipments: dict[str, dict] = {}
_route_started_at: dict[str, str] = {}
_live_locations: dict[str, dict] = {}
_location_history: dict[str, list[dict]] = {}


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=256)


class CustomerInput(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=200)
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    demand: float = Field(gt=0, le=100000)


class DepotInput(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)


class FleetVehicleInput(BaseModel):
    count: int = Field(ge=0, le=20)
    capacity: float = Field(gt=0, le=100000)
    costPerKm: float | None = Field(default=None, gt=0, le=10000000)


class HazardInput(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    coords: list[tuple[float, float]] = Field(min_length=3, max_length=2000)


class GAParameters(BaseModel):
    popSize: int = Field(ge=2, le=200)
    generations: int = Field(ge=1, le=1000)
    mutationRate: float = Field(ge=0, le=1)


class OptimizeRequest(BaseModel):
    customers: list[CustomerInput] = Field(min_length=1, max_length=500)
    depot: DepotInput
    fleet: dict[str, FleetVehicleInput]
    hazards: list[HazardInput] = Field(default_factory=list, max_length=100)
    params: GAParameters


class ShipmentStatusUpdate(BaseModel):
    status: Literal[
        "Draft",
        "Confirmed",
        "Ready For Pickup",
        "Picked Up",
        "At Warehouse",
        "Delivery Routed",
        "Out For Delivery",
        "Completed",
    ]


class RouteAssignmentInput(BaseModel):
    routeId: str = Field(min_length=1, max_length=120)
    courierUsername: str | None = Field(default=None, min_length=1, max_length=64)


class CourierLocationUpdate(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    accuracy: float | None = Field(default=None, ge=0)
    heading: float | None = Field(default=None, ge=0, le=360)
    speed: float | None = Field(default=None, ge=0)


def _accounts() -> dict[str, tuple[str, Literal["admin", "courier"]]]:
    return {
        os.getenv("LOGISAI_ADMIN_USERNAME", "admin"): (
            os.getenv("LOGISAI_ADMIN_PASSWORD", "password123"),
            "admin",
        ),
        os.getenv("LOGISAI_COURIER_USERNAME", "kurir01"): (
            os.getenv("LOGISAI_COURIER_PASSWORD", "courier123"),
            "courier",
        ),
    }


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/auth/login")
def login(payload: LoginRequest) -> dict[str, str | int]:
    account = _accounts().get(payload.username)
    if account is None or not hmac.compare_digest(account[0], payload.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    token = secrets.token_urlsafe(32)
    _sessions[token] = {
        "username": payload.username,
        "role": account[1],
        "expires_at": time.time() + SESSION_TTL_SECONDS,
    }
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": SESSION_TTL_SECONDS,
        "username": payload.username,
        "role": account[1],
    }


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict[str, str]:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    session = _sessions.get(credentials.credentials)
    if session is None or session["expires_at"] <= time.time():
        _sessions.pop(credentials.credentials, None)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired")
    return {"username": session["username"], "role": session["role"], "token": credentials.credentials}


def require_role(role: Literal["admin", "courier"]):
    def dependency(user: dict[str, str] = Depends(current_user)) -> dict[str, str]:
        if user["role"] != role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return user

    return dependency


@app.post("/api/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(user: dict[str, str] = Depends(current_user)) -> None:
    _sessions.pop(user["token"], None)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _set_shipment_status(customer_id: str, next_status: str) -> dict:
    shipment = _shipments.get(customer_id)
    if shipment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Shipment not found")
    if shipment["status"] != next_status:
        changed_at = _utc_now()
        shipment["status"] = next_status
        shipment["updatedAt"] = changed_at
        shipment["history"].append({"status": next_status, "at": changed_at})
        if next_status == "Out For Delivery" and shipment["startedAt"] is None:
            shipment["startedAt"] = changed_at
        if next_status == "Completed" and shipment["deliveredAt"] is None:
            shipment["deliveredAt"] = changed_at
    return shipment


def _initialize_shipments(solution: dict) -> None:
    global _shipments
    _shipments = {}
    created_at = _utc_now()
    for route in solution["routes"]:
        for stop in route["stops"]:
            _shipments[stop["id"]] = {
                "id": stop["id"],
                "name": stop["name"],
                "demand": stop["demand"],
                "status": "Draft",
                "createdAt": created_at,
                "startedAt": None,
                "deliveredAt": None,
                "updatedAt": created_at,
                "assignedCourier": None,
                "vehicle": route["vehicle"],
                "history": [{"status": "Draft", "at": created_at}],
            }
    for customer in solution["unassigned"]:
        _shipments[customer["id"]] = {
            "id": customer["id"],
            "name": customer["name"],
            "demand": customer["demand"],
            "status": "Draft",
            "createdAt": created_at,
            "startedAt": None,
            "deliveredAt": None,
            "updatedAt": created_at,
            "assignedCourier": None,
            "vehicle": None,
            "history": [{"status": "Draft", "at": created_at}],
        }


def _distance(a: dict, b: dict) -> float:
    radius_km = 6371.0
    lat1, lat2 = math.radians(a["lat"]), math.radians(b["lat"])
    delta_lat = lat2 - lat1
    delta_lng = math.radians(b["lng"] - a["lng"])
    arc = math.sin(delta_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lng / 2) ** 2
    return 2 * radius_km * math.asin(math.sqrt(min(1.0, arc)))


def _point_in_polygon(lng: float, lat: float, coords: list[tuple[float, float]]) -> bool:
    inside = False
    previous = len(coords) - 1
    for current, (current_lng, current_lat) in enumerate(coords):
        previous_lng, previous_lat = coords[previous]
        crosses = (current_lat > lat) != (previous_lat > lat)
        if crosses and lng < (previous_lng - current_lng) * (lat - current_lat) / (previous_lat - current_lat) + current_lng:
            inside = not inside
        previous = current
    return inside


def _segment_hazard_hits(a: dict, b: dict, hazards: list[HazardInput]) -> int:
    hits = 0
    for hazard in hazards:
        for step in range(11):
            fraction = step / 10
            lng = a["lng"] + (b["lng"] - a["lng"]) * fraction
            lat = a["lat"] + (b["lat"] - a["lat"]) * fraction
            if _point_in_polygon(lng, lat, hazard.coords):
                hits += 1
                break
    return hits


def _expand_fleet(request: OptimizeRequest) -> list[dict]:
    unknown_types = set(request.fleet) - set(VEHICLE_TYPES)
    if unknown_types:
        raise HTTPException(status_code=422, detail=f"Unknown vehicle types: {', '.join(sorted(unknown_types))}")
    fleet = []
    for vehicle_type in ("Truk Kargo", "Mobil Van", "Motor"):
        config = request.fleet.get(vehicle_type)
        if config is None:
            continue
        for index in range(config.count):
            fleet.append({
                "vehicle": f"{vehicle_type} #{index + 1}",
                "type": vehicle_type,
                "capacity": config.capacity,
                "costPerKm": config.costPerKm or COST_PER_KM[vehicle_type],
            })
    if not fleet:
        raise HTTPException(status_code=422, detail="Configure at least one vehicle")
    return fleet


def _decode(tour: list[CustomerInput], request: OptimizeRequest, fleet: list[dict]) -> dict:
    routes = []
    next_stop = 0
    depot = request.depot.model_dump()
    for vehicle in fleet:
        stops = []
        load = 0.0
        while next_stop < len(tour) and load + tour[next_stop].demand <= vehicle["capacity"]:
            customer = tour[next_stop]
            stops.append(customer.model_dump())
            load += customer.demand
            next_stop += 1
        if not stops:
            continue

        distance = fuel = cost = 0.0
        hazard_hits = 0
        remaining_load = load
        previous = depot
        base_fuel, load_fuel = FUEL_MODEL[vehicle["type"]]
        for stop in [*stops, depot]:
            leg_distance = _distance(previous, stop)
            distance += leg_distance
            fuel += leg_distance * (base_fuel + load_fuel * remaining_load)
            cost += leg_distance * vehicle["costPerKm"]
            cost += leg_distance * (base_fuel + load_fuel * remaining_load) * FUEL_COST_PER_LITER
            hazard_hits += _segment_hazard_hits(previous, stop, request.hazards)
            remaining_load = max(0.0, remaining_load - stop.get("demand", 0.0))
            previous = stop
        routes.append({
            **vehicle,
            "stops": stops,
            "distance": distance,
            "load": load,
            "fuel": fuel,
            "cost": cost,
            "hazardHits": hazard_hits,
        })

    unassigned = [customer.model_dump() for customer in tour[next_stop:]]
    distance = sum(route["distance"] for route in routes)
    fuel = sum(route["fuel"] for route in routes)
    cost = sum(route["cost"] for route in routes)
    hazard_hits = sum(route["hazardHits"] for route in routes)
    fitness = distance + fuel * 5 + hazard_hits * 25 + len(unassigned) * 1000
    return {
        "routes": routes,
        "fitness": fitness,
        "distance": distance,
        "fuel": fuel,
        "cost": cost,
        "unassigned": unassigned,
    }


def _crossover(parent_a: list[CustomerInput], parent_b: list[CustomerInput]) -> list[CustomerInput]:
    size = len(parent_a)
    if size < 2:
        return list(parent_a)
    left, right = sorted(random.sample(range(size), 2))
    child: list[CustomerInput | None] = [None] * size
    child[left : right + 1] = parent_a[left : right + 1]
    selected_ids = {customer.id for customer in child if customer is not None}
    remaining = [customer for customer in parent_b if customer.id not in selected_ids]
    open_slots = [index for index, customer in enumerate(child) if customer is None]
    for index, customer in zip(open_slots, remaining):
        child[index] = customer
    return [customer for customer in child if customer is not None]


def _mutate(tour: list[CustomerInput], rate: float) -> list[CustomerInput]:
    mutated = list(tour)
    if len(mutated) > 1 and random.random() < rate:
        left, right = sorted(random.sample(range(len(mutated)), 2))
        mutated[left : right + 1] = reversed(mutated[left : right + 1])
    return mutated


def _optimize(request: OptimizeRequest) -> dict:
    customer_ids = [customer.id for customer in request.customers]
    if len(customer_ids) != len(set(customer_ids)):
        raise HTTPException(status_code=422, detail="Customer IDs must be unique")
    fleet = _expand_fleet(request)
    remaining = list(request.customers)
    nearest_tour = []
    current = request.depot.model_dump()
    while remaining:
        closest = min(remaining, key=lambda customer: _distance(current, customer.model_dump()))
        nearest_tour.append(closest)
        remaining.remove(closest)
        current = closest.model_dump()

    population = [nearest_tour]
    population.extend(random.sample(request.customers, len(request.customers)) for _ in range(request.params.popSize - 1))
    best_tour = nearest_tour
    best_solution = _decode(best_tour, request, fleet)
    history = []
    for generation in range(1, request.params.generations + 1):
        scored = [(_decode(tour, request, fleet), tour) for tour in population]
        scored.sort(key=lambda item: item[0]["fitness"])
        if scored[0][0]["fitness"] < best_solution["fitness"]:
            best_solution, best_tour = scored[0]
        average = sum(solution["fitness"] for solution, _ in scored) / len(scored)
        history.append({"gen": generation, "best": best_solution["fitness"], "avg": average})
        elites = [scored[0][1], scored[1][1]]
        next_population = [list(tour) for tour in elites]
        while len(next_population) < request.params.popSize:
            candidate_a = random.choice(scored)
            candidate_b = random.choice(scored)
            parent_a = candidate_a[1] if candidate_a[0]["fitness"] <= candidate_b[0]["fitness"] else candidate_b[1]
            parent_b = random.choice(scored)[1]
            next_population.append(_mutate(_crossover(parent_a, parent_b), request.params.mutationRate))
        population = next_population

    best_solution["history"] = history
    return best_solution


@app.post("/api/optimize")
def optimize_routes(
    request: OptimizeRequest,
    _admin: dict[str, str] = Depends(require_role("admin")),
) -> dict:
    global _assignments, _assignment_depots, _delivered, _route_started_at, _live_locations, _location_history
    solution = _optimize(request)
    _assignments = {
        f"kurir{index + 1:02d}": route
        for index, route in enumerate(solution["routes"])
    }
    _assignment_depots = {username: request.depot.model_dump() for username in _assignments}
    _delivered = {}
    _route_started_at = {}
    _live_locations = {}
    _location_history = {}
    _initialize_shipments(solution)
    for username, route in _assignments.items():
        for stop in route["stops"]:
            _shipments[stop["id"]]["assignedCourier"] = username
    return solution


def _courier_task_payload(username: str) -> dict:
    route = _assignments.get(username)
    if route is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No route is assigned yet. Ask dispatch to optimize routes.")

    delivered_ids = _delivered.setdefault(username, set())
    stops = []
    previous = _assignment_depots[username]
    for sequence, customer in enumerate(route["stops"], start=1):
        location = {"lat": customer["lat"], "lng": customer["lng"]}
        leg_distance = _distance(previous, location)
        shipment = _shipments[customer["id"]]
        stops.append({
            **customer,
            "sequence": sequence,
            "legDistance": leg_distance,
            "delivered": customer["id"] in delivered_ids or shipment["status"] == "Completed",
            "status": shipment["status"],
            "createdAt": shipment["createdAt"],
            "startedAt": shipment["startedAt"],
            "deliveredAt": shipment["deliveredAt"],
            "updatedAt": shipment["updatedAt"],
            "history": shipment["history"],
        })
        previous = location
    return {
        "courier": username,
        "vehicle": route["vehicle"],
        "type": route["type"],
        "totalDistance": route["distance"],
        "totalLoad": route["load"],
        "routeStartedAt": _route_started_at.get(username),
        "currentLocation": _live_locations.get(username),
        "stops": stops,
    }


@app.get("/api/courier/tasks")
def courier_tasks(user: dict[str, str] = Depends(require_role("courier"))) -> dict:
    return _courier_task_payload(user["username"])


@app.post("/api/courier/route/start")
def start_courier_route(user: dict[str, str] = Depends(require_role("courier"))) -> dict:
    username = user["username"]
    route = _assignments.get(username)
    if route is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No route is assigned yet")
    _route_started_at.setdefault(username, _utc_now())
    for stop in route["stops"]:
        _set_shipment_status(stop["id"], "Out For Delivery")
    return _courier_task_payload(username)


@app.post("/api/courier/location")
def update_courier_location(
    location: CourierLocationUpdate,
    user: dict[str, str] = Depends(require_role("courier")),
) -> dict:
    username = user["username"]
    route = _assignments.get(username)
    if route is None or username not in _route_started_at:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Start your assigned route before sharing GPS")
    updated_at = _utc_now()
    point = {**location.model_dump(), "updatedAt": updated_at}
    history = _location_history.setdefault(username, [])
    history.append({"lat": location.lat, "lng": location.lng, "updatedAt": updated_at})
    del history[:-GPS_HISTORY_LIMIT]
    current = {
        "courier": username,
        "vehicle": route["vehicle"],
        **point,
        "history": list(history),
    }
    _live_locations[username] = current
    return current


@app.get("/api/admin/shipments")
def admin_shipments(_admin: dict[str, str] = Depends(require_role("admin"))) -> dict[str, list[dict]]:
    return {"shipments": sorted(_shipments.values(), key=lambda shipment: shipment["id"])}


@app.get("/api/admin/live")
def admin_live_couriers(_admin: dict[str, str] = Depends(require_role("admin"))) -> dict[str, list[dict]]:
    return {"couriers": list(_live_locations.values())}


@app.patch("/api/shipments/{customer_id}/status")
def update_shipment_status(
    customer_id: str,
    payload: ShipmentStatusUpdate,
    user: dict[str, str] = Depends(current_user),
) -> dict:
    if user["role"] == "courier":
        route = _assignments.get(user["username"])
        if route is None or not any(stop["id"] == customer_id for stop in route["stops"]):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="This shipment is not assigned to you")
    return _set_shipment_status(customer_id, payload.status)


@app.post("/api/courier/tasks/{customer_id}/deliver")
def mark_delivered(
    customer_id: str,
    user: dict[str, str] = Depends(require_role("courier")),
) -> dict[str, str | bool]:
    username = user["username"]
    route = _assignments.get(username)
    if route is None or not any(stop["id"] == customer_id for stop in route["stops"]):
        raise HTTPException(status_code=404, detail="Task not found for this courier")
    _delivered.setdefault(username, set()).add(customer_id)
    _set_shipment_status(customer_id, "Completed")
    return {"customer_id": customer_id, "delivered": True}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)