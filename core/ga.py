from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, List, Optional, Tuple

from core.models import Customer, Depot, HazardZone, OptimizationResult, Route, VehicleSpec

# LFCM: Liters per km = base + (k * current_load_kg)
LFCM_PARAMS: Dict[str, Tuple[float, float]] = {
    "Motor": (0.025, 0.0004),
    "Mobil Van": (0.09, 0.00008),
    "Truk Kargo": (0.2, 0.00003),
}

DEFAULT_COST_PER_KM: Dict[str, float] = {
    "Motor": 1500.0,
    "Mobil Van": 3500.0,
    "Truk Kargo": 6000.0,
}

FUEL_COST_PER_LITER: float = 13500.0
HAZARD_PENALTY_WEIGHT: float = 25.0
UNASSIGNED_PENALTY_WEIGHT: float = 1000.0


def haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate the great-circle distance between two points in km."""
    radius_km = 6371.0
    r_lat1, r_lat2 = math.radians(lat1), math.radians(lat2)
    d_lat = r_lat2 - r_lat1
    d_lng = math.radians(lng2 - lng1)
    arc = (
        math.sin(d_lat / 2.0) ** 2
        + math.cos(r_lat1) * math.cos(r_lat2) * (math.sin(d_lng / 2.0) ** 2)
    )
    return 2.0 * radius_km * math.asin(math.sqrt(min(1.0, arc)))


def point_in_polygon(lng: float, lat: float, coords: List[Tuple[float, float]]) -> bool:
    """Ray-casting algorithm to test if (lng, lat) is inside polygon coords."""
    inside = False
    n = len(coords)
    if n < 3:
        return False
    prev_idx = n - 1
    for curr_idx in range(n):
        curr_lng, curr_lat = coords[curr_idx]
        prev_lng, prev_lat = coords[prev_idx]

        crosses = (curr_lat > lat) != (prev_lat > lat)
        if crosses:
            intersect_lng = (prev_lng - curr_lng) * (lat - curr_lat) / (
                prev_lat - curr_lat
            ) + curr_lng
            if lng < intersect_lng:
                inside = not inside
        prev_idx = curr_idx
    return inside


def segment_hazard_crossings(
    lat1: float,
    lng1: float,
    lat2: float,
    lng2: float,
    hazards: List[HazardZone],
    sample_steps: int = 10,
) -> int:
    """Interpolate intermediate points to test whether line segment intersects hazard zones."""
    crossings = 0
    for hazard in hazards:
        hit = False
        for step in range(sample_steps + 1):
            fraction = step / float(sample_steps)
            inter_lng = lng1 + (lng2 - lng1) * fraction
            inter_lat = lat1 + (lat2 - lat1) * fraction
            if point_in_polygon(inter_lng, inter_lat, hazard.coords):
                hit = True
                break
        if hit:
            crossings += 1
    return crossings


def build_fleet_instances(fleet_specs: List[VehicleSpec]) -> List[dict[str, Any]]:
    """Build concrete vehicle instances, prioritizing largest capacity first."""
    instances = []
    order = ["Truk Kargo", "Mobil Van", "Motor"]
    spec_map = {s.vehicle_type: s for s in fleet_specs}

    for v_type in order:
        spec = spec_map.get(v_type)
        if spec:
            for idx in range(spec.count):
                instances.append({
                    "vehicle_id": f"{v_type} #{idx + 1}",
                    "vehicle_type": v_type,
                    "capacity": spec.capacity,
                    "cost_per_km": spec.cost_per_km or DEFAULT_COST_PER_KM.get(v_type, 2000.0),
                })
    return instances


def decode_chromosome(
    tour: List[Customer],
    depot: Depot,
    fleet_instances: List[dict[str, Any]],
    hazards: List[HazardZone],
) -> Tuple[List[Route], float, float, float, int, List[Customer]]:
    """
    Split Giant TSP chromosome according to vehicle capacity constraints.
    Returns: (routes, total_distance, total_fuel, total_cost, total_hazard_hits, unassigned)
    """
    routes: List[Route] = []
    tour_idx = 0
    num_customers = len(tour)

    for veh in fleet_instances:
        if tour_idx >= num_customers:
            break

        stops: List[Customer] = []
        load = 0.0

        # Pack customers into current vehicle while capacity permits
        while (
            tour_idx < num_customers
            and (load + tour[tour_idx].demand) <= veh["capacity"]
        ):
            c = tour[tour_idx]
            stops.append(c)
            load += c.demand
            tour_idx += 1

        if not stops:
            continue

        # Evaluate route metrics
        distance = 0.0
        fuel = 0.0
        cost = 0.0
        hazard_hits = 0

        remaining_load = load
        prev_lat, prev_lng = depot.lat, depot.lng
        base_f, load_f = LFCM_PARAMS.get(veh["vehicle_type"], (0.05, 0.0001))

        # Travel: Depot -> Stop1 -> ... -> StopN -> Depot
        route_nodes = [(s.lat, s.lng, s.demand) for s in stops] + [(depot.lat, depot.lng, 0.0)]

        for node_lat, node_lng, node_demand in route_nodes:
            leg_d = haversine_distance(prev_lat, prev_lng, node_lat, node_lng)
            distance += leg_d

            leg_fuel = leg_d * (base_f + load_f * remaining_load)
            fuel += leg_fuel

            # Distance cost + fuel cost
            cost += leg_d * veh["cost_per_km"] + (leg_fuel * FUEL_COST_PER_LITER)

            # Hazard crossing check
            hazard_hits += segment_hazard_crossings(
                prev_lat, prev_lng, node_lat, node_lng, hazards
            )

            remaining_load = max(0.0, remaining_load - node_demand)
            prev_lat, prev_lng = node_lat, node_lng

        routes.append(
            Route(
                vehicle_id=veh["vehicle_id"],
                vehicle_type=veh["vehicle_type"],
                capacity=veh["capacity"],
                cost_per_km=veh["cost_per_km"],
                stops=stops,
                distance=distance,
                load=load,
                fuel=fuel,
                cost=cost,
                hazard_hits=hazard_hits,
            )
        )

    unassigned = tour[tour_idx:]
    tot_distance = sum(r.distance for r in routes)
    tot_fuel = sum(r.fuel for r in routes)
    tot_cost = sum(r.cost for r in routes)
    tot_hazards = sum(r.hazard_hits for r in routes)

    return routes, tot_distance, tot_fuel, tot_cost, tot_hazards, unassigned


def calculate_fitness(
    distance: float,
    fuel: float,
    hazard_hits: int,
    unassigned_count: int,
) -> float:
    """Fitness function to minimize."""
    return (
        distance
        + (5.0 * fuel)
        + (HAZARD_PENALTY_WEIGHT * hazard_hits)
        + (UNASSIGNED_PENALTY_WEIGHT * unassigned_count)
    )


def order_crossover(parent_a: List[Customer], parent_b: List[Customer]) -> List[Customer]:
    """Order Crossover (OX) for TSP permutation chromosomes."""
    n = len(parent_a)
    if n <= 2:
        return list(parent_a)

    idx1, idx2 = sorted(random.sample(range(n), 2))
    child: List[Optional[Customer]] = [None] * n

    # Copy subset from parent A
    child[idx1 : idx2 + 1] = parent_a[idx1 : idx2 + 1]
    chosen_ids = {c.id for c in child if c is not None}

    # Fill remaining from parent B in order
    b_remaining = [c for c in parent_b if c.id not in chosen_ids]
    b_idx = 0
    for i in range(n):
        if child[i] is None:
            child[i] = b_remaining[b_idx]
            b_idx += 1

    return [c for c in child if c is not None]


def inversion_mutation(tour: List[Customer], rate: float) -> List[Customer]:
    """Reverse a sub-segment of chromosome with probability rate."""
    mutated = list(tour)
    if len(mutated) > 2 and random.random() < rate:
        i, j = sorted(random.sample(range(len(mutated)), 2))
        mutated[i : j + 1] = reversed(mutated[i : j + 1])
    return mutated


def run_genetic_algorithm(
    customers: List[Customer],
    depot: Depot,
    fleet_specs: List[VehicleSpec],
    hazards: List[HazardZone],
    pop_size: int = 50,
    generations: int = 150,
    mutation_rate: float = 0.3,
    progress_callback: Optional[Callable[[int, int, float, float], None]] = None,
) -> OptimizationResult:
    """
    Executes HFVRP Genetic Algorithm optimization.
    """
    if not customers:
        raise ValueError("Daftar pelanggan tidak boleh kosong.")

    fleet_instances = build_fleet_instances(fleet_specs)
    if not fleet_instances:
        raise ValueError("Setidaknya satu kendaraan armada harus dikonfigurasi.")

    # 1. Nearest Neighbor Heuristic Seed
    remaining = list(customers)
    nn_tour: List[Customer] = []
    curr_lat, curr_lng = depot.lat, depot.lng
    while remaining:
        closest = min(
            remaining,
            key=lambda c: haversine_distance(curr_lat, curr_lng, c.lat, c.lng),
        )
        nn_tour.append(closest)
        remaining.remove(closest)
        curr_lat, curr_lng = closest.lat, closest.lng

    # 2. Initial Population
    population: List[List[Customer]] = [nn_tour]
    for _ in range(pop_size - 1):
        shuffled = list(customers)
        random.shuffle(shuffled)
        population.append(shuffled)

    # Decode initial seed
    routes, dist, fuel, cost, haz, unassigned = decode_chromosome(
        nn_tour, depot, fleet_instances, hazards
    )
    best_fitness = calculate_fitness(dist, fuel, haz, len(unassigned))
    best_chromosome = nn_tour
    best_routes = routes
    best_dist = dist
    best_fuel = fuel
    best_cost = cost
    best_haz = haz
    best_unassigned = unassigned

    history: List[dict[str, Any]] = []

    # 3. Evolution Loop
    for gen in range(1, generations + 1):
        scored_pop = []
        for chromo in population:
            r, d, f, c, h, un = decode_chromosome(chromo, depot, fleet_instances, hazards)
            fit = calculate_fitness(d, f, h, len(un))
            scored_pop.append({
                "chromosome": chromo,
                "fitness": fit,
                "routes": r,
                "distance": d,
                "fuel": f,
                "cost": c,
                "hazard_hits": h,
                "unassigned": un,
            })

        # Sort by ascending fitness (minimization)
        scored_pop.sort(key=lambda item: item["fitness"])

        top = scored_pop[0]
        if top["fitness"] < best_fitness:
            best_fitness = top["fitness"]
            best_chromosome = top["chromosome"]
            best_routes = top["routes"]
            best_dist = top["distance"]
            best_fuel = top["fuel"]
            best_cost = top["cost"]
            best_haz = top["hazard_hits"]
            best_unassigned = top["unassigned"]

        avg_fitness = sum(item["fitness"] for item in scored_pop) / len(scored_pop)
        history.append({
            "gen": gen,
            "best": round(best_fitness, 2),
            "avg": round(avg_fitness, 2),
        })

        if progress_callback and (gen % 5 == 0 or gen == generations):
            progress_callback(gen, generations, best_fitness, avg_fitness)

        # Elitism: preserve top 2
        next_population = [
            scored_pop[0]["chromosome"],
            scored_pop[1]["chromosome"],
        ]

        # Breed next generation via Tournament Selection + OX + Inversion
        while len(next_population) < pop_size:
            # Tournament selection
            c1, c2 = random.sample(scored_pop, 2)
            p_a = c1["chromosome"] if c1["fitness"] <= c2["fitness"] else c2["chromosome"]

            c3, c4 = random.sample(scored_pop, 2)
            p_b = c3["chromosome"] if c3["fitness"] <= c4["fitness"] else c4["chromosome"]

            child = order_crossover(p_a, p_b)
            child = inversion_mutation(child, mutation_rate)
            next_population.append(child)

        population = next_population

    # Assign couriers to routes
    for idx, r in enumerate(best_routes):
        r.assigned_courier = f"kurir{idx + 1:02d}"

    return OptimizationResult(
        routes=best_routes,
        fitness=best_fitness,
        total_distance=best_dist,
        total_fuel=best_fuel,
        total_cost=best_cost,
        hazard_hits=best_haz,
        unassigned=best_unassigned,
        history=history,
    )
