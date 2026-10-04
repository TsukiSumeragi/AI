/* eslint-disable */
// @ts-nocheck -- numeric GA internals; array indices are always in range
export type Customer = { id: string; name: string; lat: number; lng: number; demand: number };
export type Polygon = { name: string; coords: [number, number][] }; // [lng, lat]
export type VehicleType = "Motor" | "Mobil Van" | "Truk Kargo";
export type FleetConfig = Record<VehicleType, { count: number; capacity: number }>;
export type Route = { vehicle: string; type: VehicleType; capacity: number; stops: Customer[]; distance: number; load: number; fuel: number; cost: number; hazardHits: number };
export type Solution = { routes: Route[]; fitness: number; distance: number; fuel: number; cost: number; unassigned: Customer[] };

// LFCM: litres per km = base + k * load
const LFCM: Record<VehicleType, { base: number; k: number }> = {
  Motor: { base: 0.025, k: 0.0004 },
  "Mobil Van": { base: 0.09, k: 0.00008 },
  "Truk Kargo": { base: 0.2, k: 0.00003 },
};

export function haversine(a: { lat: number; lng: number }, b: { lat: number; lng: number }) {
  const R = 6371, r = Math.PI / 180;
  const dLat = (b.lat - a.lat) * r, dLng = (b.lng - a.lng) * r;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}

function inPoly(lng: number, lat: number, poly: [number, number][]) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if (yi > lat !== yj > lat && lng < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

function segmentHits(a: { lat: number; lng: number }, b: { lat: number; lng: number }, polys: Polygon[]) {
  let hits = 0;
  for (const p of polys) {
    for (let t = 0; t <= 1; t += 0.1) {
      if (inPoly(a.lng + (b.lng - a.lng) * t, a.lat + (b.lat - a.lat) * t, p.coords)) { hits++; break; }
    }
  }
  return hits;
}

export function expandFleet(f: FleetConfig) {
  const v: { vehicle: string; type: VehicleType; capacity: number }[] = [];
  // Largest first so heavy loads land on trucks
  (["Truk Kargo", "Mobil Van", "Motor"] as VehicleType[]).forEach((t) => {
    for (let i = 0; i < f[t].count; i++) v.push({ vehicle: `${t} #${i + 1}`, type: t, capacity: f[t].capacity });
  });
  return v;
}

export const PENALTY = 25; // km-equivalent per hazard crossing

export function decode(tour: Customer[], depot: { lat: number; lng: number }, fleet: ReturnType<typeof expandFleet>, hazards: Polygon[]): Solution {
  const routes: Route[] = [];
  let idx = 0;
  for (const veh of fleet) {
    const stops: Customer[] = [];
    let load = 0;
    while (idx < tour.length && load + tour[idx].demand <= veh.capacity) { load += tour[idx].demand; stops.push(tour[idx++]); }
    if (!stops.length) continue;
    let distance = 0, fuel = 0, hazardHits = 0, prev: { lat: number; lng: number } = depot, remaining = load;
    const m = LFCM[veh.type];
    for (const s of [...stops, depot as Customer]) {
      const d = haversine(prev, s);
      distance += d; fuel += d * (m.base + m.k * remaining);
      hazardHits += segmentHits(prev, s, hazards);
      if ("demand" in s && s.demand) remaining -= s.demand;
      prev = s;
    }
    routes.push({ ...veh, stops, distance, load, fuel, hazardHits });
  }
  const unassigned = tour.slice(idx);
  const distance = routes.reduce((a, r) => a + r.distance, 0);
  const fuel = routes.reduce((a, r) => a + r.fuel, 0);
  const hits = routes.reduce((a, r) => a + r.hazardHits, 0);
  const fitness = distance + fuel * 5 + hits * PENALTY + unassigned.length * 1000;
  return { routes, fitness, distance, fuel, unassigned };
}

function shuffle<T>(a: T[]) { const b = [...a]; for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; }

function ox(p1: Customer[], p2: Customer[]) {
  const n = p1.length; const a = Math.floor(Math.random() * n), b = a + Math.floor(Math.random() * (n - a));
  const slice = p1.slice(a, b + 1); const ids = new Set(slice.map((c) => c.id));
  const rest = p2.filter((c) => !ids.has(c.id));
  return [...rest.slice(0, a), ...slice, ...rest.slice(a)];
}

function mutate(t: Customer[], rate: number) {
  const c = [...t];
  if (Math.random() < rate) { const i = Math.floor(Math.random() * c.length), j = Math.floor(Math.random() * c.length); const [lo, hi] = [Math.min(i, j), Math.max(i, j)]; c.splice(lo, hi - lo + 1, ...c.slice(lo, hi + 1).reverse()); }
  return c;
}

export type GAParams = { popSize: number; generations: number; mutationRate: number };

export async function runGA(customers: Customer[], depot: { lat: number; lng: number }, fleetCfg: FleetConfig, hazards: Polygon[], p: GAParams, onProgress: (gen: number, best: number, avg: number) => void): Promise<Solution> {
  const fleet = expandFleet(fleetCfg);
  // Giant TSP tour init: one nearest-neighbour seed + random permutations
  const nn: Customer[] = []; const left = [...customers]; let cur: { lat: number; lng: number } = depot;
  while (left.length) { left.sort((a, b) => haversine(cur, a) - haversine(cur, b)); cur = left.shift()!; nn.push(cur as Customer); }
  let pop = [nn, ...Array.from({ length: p.popSize - 1 }, () => shuffle(customers))];
  let best = decode(nn, depot, fleet, hazards); let bestTour = nn;
  for (let g = 0; g < p.generations; g++) {
    const scored = pop.map((t) => ({ t, s: decode(t, depot, fleet, hazards) })).sort((a, b) => a.s.fitness - b.s.fitness);
    if (scored[0].s.fitness < best.fitness) { best = scored[0].s; bestTour = scored[0].t; }
    const avg = scored.reduce((a, x) => a + x.s.fitness, 0) / scored.length;
    const tour = () => { const a = scored[Math.floor(Math.random() * scored.length)], b = scored[Math.floor(Math.random() * scored.length)]; return a.s.fitness < b.s.fitness ? a.t : b.t; };
    const next = [bestTour, scored[1]?.t ?? bestTour];
    while (next.length < p.popSize) next.push(mutate(ox(tour(), tour()), p.mutationRate));
    pop = next;
    if (g % 5 === 0 || g === p.generations - 1) { onProgress(g + 1, best.fitness, avg); await new Promise((r) => setTimeout(r, 0)); }
  }
  return best;
}

export function parseCSV(text: string): Customer[] {
  const lines = text.trim().split(/\r?\n/); const head = lines[0].toLowerCase().split(/[,;]/).map((h) => h.trim());
  const ix = (k: string[]) => head.findIndex((h) => k.includes(h));
  const n = ix(["name", "nama"]), la = ix(["lat", "latitude"]), lo = ix(["lng", "lon", "long", "longitude"]), d = ix(["demand", "kg", "demand_kg", "berat"]);
  if (la < 0 || lo < 0) throw new Error("CSV needs lat and lng columns");
  return lines.slice(1).map((l, i) => { const c = l.split(/[,;]/); return { id: `C${i + 1}`, name: n >= 0 ? c[n].trim() : `Customer ${i + 1}`, lat: +c[la], lng: +c[lo], demand: d >= 0 ? +c[d] : 10 }; }).filter((c) => !isNaN(c.lat) && !isNaN(c.lng));
}

export function parseGeoJSON(text: string): Polygon[] {
  const g = JSON.parse(text); const feats = g.type === "FeatureCollection" ? g.features : [g];
  const out: Polygon[] = [];
  feats.forEach((f: any, i: number) => {
    const geom = f.geometry ?? f; const name = f.properties?.name ?? `Zone ${i + 1}`;
    if (geom.type === "Polygon") out.push({ name, coords: geom.coordinates[0] });
    if (geom.type === "MultiPolygon") geom.coordinates.forEach((p: any) => out.push({ name, coords: p[0] }));
  });
  return out;
}

export const DEFAULT_DEPOT = { name: "Depot Jakarta Pusat", lat: -6.1754, lng: 106.8272 };

export const DEFAULT_CUSTOMERS: Customer[] = [
  ["Toko Sinar Tangerang", -6.178, 106.63, 45], ["Gudang Bitung", -6.215, 106.565, 120], ["Cikupa Retail", -6.228, 106.51, 60],
  ["Serpong Mall", -6.24, 106.666, 35], ["BSD Office", -6.301, 106.652, 25], ["Kebayoran Shop", -6.244, 106.8, 15],
  ["Depok Market", -6.402, 106.818, 55], ["Bogor Kota", -6.595, 106.806, 80], ["Cibinong Hub", -6.481, 106.854, 70],
  ["Bekasi Barat", -6.234, 106.99, 40], ["Cikarang Industri", -6.307, 107.152, 150], ["Kelapa Gading", -6.159, 106.905, 20],
  ["Pluit Store", -6.117, 106.79, 18], ["Cengkareng Depot", -6.152, 106.735, 65], ["Bintaro Hub", -6.27, 106.735, 30],
  ["Ciputat Toko", -6.31, 106.75, 22], ["Cibubur Mart", -6.37, 106.89, 48], ["Pulogadung Warehouse", -6.19, 106.905, 95],
  ["Tanjung Priok Port", -6.104, 106.88, 110], ["Karawaci Shop", -6.205, 106.605, 28], ["Pondok Indah", -6.265, 106.783, 12],
  ["Cawang Office", -6.244, 106.872, 16], ["Tambun Retail", -6.26, 107.06, 38], ["Sawangan Toko", -6.4, 106.75, 26],
].map(([name, lat, lng, demand], i) => ({ id: `C${i + 1}`, name: name as string, lat: lat as number, lng: lng as number, demand: demand as number }));

export const DEFAULT_HAZARDS: Polygon[] = [
  { name: "Bitung Industrial Bottleneck", coords: [[106.53, -6.19], [106.6, -6.19], [106.6, -6.245], [106.53, -6.245], [106.53, -6.19]] },
  { name: "Tomang Interchange Congestion", coords: [[106.77, -6.16], [106.81, -6.16], [106.81, -6.2], [106.77, -6.2], [106.77, -6.16]] },
  { name: "Cikarang Toll Gate", coords: [[107.08, -6.27], [107.13, -6.27], [107.13, -6.32], [107.08, -6.32], [107.08, -6.27]] },
];

export const SAMPLE_CSV = "name,lat,lng,demand\nToko A,-6.2,106.8,20\nToko B,-6.25,106.7,35\nGudang C,-6.3,106.9,90";
