import { useEffect, useRef, useState } from "react";
import type { LayerGroup, Map as LeafletMap } from "leaflet";
import { routeColor, type RouteMapProps } from "./RouteMap";
import { haversine, type Polygon } from "./lib/ga";

type LatLng = [number, number];

function toLatLng([lng, lat]: [number, number]): [number, number] {
  return [lat, lng];
}

function pointIsInside(point: LatLng, polygon: Polygon["coords"]): boolean {
  const [lat, lng] = point;
  let inside = false;
  for (let index = 0, previous = polygon.length - 1; index < polygon.length; previous = index++) {
    const current = polygon[index];
    const previousPoint = polygon[previous];
    if (!current || !previousPoint) continue;
    const [currentLng, currentLat] = current;
    const [previousLng, previousLat] = previousPoint;
    if ((currentLat > lat) !== (previousLat > lat) && lng < ((previousLng - currentLng) * (lat - currentLat)) / (previousLat - currentLat) + currentLng) {
      inside = !inside;
    }
  }
  return inside;
}

function segmentIsClear(start: LatLng, end: LatLng, polygon: Polygon["coords"]): boolean {
  for (let step = 1; step < 50; step++) {
    const fraction = step / 50;
    const point: LatLng = [start[0] + (end[0] - start[0]) * fraction, start[1] + (end[1] - start[1]) * fraction];
    if (pointIsInside(point, polygon)) return false;
  }
  return true;
}

function boundaryArc(vertices: LatLng[], startIndex: number, endIndex: number, direction: 1 | -1): LatLng[] {
  const first = vertices[startIndex];
  if (!first) return [];
  const arc: LatLng[] = [first];
  let index = startIndex;
  while (index !== endIndex && arc.length <= vertices.length) {
    index = (index + direction + vertices.length) % vertices.length;
    const vertex = vertices[index];
    if (vertex) arc.push(vertex);
  }
  return arc;
}

function detourAroundPolygon(start: LatLng, end: LatLng, polygon: Polygon["coords"]): LatLng[] {
  if (segmentIsClear(start, end, polygon)) return [start, end];
  const first = polygon[0];
  const last = polygon.at(-1);
  const closed = polygon.length > 3 && first !== undefined && last !== undefined && first[0] === last[0] && first[1] === last[1];
  const vertices = (closed ? polygon.slice(0, -1) : polygon).map(toLatLng);
  let bestPath: LatLng[] | null = null;
  let bestDistance = Number.POSITIVE_INFINITY;

  for (let entry = 0; entry < vertices.length; entry++) {
    const entryVertex = vertices[entry];
    if (!entryVertex || !segmentIsClear(start, entryVertex, polygon)) continue;
    for (let exit = 0; exit < vertices.length; exit++) {
      const exitVertex = vertices[exit];
      if (!exitVertex || !segmentIsClear(exitVertex, end, polygon)) continue;
      for (const direction of [1, -1] as const) {
        const candidate = [start, ...boundaryArc(vertices, entry, exit, direction), end];
        let distance = 0;
        for (let index = 1; index < candidate.length; index++) {
          const from = candidate[index - 1];
          const to = candidate[index];
          if (from && to) distance += haversine({ lat: from[0], lng: from[1] }, { lat: to[0], lng: to[1] });
        }
        if (distance < bestDistance) {
          bestDistance = distance;
          bestPath = candidate;
        }
      }
    }
  }
  return bestPath ?? [start, end];
}

function routeAroundHazards(points: LatLng[], hazards: Polygon[]): LatLng[] {
  if (!points.length) return [];
  let path = points;
  for (const hazard of hazards) {
    const first = path[0];
    if (!first) continue;
    const detoured: LatLng[] = [first];
    for (let index = 0; index < path.length - 1; index++) {
      const start = path[index];
      const end = path[index + 1];
      if (start && end) detoured.push(...detourAroundPolygon(start, end, hazard.coords).slice(1));
    }
    path = detoured;
  }
  return path;
}

export function LeafletRouteMap({ depot, customers, hazards, solution, courierLocations = [] }: RouteMapProps) {
  const mapHost = useRef<HTMLDivElement>(null);
  const mapRef = useRef<LeafletMap | null>(null);
  const routeLayersRef = useRef<LayerGroup | null>(null);
  const courierLayersRef = useRef<LayerGroup | null>(null);
  const [leaflet, setLeaflet] = useState<typeof import("leaflet") | null>(null);
  const [mapFailed, setMapFailed] = useState(false);

  useEffect(() => {
    let disposed = false;
    let resizeObserver: ResizeObserver | undefined;

    void import("leaflet").then(({ default: L }) => {
      const container = mapHost.current;
      if (disposed || !container) return;

      const map = L.map(container, { scrollWheelZoom: true }).setView([depot.lat, depot.lng], 9);
      mapRef.current = map;
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
      }).addTo(map);
      setLeaflet(() => L);

      resizeObserver = new ResizeObserver(() => map.invalidateSize({ pan: false }));
      resizeObserver.observe(container);
      map.whenReady(() => map.invalidateSize({ pan: false }));
    }).catch(() => {
      if (!disposed) setMapFailed(true);
    });

    return () => {
      disposed = true;
      resizeObserver?.disconnect();
      mapRef.current?.remove();
      mapRef.current = null;
      routeLayersRef.current = null;
      courierLayersRef.current = null;
    };
  }, [depot.lat, depot.lng]);

  useEffect(() => {
    if (!leaflet || !mapRef.current) return;
    routeLayersRef.current?.remove();
    const layers = leaflet.layerGroup();
    for (const hazard of hazards) {
      leaflet.polygon(hazard.coords.map(toLatLng), {
        color: "var(--hazard)",
        fillColor: "var(--hazard)",
        fillOpacity: 0.18,
        dashArray: "4 3",
      }).bindPopup(hazard.name).addTo(layers);
    }
    for (const [index, route] of solution?.routes.entries() ?? []) {
      const points = routeAroundHazards([depot, ...route.stops, depot].map(({ lat, lng }) => [lat, lng]), hazards);
      leaflet.polyline(points, {
        color: routeColor(index),
        weight: 13,
        opacity: 0.22,
        lineCap: "round",
        lineJoin: "round",
      }).addTo(layers);
      leaflet.polyline(points, {
        color: routeColor(index),
        weight: 4,
        opacity: 0.96,
        lineCap: "round",
        lineJoin: "round",
      }).bindPopup(`${route.vehicle}: ${route.stops.length} stops, ${route.distance.toFixed(1)} km`).addTo(layers);
    }
    for (const customer of customers) {
      leaflet.circleMarker([customer.lat, customer.lng], {
        radius: 6,
        color: "var(--foreground)",
        fillColor: "var(--foreground)",
        fillOpacity: 1,
      }).bindPopup(`${customer.name} · ${customer.demand} kg`).addTo(layers);
    }
    leaflet.circleMarker([depot.lat, depot.lng], {
      radius: 9,
      color: "var(--primary)",
      fillColor: "var(--primary)",
      fillOpacity: 1,
    }).bindPopup(depot.name).addTo(layers);
    layers.addTo(mapRef.current);
    routeLayersRef.current = layers;

    const points: [number, number][] = [
      [depot.lat, depot.lng],
      ...customers.map(({ lat, lng }): [number, number] => [lat, lng]),
      ...hazards.flatMap((hazard) => hazard.coords.map(toLatLng)),
    ];
    if (points.length > 1) mapRef.current.fitBounds(points, { padding: [24, 24] });
    return () => {
      layers.remove();
    };
  }, [leaflet, depot, customers, hazards, solution]);

  useEffect(() => {
    if (!leaflet || !mapRef.current) return;
    courierLayersRef.current?.remove();
    const layers = leaflet.layerGroup();
    for (const courier of courierLocations) {
      if (courier.history.length > 1) {
        leaflet.polyline(courier.history.map(({ lat, lng }) => [lat, lng] as [number, number]), {
          color: "#38bdf8",
          weight: 3,
          opacity: 0.5,
          dashArray: "5 7",
        }).addTo(layers);
      }
      leaflet.circleMarker([courier.lat, courier.lng], {
        radius: 10,
        color: "#e0f2fe",
        weight: 3,
        fillColor: "#0284c7",
        fillOpacity: 1,
      }).bindPopup(`${courier.courier} · ${courier.vehicle}<br>${courier.lat.toFixed(5)}, ${courier.lng.toFixed(5)}`).addTo(layers);
    }
    layers.addTo(mapRef.current);
    courierLayersRef.current = layers;
    return () => {
      layers.remove();
    };
  }, [leaflet, courierLocations]);

  return (
    <div className="min-w-0">
      <div ref={mapHost} aria-label="Interactive route map" className="h-[360px] min-w-0 w-full overflow-hidden rounded-md sm:h-[480px]" />
      {mapFailed && <p role="alert" className="mt-2 text-sm text-destructive">Unable to load the route map.</p>}
      <div className="mt-2 flex flex-wrap gap-4 text-xs text-muted-foreground">
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-primary" />Depot</span>
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-foreground" />Customer</span>
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 border border-dashed border-hazard bg-hazard/20" />Hazard zone</span>
        <span className="flex items-center gap-1.5"><span className="h-0.5 w-4 bg-accent" />Optimized route</span>
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-sky-500" />Live courier</span>
      </div>
    </div>
  );
}