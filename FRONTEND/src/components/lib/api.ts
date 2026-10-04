import type { Customer, FleetConfig, GAParams, Polygon, Solution, VehicleType } from "@/lib/ga";
import { getSession } from "@/lib/auth";

export type OptimizationRequest = {
  customers: Customer[];
  depot: { name: string; lat: number; lng: number };
  fleet: FleetConfig;
  hazards: Polygon[];
  params: GAParams;
};

export type OptimizationResult = Solution & {
  history: { gen: number; best: number; avg: number }[];
};

export const SHIPMENT_STAGES = [
  "Draft",
  "Confirmed",
  "Ready For Pickup",
  "Picked Up",
  "At Warehouse",
  "Delivery Routed",
  "Out For Delivery",
  "Completed",
] as const;

export type ShipmentStage = (typeof SHIPMENT_STAGES)[number];
export type ShipmentEvent = { status: ShipmentStage; at: string };

export type ShipmentRecord = {
  id: string;
  name: string;
  demand: number;
  status: ShipmentStage;
  createdAt: string;
  startedAt: string | null;
  deliveredAt: string | null;
  updatedAt: string;
  assignedCourier: string | null;
  vehicle: string | null;
  history: ShipmentEvent[];
};

export type CourierLocation = {
  courier: string;
  vehicle: string;
  lat: number;
  lng: number;
  accuracy: number | null;
  heading: number | null;
  speed: number | null;
  updatedAt: string;
  history: { lat: number; lng: number; updatedAt: string }[];
};

export type CourierTasks = {
  courier: string;
  vehicle: string;
  type: VehicleType;
  totalDistance: number;
  totalLoad: number;
  routeStartedAt: string | null;
  currentLocation: CourierLocation | null;
  stops: (Customer & {
    sequence: number;
    legDistance: number;
    delivered: boolean;
    status: ShipmentStage;
    createdAt: string;
    startedAt: string | null;
    deliveredAt: string | null;
    updatedAt: string;
    history: ShipmentEvent[];
  })[];
};

async function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  const session = getSession();
  if (session) headers.set("Authorization", `Bearer ${session.token}`);
  if (init.body) headers.set("Content-Type", "application/json");

  const response = await fetch(path, { ...init, headers });
  const result = (await response.json().catch(() => null)) as { detail?: unknown } | null;
  if (!response.ok) {
    const message = typeof result?.detail === "string" ? result.detail : `Request failed (${response.status}).`;
    throw new Error(message);
  }
  return result as T;
}

export function optimizeRoutes(request: OptimizationRequest): Promise<OptimizationResult> {
  return apiRequest<OptimizationResult>("/api/optimize", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export function getCourierTasks(): Promise<CourierTasks> {
  return apiRequest<CourierTasks>("/api/courier/tasks");
}

export function startCourierRoute(): Promise<CourierTasks> {
  return apiRequest<CourierTasks>("/api/courier/route/start", { method: "POST" });
}

export function updateCourierLocation(location: GeolocationCoordinates): Promise<CourierLocation> {
  return apiRequest<CourierLocation>("/api/courier/location", {
    method: "POST",
    body: JSON.stringify({
      lat: location.latitude,
      lng: location.longitude,
      accuracy: location.accuracy,
      heading: location.heading,
      speed: location.speed,
    }),
  });
}

export function getAdminShipments(): Promise<{ shipments: ShipmentRecord[] }> {
  return apiRequest("/api/admin/shipments");
}

export function getAdminLiveCouriers(): Promise<{ couriers: CourierLocation[] }> {
  return apiRequest("/api/admin/live");
}

export function updateShipmentStatus(customerId: string, status: ShipmentStage): Promise<ShipmentRecord> {
  return apiRequest(`/api/shipments/${encodeURIComponent(customerId)}/status`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}

export function markTaskDelivered(customerId: string): Promise<{ customer_id: string; delivered: boolean }> {
  return apiRequest(`/api/courier/tasks/${encodeURIComponent(customerId)}/deliver`, { method: "POST" });
}