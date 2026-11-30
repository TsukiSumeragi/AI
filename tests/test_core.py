from __future__ import annotations

import os
import tempfile
import unittest

from core.auth import (
    authenticate_user,
    get_default_users,
    hash_password,
    verify_password,
)
from core.database import Database
from core.ga import (
    AlgoritmaGenetikaDEAP,
    haversine_distance,
    point_in_polygon,
    run_genetic_algorithm,
)
from core.models import (
    Customer,
    Depot,
    HazardZone,
    RouteStop,
    KurirMotor,
    KurirMobil,
    TrukKargo,
    VehicleSpec,
)


def sample_customers(count: int = 8) -> list[Customer]:
    return [
        Customer(
            id=f"C{idx:02d}",
            name=f"Pelanggan {idx}",
            lat=-6.2 + idx * 0.008,
            lng=106.7 + idx * 0.008,
            demand=20.0,
        )
        for idx in range(1, count + 1)
    ]


def sample_fleet() -> list[VehicleSpec]:
    return [
        VehicleSpec("Motor", 2, 60.0, 1500.0),
        VehicleSpec("Mobil Van", 1, 300.0, 3500.0),
        VehicleSpec("Truk Kargo", 1, 600.0, 6000.0),
    ]


def sample_hazards() -> list[HazardZone]:
    return [
        HazardZone(
            name="Zona Uji",
            coords=[
                (106.705, -6.205),
                (106.725, -6.205),
                (106.725, -6.185),
                (106.705, -6.185),
            ],
        )
    ]


class AuthTests(unittest.TestCase):
    def test_password_hash_roundtrip(self):
        hashed = hash_password("rahasia", iterations=1000)
        self.assertTrue(hashed.startswith("pbkdf2_sha256$"))
        self.assertTrue(verify_password("rahasia", hashed))
        self.assertFalse(verify_password("salah", hashed))

    def test_default_accounts_and_roles(self):
        users = get_default_users()
        self.assertIn("admin", users)
        self.assertIn("kurir01", users)
        self.assertIn("kurir50", users)
        self.assertEqual(users["admin"][1], "admin")
        self.assertEqual(users["kurir50"][1], "courier")

        self.assertIsNotNone(authenticate_user("admin", "password123"))
        self.assertIsNotNone(authenticate_user("kurir50", "courier123"))
        self.assertIsNone(authenticate_user("admin", "password-salah"))


class ModelTests(unittest.TestCase):
    def test_vehicle_inheritance_and_lfcm(self):
        motor = KurirMotor("Motor #1", 60, 1500, 0.025, 0.0004, avg_speed_kmh=35)
        van = KurirMobil("Mobil Van #1", 300, 3500, 0.09, 0.00008)
        truck = TrukKargo("Truk Kargo #1", 600, 6000, 0.2, 0.00003)

        self.assertEqual(motor.vehicle_type, "Motor")
        self.assertTrue(motor.bisa_masuk_gang_sempit)
        self.assertEqual(van.volume_bagasi_kubik, 4.0)
        self.assertTrue(truck.kena_aturan_jam_operasional)
        self.assertGreater(truck.hitung_estimasi_biaya(10, 100), 0)
        self.assertGreater(motor.hitung_konsumsi_bbm(10, 20), 0)
        self.assertAlmostEqual(motor.estimasi_waktu_jam(35), 1.0)

    def test_route_stop_delegation(self):
        customer = Customer("C01", "Toko", -6.2, 106.8, 12)
        stop = RouteStop(1, customer, 2.5, 8.0)
        self.assertEqual(stop.id, "C01")
        self.assertEqual(stop.name, "Toko")
        self.assertEqual(stop.lat, -6.2)
        self.assertEqual(stop.demand, 12)


class GATests(unittest.TestCase):
    def test_point_in_polygon(self):
        polygon = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0), (0.0, 10.0)]
        self.assertTrue(point_in_polygon(5, 5, polygon))
        self.assertFalse(point_in_polygon(15, 5, polygon))

    def test_deap_algorithm_returns_routes(self):
        customers = sample_customers()
        result = run_genetic_algorithm(
            customers,
            Depot(),
            sample_fleet(),
            sample_hazards(),
            pop_size=12,
            generations=5,
            crossover_rate=0.7,
            mutation_rate=0.3,
        )

        self.assertGreaterEqual(len(result.routes), 1)
        self.assertEqual(len(result.history), 5)
        self.assertGreater(result.total_distance, 0)
        self.assertGreater(result.total_fuel, 0)
        self.assertGreaterEqual(result.total_time, 0)
        self.assertEqual(sum(len(route.stops) for route in result.routes) + len(result.unassigned), len(customers))
        self.assertTrue(all(isinstance(stop, RouteStop) for route in result.routes for stop in route.stops))
        self.assertTrue(all(route.assigned_courier for route in result.routes))

    def test_algorithm_class_surface(self):
        algorithm = AlgoritmaGenetikaDEAP(
            sample_customers(4),
            Depot(),
            sample_fleet(),
            [],
            pop_size=8,
            generations=2,
        )
        chromosome = algorithm.inisialisasi_kromosom_giant_tsp()
        self.assertEqual(sorted(chromosome), list(range(4)))
        routes, distance, fuel, cost, hazards, unassigned = algorithm.potong_kromosom_heterogen(chromosome)
        self.assertGreaterEqual(len(routes), 1)
        self.assertGreaterEqual(distance, 0)
        self.assertGreaterEqual(fuel, 0)
        self.assertGreaterEqual(cost, 0)
        self.assertGreaterEqual(hazards, 0)
        self.assertEqual(len(unassigned), 0)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.temp_dir.name, "test.db")
        self.db = Database(self.db_path)
        self.company_id = self.db.ensure_company("Depot Uji", -6.1754, 106.8272)
        self.customers = sample_customers()
        self.depot = Depot("Depot Uji", -6.1754, 106.8272)
        self.fleet = sample_fleet()
        self.hazards = sample_hazards()
        self.result = run_genetic_algorithm(
            self.customers,
            self.depot,
            self.fleet,
            self.hazards,
            pop_size=10,
            generations=3,
        )

    def tearDown(self):
        self.db.close()
        self.temp_dir.cleanup()

    def test_save_and_restore_optimization(self):
        optimization_id = self.db.save_optimization(
            self.company_id,
            self.result,
            self.depot,
            self.fleet,
            self.customers,
            self.hazards,
        )
        self.assertGreater(optimization_id, 0)

        state = self.db.load_latest_state(self.company_id)
        self.assertIsNotNone(state)
        self.assertEqual(len(state["customers"]), len(self.customers))
        self.assertEqual(len(state["hazards"]), len(self.hazards))
        self.assertEqual(len(state["last_result"].routes), len(self.result.routes))
        self.assertEqual(len(state["shipments"]), len(self.customers))
        self.assertEqual(
            sum(spec.count for spec in state["fleet_specs"]),
            sum(spec.count for spec in self.fleet),
        )

    def test_status_and_location_persistence(self):
        self.db.save_optimization(
            self.company_id,
            self.result,
            self.depot,
            self.fleet,
            self.customers,
            self.hazards,
        )
        first_stop = self.result.routes[0].stops[0]
        courier = self.result.routes[0].assigned_courier

        self.assertTrue(self.db.update_route_stop_status(first_stop.id, "Out For Delivery"))
        self.assertTrue(self.db.update_route_stop_status(first_stop.id, "Completed"))
        self.db.update_route_stops_for_courier(courier, "Out For Delivery")
        self.db.save_courier_location(
            courier,
            self.result.routes[0].vehicle_id,
            first_stop.lat,
            first_stop.lng,
            speed=25.0,
        )

        state = self.db.load_latest_state(self.company_id)
        self.assertEqual(state["shipments"][first_stop.id].status, "Completed")
        self.assertIn(courier, state["courier_locations"])
        self.assertGreater(len(state["courier_locations"][courier]["history"]), 0)


class StateIntegrationTests(unittest.TestCase):
    def test_state_persists_and_restores(self):
        temp_dir = tempfile.TemporaryDirectory()
        db_path = os.path.join(temp_dir.name, "state.db")
        os.environ["LOGISAI_DB_PATH"] = os.path.join(temp_dir.name, "global_state.db")

        # Import di dalam test agar environment DB path tidak mengganggu test lain.
        from core.state import StateLogistik

        store = StateLogistik(db_path=db_path)
        store.customers = sample_customers()
        store.fleet_specs = sample_fleet()
        store.hazards = sample_hazards()
        result = run_genetic_algorithm(
            store.customers,
            store.depot,
            store.fleet_specs,
            store.hazards,
            pop_size=10,
            generations=3,
        )
        store.set_optimization_result(result)
        self.assertEqual(len(store.shipments), len(store.customers))

        first = next(iter(store.shipments.values()))
        store.start_courier_route(first.assigned_courier)
        store.mark_delivered(first.id)

        restored = StateLogistik(db_path=db_path)
        self.assertEqual(len(restored.customers), len(store.customers))
        self.assertIsNotNone(restored.last_result)
        self.assertEqual(len(restored.shipments), len(store.shipments))
        self.assertEqual(restored.shipments[first.id].status, "Completed")

        restored.db.close()
        store.db.close()
        temp_dir.cleanup()


if __name__ == "__main__":
    unittest.main()
