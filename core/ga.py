from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, List, Optional, Tuple

from deap import base, creator, tools

from core.models import (
    ArmadaKendaraan,
    Customer,
    Depot,
    HazardZone,
    OptimizationResult,
    Route,
    RouteStop,
    VEHICLE_CLASS_BY_TYPE,
    VEHICLE_DEFAULTS,
    VehicleSpec,
)

# LFCM: Liters per km = base + (k * current_load_kg)
LFCM_PARAMS: Dict[str, Tuple[float, float]] = {
    v_type: (defaults["fuel_base"], defaults["fuel_load_factor"])
    for v_type, defaults in VEHICLE_DEFAULTS.items()
}

DEFAULT_COST_PER_KM: Dict[str, float] = {
    v_type: defaults["cost_per_km"] for v_type, defaults in VEHICLE_DEFAULTS.items()
}

FUEL_COST_PER_LITER: float = 13500.0
HAZARD_PENALTY_WEIGHT: float = 25.0
UNASSIGNED_PENALTY_WEIGHT: float = 1000.0

# DEAP creator classes dibuat sekali per proses. Streamlit melakukan rerun
# berkali-kali, jadi guard ini penting agar creator tidak error "already exists".
_FITNESS_NAME = "FitnessMinLogisAI"
_INDIVIDUAL_NAME = "IndividualLogisAI"
if not hasattr(creator, _FITNESS_NAME):
    creator.create(_FITNESS_NAME, base.Fitness, weights=(-1.0,))
if not hasattr(creator, _INDIVIDUAL_NAME):
    creator.create(
        _INDIVIDUAL_NAME,
        list,
        fitness=getattr(creator, _FITNESS_NAME),
    )

FitnessMin = getattr(creator, _FITNESS_NAME)
Individual = getattr(creator, _INDIVIDUAL_NAME)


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


def build_fleet_instances(fleet_specs: List[VehicleSpec]) -> List[ArmadaKendaraan]:
    """Build concrete vehicle instances, prioritizing largest capacity first."""
    instances: List[ArmadaKendaraan] = []
    order = ["Truk Kargo", "Mobil Van", "Motor"]
    spec_map = {s.vehicle_type: s for s in fleet_specs}

    for v_type in order:
        spec = spec_map.get(v_type)
        if not spec:
            continue

        defaults = VEHICLE_DEFAULTS[v_type]
        vehicle_cls = VEHICLE_CLASS_BY_TYPE[v_type]
        fuel_base = spec.fuel_base if spec.fuel_base is not None else defaults["fuel_base"]
        fuel_load = (
            spec.fuel_load_factor
            if spec.fuel_load_factor is not None
            else defaults["fuel_load_factor"]
        )
        empty_weight = spec.empty_weight_kg or defaults["empty_weight_kg"]
        avg_speed = spec.avg_speed_kmh or defaults["avg_speed_kmh"]

        for idx in range(spec.count):
            instances.append(
                vehicle_cls(
                    id_armada=f"{v_type} #{idx + 1}",
                    kapasitas_maks_kg=spec.capacity,
                    biaya_per_km=spec.cost_per_km
                    or DEFAULT_COST_PER_KM.get(v_type, 2000.0),
                    fuel_base=fuel_base,
                    fuel_load_factor=fuel_load,
                    empty_weight_kg=empty_weight,
                    avg_speed_kmh=avg_speed,
                    fuel_cost_per_liter=FUEL_COST_PER_LITER,
                )
            )
    return instances


def decode_chromosome(
    tour: List[int],
    customers: List[Customer],
    depot: Depot,
    fleet_instances: List[ArmadaKendaraan],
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

        packed_customers: List[Customer] = []
        load = 0.0

        # Pack customers into current vehicle while capacity permits
        while (
            tour_idx < num_customers
            and (load + customers[tour[tour_idx]].demand) <= veh.capacity
        ):
            customer = customers[tour[tour_idx]]
            packed_customers.append(customer)
            load += customer.demand
            tour_idx += 1

        if not packed_customers:
            continue

        distance = 0.0
        fuel = 0.0
        cost = 0.0
        hazard_hits = 0
        route_stops: List[RouteStop] = []

        remaining_load = load
        prev_lat, prev_lng = depot.lat, depot.lng

        # Travel: Depot -> Stop1 -> ... -> StopN -> Depot
        for sequence, customer in enumerate(packed_customers, start=1):
            leg_distance = haversine_distance(
                prev_lat, prev_lng, customer.lat, customer.lng
            )
            distance += leg_distance
            fuel += veh.hitung_konsumsi_bbm(leg_distance, remaining_load)
            cost += veh.hitung_estimasi_biaya(leg_distance, remaining_load)
            hazard_hits += segment_hazard_crossings(
                prev_lat, prev_lng, customer.lat, customer.lng, hazards
            )

            remaining_load = max(0.0, remaining_load - customer.demand)
            route_stops.append(
                RouteStop(
                    sequence=sequence,
                    customer=customer,
                    leg_distance=leg_distance,
                    remaining_load=remaining_load,
                )
            )
            prev_lat, prev_lng = customer.lat, customer.lng

        # Return leg to depot
        return_distance = haversine_distance(prev_lat, prev_lng, depot.lat, depot.lng)
        distance += return_distance
        fuel += veh.hitung_konsumsi_bbm(return_distance, remaining_load)
        cost += veh.hitung_estimasi_biaya(return_distance, remaining_load)
        hazard_hits += segment_hazard_crossings(
            prev_lat, prev_lng, depot.lat, depot.lng, hazards
        )

        routes.append(
            Route(
                vehicle_id=veh.id_armada,
                vehicle_type=veh.vehicle_type,
                capacity=veh.capacity,
                cost_per_km=veh.cost_per_km,
                stops=route_stops,
                distance=distance,
                load=load,
                fuel=fuel,
                cost=cost,
                hazard_hits=hazard_hits,
                estimated_time=veh.estimasi_waktu_jam(distance),
            )
        )

    unassigned = [customers[idx] for idx in tour[tour_idx:]]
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


def order_crossover(parent_a: List[Any], parent_b: List[Any]) -> List[Any]:
    """Order Crossover (OX) for TSP permutation chromosomes."""
    n = len(parent_a)
    if n <= 2:
        return list(parent_a)

    idx1, idx2 = sorted(random.sample(range(n), 2))
    child: List[Optional[Any]] = [None] * n

    # Copy subset from parent A
    child[idx1 : idx2 + 1] = parent_a[idx1 : idx2 + 1]
    chosen = [c for c in child if c is not None]

    # Fill remaining from parent B in order
    b_remaining = [c for c in parent_b if c not in chosen]
    b_idx = 0
    for i in range(n):
        if child[i] is None:
            child[i] = b_remaining[b_idx]
            b_idx += 1

    return [c for c in child if c is not None]


def inversion_mutation(tour: List[Any], rate: float) -> List[Any]:
    """Reverse a sub-segment of chromosome with probability rate."""
    mutated = list(tour)
    if len(mutated) > 2 and random.random() < rate:
        i, j = sorted(random.sample(range(len(mutated)), 2))
        mutated[i : j + 1] = reversed(mutated[i : j + 1])
    return mutated


class AlgoritmaGenetikaDEAP:
    """Mesin HFVRP berbasis DEAP.

    Kelas ini membungkus representasi Giant TSP Tour, Split Algorithm,
    evaluasi fitness LFCM, penalti zona macet, serta operator genetika DEAP.
    """

    def __init__(
        self,
        customers: List[Customer],
        depot: Depot,
        fleet_specs: List[VehicleSpec],
        hazards: List[HazardZone],
        pop_size: int = 50,
        generations: int = 150,
        crossover_rate: float = 0.7,
        mutation_rate: float = 0.3,
        elitism: int = 2,
        progress_callback: Optional[Callable[[int, int, float, float], None]] = None,
    ) -> None:
        if not customers:
            raise ValueError("Daftar pelanggan tidak boleh kosong.")

        self.customers = customers
        self.depot = depot
        self.fleet_specs = fleet_specs
        self.hazards = hazards
        self.pop_size = max(2, int(pop_size))
        self.generations = max(1, int(generations))
        self.crossover_rate = float(crossover_rate)
        self.mutation_rate = float(mutation_rate)
        self.elitism = max(0, min(int(elitism), self.pop_size // 2))
        self.progress_callback = progress_callback

        self.fleet_instances = build_fleet_instances(fleet_specs)
        if not self.fleet_instances:
            raise ValueError("Setidaknya satu kendaraan armada harus dikonfigurasi.")

        self.toolbox = base.Toolbox()
        self.toolbox.register("evaluate", self._evaluate)
        self.toolbox.register("mate", self.crossover)
        self.toolbox.register("mutate", self.mutation)
        self.toolbox.register("select", tools.selTournament, tournsize=2)

    # Alias atribut camelCase sesuai class diagram proposal.
    @property
    def ukuranPopulasi(self) -> int:
        return self.pop_size

    @property
    def probabilitasCrossover(self) -> float:
        return self.crossover_rate

    @property
    def probabilitasMutasi(self) -> float:
        return self.mutation_rate

    # ------------------------------------------------------------------
    # Bagian algoritma yang eksplisit mengikuti class diagram proposal
    # ------------------------------------------------------------------
    def inisialisasi_kromosom_giant_tsp(self) -> List[int]:
        """Nearest-neighbor heuristic seed untuk Giant TSP Tour."""
        remaining = list(range(len(self.customers)))
        tour: List[int] = []
        curr_lat, curr_lng = self.depot.lat, self.depot.lng

        while remaining:
            closest = min(
                remaining,
                key=lambda idx: haversine_distance(
                    curr_lat,
                    curr_lng,
                    self.customers[idx].lat,
                    self.customers[idx].lng,
                ),
            )
            tour.append(closest)
            remaining.remove(closest)
            curr_lat = self.customers[closest].lat
            curr_lng = self.customers[closest].lng

        return tour

    def potong_kromosom_heterogen(
        self, individual: List[int]
    ) -> Tuple[List[Route], float, float, float, int, List[Customer]]:
        return decode_chromosome(
            list(individual),
            self.customers,
            self.depot,
            self.fleet_instances,
            self.hazards,
        )

    def evaluasi_fitness(
        self,
        distance: float,
        fuel: float,
        hazard_hits: int,
        unassigned_count: int,
    ) -> float:
        return calculate_fitness(distance, fuel, hazard_hits, unassigned_count)

    def terapkan_penalti_zona_macet(self, hazard_hits: int) -> float:
        return HAZARD_PENALTY_WEIGHT * hazard_hits

    def crossover(self, ind1: List[int], ind2: List[int]) -> Tuple[List[int], List[int]]:
        child1 = order_crossover(list(ind1), list(ind2))
        child2 = order_crossover(list(ind2), list(ind1))
        ind1[:] = child1
        ind2[:] = child2
        return ind1, ind2

    def mutation(self, individual: List[int]) -> Tuple[List[int]]:
        individual[:] = inversion_mutation(list(individual), 1.0)
        return (individual,)

    def _evaluate(self, individual: List[int]) -> Tuple[float]:
        routes, distance, fuel, _cost, hazard_hits, unassigned = (
            self.potong_kromosom_heterogen(individual)
        )
        return (
            self.evaluasi_fitness(
                distance, fuel, hazard_hits, len(unassigned)
            ),
        )

    # Alias camelCase agar nama method di UML tetap tersedia.
    inisialisasiKromosomGiantTSP = inisialisasi_kromosom_giant_tsp
    potongKromosomHeterogen = potong_kromosom_heterogen
    evaluasiFitness = evaluasi_fitness
    terapkanPenaltiZonaMacet = terapkan_penalti_zona_macet

    def _build_initial_population(self) -> List[Individual]:
        seed = self.inisialisasi_kromosom_giant_tsp()
        population: List[Individual] = [Individual(seed)]
        base_order = list(range(len(self.customers)))
        for _ in range(self.pop_size - 1):
            shuffled = list(base_order)
            random.shuffle(shuffled)
            population.append(Individual(shuffled))
        return population

    def run(self) -> OptimizationResult:
        population = self._build_initial_population()
        for individual in population:
            individual.fitness.values = self.toolbox.evaluate(individual)

        best_individual = tools.selBest(population, 1)[0]
        best_fitness = best_individual.fitness.values[0]
        history: List[dict[str, Any]] = []

        for gen in range(1, self.generations + 1):
            fits = [ind.fitness.values[0] for ind in population]
            generation_best = min(fits)
            average_fitness = sum(fits) / len(fits)

            if generation_best < best_fitness:
                best_fitness = generation_best
                best_individual = tools.selBest(population, 1)[0]

            history.append(
                {
                    "gen": gen,
                    "best": round(best_fitness, 2),
                    "avg": round(average_fitness, 2),
                }
            )

            if self.progress_callback and (gen % 5 == 0 or gen == self.generations):
                self.progress_callback(gen, self.generations, best_fitness, average_fitness)

            # Selection + cloning (DEAP)
            offspring = self.toolbox.select(population, len(population))
            offspring = [self.toolbox.clone(ind) for ind in offspring]

            # Crossover (DEAP)
            for child1, child2 in zip(offspring[::2], offspring[1::2]):
                if random.random() < self.crossover_rate:
                    self.toolbox.mate(child1, child2)
                    del child1.fitness.values
                    del child2.fitness.values

            # Mutation (DEAP)
            for mutant in offspring:
                if random.random() < self.mutation_rate:
                    self.toolbox.mutate(mutant)
                    del mutant.fitness.values

            # Evaluate only individuals whose fitness is invalid
            for individual in offspring:
                if not individual.fitness.valid:
                    individual.fitness.values = self.toolbox.evaluate(individual)

            # Elitism: keep the best individuals from the previous generation
            if self.elitism:
                elites = [
                    self.toolbox.clone(ind)
                    for ind in tools.selBest(population, self.elitism)
                ]
                worst = tools.selWorst(offspring, self.elitism)
                for elite, weak in zip(elites, worst):
                    for idx, candidate in enumerate(offspring):
                        if candidate is weak:
                            offspring[idx] = elite
                            break

            population = offspring

            current_best = tools.selBest(population, 1)[0]
            if current_best.fitness.values[0] < best_fitness:
                best_fitness = current_best.fitness.values[0]
                best_individual = self.toolbox.clone(current_best)

        # Final extraction from the best chromosome
        best_routes, best_distance, best_fuel, best_cost, best_hazard, best_unassigned = (
            self.potong_kromosom_heterogen(best_individual)
        )
        for idx, route in enumerate(best_routes):
            route.assigned_courier = f"kurir{idx + 1:02d}"

        return OptimizationResult(
            routes=best_routes,
            fitness=best_fitness,
            total_distance=best_distance,
            total_fuel=best_fuel,
            total_cost=best_cost,
            hazard_hits=best_hazard,
            unassigned=best_unassigned,
            history=history,
            total_time=sum(route.estimated_time for route in best_routes),
        )


def run_genetic_algorithm(
    customers: List[Customer],
    depot: Depot,
    fleet_specs: List[VehicleSpec],
    hazards: List[HazardZone],
    pop_size: int = 50,
    generations: int = 150,
    mutation_rate: float = 0.3,
    crossover_rate: float = 0.7,
    progress_callback: Optional[Callable[[int, int, float, float], None]] = None,
) -> OptimizationResult:
    """Executes HFVRP Genetic Algorithm optimization using DEAP."""
    algorithm = AlgoritmaGenetikaDEAP(
        customers=customers,
        depot=depot,
        fleet_specs=fleet_specs,
        hazards=hazards,
        pop_size=pop_size,
        generations=generations,
        crossover_rate=crossover_rate,
        mutation_rate=mutation_rate,
        progress_callback=progress_callback,
    )
    return algorithm.run()
