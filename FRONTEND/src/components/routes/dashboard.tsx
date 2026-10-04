import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useEffect, useMemo, useRef, useState } from "react";
import { Bike, Car, Dna, FileUp, Fuel, LogOut, MapPin, Play, Route as RouteIcon, Search, ShieldAlert, Truck } from "lucide-react";
import { Line, LineChart, CartesianGrid, XAxis, YAxis, Tooltip as RTooltip, ResponsiveContainer, Legend } from "recharts";
import { Button } from "@/ui/button";
import { Input } from "@/ui/input";
import { Slider } from "@/ui/slider";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/ui/select";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/ui/tooltip";
import { Footer } from "@/Footer";
import { RouteMap, routeColor } from "@/RouteMap";
import { getAdminLiveCouriers, getAdminShipments, optimizeRoutes, SHIPMENT_STAGES, updateShipmentStatus, type CourierLocation, type ShipmentRecord, type ShipmentStage } from "@/lib/api";
import { getSession, logout } from "@/lib/auth";
import { DEFAULT_CUSTOMERS, DEFAULT_DEPOT, DEFAULT_HAZARDS, parseCSV, parseGeoJSON, type Customer, type FleetConfig, type Polygon, type Solution, type VehicleType } from "@/lib/ga";

export const Route = createFileRoute("/dashboard")({
  head: () => ({
    meta: [
      { title: "Dispatch Dashboard — LogisAI" },
      { name: "description", content: "Configure fleet, upload datasets and hazard zones, and evolve optimal courier routes with a genetic algorithm." },
      { property: "og:title", content: "Dispatch Dashboard — LogisAI" },
      { property: "og:description", content: "Genetic algorithm route optimization for heterogeneous fleets across Indonesia." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Dashboard,
});

const ICONS: Record<VehicleType, typeof Bike> = { Motor: Bike, "Mobil Van": Car, "Truk Kargo": Truck };

function Dashboard() {
  const nav = useNavigate();
  const [user, setUser] = useState<string | null>(null);
  useEffect(() => {
    const session = getSession();
    if (!session) nav({ to: "/", replace: true });
    else if (session.role === "courier") nav({ to: "/courier", replace: true });
    else setUser(session.user);
  }, [nav]);

  useEffect(() => {
    if (!user) return;
    let active = true;
    const refreshTracking = async () => {
      try {
        const [shipmentResponse, liveResponse] = await Promise.all([getAdminShipments(), getAdminLiveCouriers()]);
        if (active) {
          setShipments(shipmentResponse.shipments);
          setCourierLocations(liveResponse.couriers);
        }
      } catch (error) {
        if (!active) return;
        if (error instanceof Error && /authentication required|session expired|request failed \(401\)/i.test(error.message)) {
          active = false;
          window.clearInterval(interval);
          void logout().finally(() => nav({ to: "/", replace: true }));
          return;
        }
        setCourierLocations([]);
      }
    };
    void refreshTracking();
    const interval = window.setInterval(() => void refreshTracking(), 5000);
    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, [user]);

  const [customers, setCustomers] = useState<Customer[]>(DEFAULT_CUSTOMERS);
  const [hazards, setHazards] = useState<Polygon[]>(DEFAULT_HAZARDS);
  const [fleet, setFleet] = useState<FleetConfig>({ Motor: { count: 4, capacity: 60 }, "Mobil Van": { count: 2, capacity: 300 }, "Truk Kargo": { count: 1, capacity: 600 } });
  const [params, setParams] = useState({ popSize: 60, generations: 200, mutationRate: 0.3 });
  const [running, setRunning] = useState(false);
  const [history, setHistory] = useState<{ gen: number; best: number; avg: number }[]>([]);
  const [solution, setSolution] = useState<Solution | null>(null);
  const [msg, setMsg] = useState("");
  const [shipments, setShipments] = useState<ShipmentRecord[]>([]);
  const [courierLocations, setCourierLocations] = useState<CourierLocation[]>([]);
  const csvRef = useRef<HTMLInputElement>(null), geoRef = useRef<HTMLInputElement>(null);

  const totalDemand = customers.reduce((a, c) => a + c.demand, 0);
  const totalCap = (Object.keys(fleet) as VehicleType[]).reduce((a, t) => a + fleet[t].count * fleet[t].capacity, 0);

  const readFile = (f: File, fn: (t: string) => void) => f.text().then((t) => { try { fn(t); } catch (e) { setMsg(`Error: ${(e as Error).message}`); } });

  const run = async () => {
    setRunning(true); setHistory([]); setSolution(null); setMsg("");
    try {
      const sol = await optimizeRoutes({ customers, depot: DEFAULT_DEPOT, fleet, hazards, params });
      setSolution(sol);
      setHistory(sol.history);
      const shipmentResponse = await getAdminShipments();
      setShipments(shipmentResponse.shipments);
      setCourierLocations([]);
      if (sol.unassigned.length) setMsg(`${sol.unassigned.length} customers unassigned — fleet capacity insufficient.`);
    } catch (error) {
      setMsg(`Optimization failed: ${error instanceof Error ? error.message : "Backend unavailable."}`);
    } finally {
      setRunning(false);
    }
  };

  const signOut = () => {
    void logout().catch(() => undefined).then(() => nav({ to: "/", replace: true }));
  };

  const setShipmentStage = async (customerId: string, status: ShipmentStage) => {
    try {
      const updated = await updateShipmentStatus(customerId, status);
      setShipments((current) => current.map((shipment) => shipment.id === customerId ? updated : shipment));
    } catch (error) {
      setMsg(`Shipment update failed: ${error instanceof Error ? error.message : "Backend unavailable."}`);
    }
  };

  if (!user) return null;

  return (
    <TooltipProvider>
      <div className="flex min-h-screen flex-col">
        <header className="sticky top-0 z-20 flex items-center justify-between border-b border-border bg-background/90 px-6 py-3 backdrop-blur">
          <div className="flex items-center gap-2"><Dna className="h-5 w-5 text-primary" /><span className="font-bold">LogisAI</span><span className="hidden text-sm text-muted-foreground sm:inline">· Genetic Algorithm Courier Route Optimization</span></div>
          <div className="flex items-center gap-3 text-sm"><span className="font-mono text-muted-foreground">{user}</span>
            <Button size="sm" variant="outline" onClick={signOut}><LogOut className="h-4 w-4" />Sign out</Button></div>
        </header>

        <main className="mx-auto grid w-full max-w-[1500px] flex-1 gap-5 p-5 lg:grid-cols-[360px_1fr]">
          {/* Inputs */}
          <aside className="space-y-5">
            <section className="panel p-4">
              <h3 className="mb-3 flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground"><FileUp className="h-4 w-4" />Datasets</h3>
              <input ref={csvRef} type="file" accept=".csv" hidden onChange={(e) => e.target.files?.[0] && readFile(e.target.files[0], (t) => { const c = parseCSV(t); setCustomers(c); setSolution(null); setMsg(`Loaded ${c.length} customers.`); })} />
              <input ref={geoRef} type="file" accept=".geojson,.json" hidden onChange={(e) => e.target.files?.[0] && readFile(e.target.files[0], (t) => { const h = parseGeoJSON(t); setHazards(h); setSolution(null); setMsg(`Loaded ${h.length} hazard zones.`); })} />
              <div className="grid gap-2">
                <Tooltip><TooltipTrigger asChild><Button variant="secondary" className="justify-start" onClick={() => csvRef.current?.click()}><MapPin className="h-4 w-4" />Upload customers CSV <span className="ml-auto font-mono text-xs">{customers.length}</span></Button></TooltipTrigger>
                  <TooltipContent>Columns: name, lat, lng, demand (kg)</TooltipContent></Tooltip>
                <Tooltip><TooltipTrigger asChild><Button variant="secondary" className="justify-start" onClick={() => geoRef.current?.click()}><ShieldAlert className="h-4 w-4" />Upload hazard GeoJSON <span className="ml-auto font-mono text-xs">{hazards.length}</span></Button></TooltipTrigger>
                  <TooltipContent>FeatureCollection of Polygon / MultiPolygon</TooltipContent></Tooltip>
              </div>
              {msg && <p className="mt-2 text-xs text-accent">{msg}</p>}
            </section>

            <section className="panel space-y-4 p-4">
              <h3 className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground"><Truck className="h-4 w-4" />Heterogeneous fleet</h3>
              {(Object.keys(fleet) as VehicleType[]).map((t) => { const I = ICONS[t]; return (
                <div key={t} className="space-y-2 rounded-md bg-secondary p-3">
                  <div className="flex items-center gap-2 text-sm font-medium"><I className="h-4 w-4 text-primary" />{t}</div>
                  <div className="grid grid-cols-2 gap-2">
                    <label className="text-xs text-muted-foreground">Units<Input type="number" min={0} max={20} value={fleet[t].count} onChange={(e) => setFleet({ ...fleet, [t]: { ...fleet[t], count: Math.max(0, +e.target.value) } })} /></label>
                    <label className="text-xs text-muted-foreground">Capacity (kg)<Input type="number" min={1} value={fleet[t].capacity} onChange={(e) => setFleet({ ...fleet, [t]: { ...fleet[t], capacity: Math.max(1, +e.target.value) } })} /></label>
                  </div>
                </div>); })}
              <div className="flex justify-between font-mono text-xs"><span className="text-muted-foreground">Demand / Capacity</span><span className={totalDemand > totalCap ? "text-destructive" : "text-success"}>{totalDemand} / {totalCap} kg</span></div>
            </section>

            <section className="panel space-y-4 p-4">
              <h3 className="flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground"><Dna className="h-4 w-4" />GA parameters</h3>
              {([["popSize", "Population", 20, 200, 10], ["generations", "Generations", 50, 1000, 50], ["mutationRate", "Mutation rate", 0.05, 0.9, 0.05]] as const).map(([k, l, mi, ma, st]) => (
                <div key={k} className="space-y-2"><div className="flex justify-between text-xs"><span>{l}</span><span className="font-mono text-primary">{params[k]}</span></div>
                  <Slider min={mi} max={ma} step={st} value={[params[k]]} onValueChange={([v]) => setParams({ ...params, [k]: +(v ?? 0).toFixed(2) })} disabled={running} /></div>
              ))}
              <Button className="w-full" onClick={run} disabled={running || !customers.length}><Play className="h-4 w-4" />{running ? "Optimizing..." : "Run optimization"}</Button>
            </section>
          </aside>

          {/* Results */}
          <div className="min-w-0 space-y-5">
            <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
              <Kpi icon={RouteIcon} label="Total distance" value={solution ? `${solution.distance.toFixed(1)} km` : "—"} />
              <Kpi icon={Fuel} label="Fuel (LFCM)" value={solution ? `${solution.fuel.toFixed(1)} L` : "—"} />
              <Kpi icon={Fuel} label="Operational cost" value={solution ? `Rp ${solution.cost.toLocaleString("id-ID", { maximumFractionDigits: 0 })}` : "—"} />
              <Kpi icon={Truck} label="Vehicles used" value={solution ? `${solution.routes.length}` : "—"} />
              <Kpi icon={ShieldAlert} label="Hazard crossings" value={solution ? `${solution.routes.reduce((a, r) => a + r.hazardHits, 0)}` : "—"} />
            </div>
            <div className="grid gap-5 xl:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
              <section className="panel min-w-0 p-4"><h3 className="mb-3 text-sm font-semibold">Route map</h3>
                <RouteMap depot={DEFAULT_DEPOT} customers={customers} hazards={hazards} solution={solution} courierLocations={courierLocations} /></section>
              <section className="panel min-w-0 p-4"><h3 className="mb-3 text-sm font-semibold">Fitness convergence</h3>
                <div className="h-[320px]">
                  {history.length ? (
                    <ResponsiveContainer><LineChart data={history}>
                      <CartesianGrid stroke="var(--grid)" /><XAxis dataKey="gen" stroke="var(--muted-foreground)" fontSize={11} /><YAxis stroke="var(--muted-foreground)" fontSize={11} domain={["auto", "auto"]} />
                      <RTooltip contentStyle={{ background: "var(--popover)", border: "1px solid var(--border)", borderRadius: 6 }} />
                      <Legend /><Line dataKey="best" name="Best fitness" stroke="var(--route-1)" dot={false} strokeWidth={2} isAnimationActive={false} />
                      <Line dataKey="avg" name="Avg fitness" stroke="var(--route-2)" dot={false} isAnimationActive={false} />
                    </LineChart></ResponsiveContainer>
                  ) : <div className="flex h-full items-center justify-center text-sm text-muted-foreground">Run the optimizer to see convergence.</div>}
                </div>
                <p className="mt-2 text-xs text-muted-foreground">Fitness = distance + 5 × fuel + 25 × hazard crossings (+ penalty for unassigned).</p>
              </section>
            </div>
            <section className="panel p-4" aria-label="Live courier GPS">
              <div className="mb-3 flex items-center justify-between gap-3"><h3 className="text-sm font-semibold">Live courier GPS</h3><span className="font-mono text-xs text-muted-foreground">{courierLocations.length} active</span></div>
              {courierLocations.length ? <div className="overflow-x-auto"><table className="w-full text-sm">
                <thead className="text-left text-xs uppercase text-muted-foreground"><tr className="border-b border-border"><th className="py-2 pr-3">Courier</th><th className="pr-3">Vehicle</th><th className="pr-3">Coordinates</th><th className="pr-3 text-right">Speed</th><th className="text-right">Last update</th></tr></thead>
                <tbody>{courierLocations.map((location) => <tr key={location.courier} className="border-b border-border/50"><td className="py-2 pr-3 font-medium">{location.courier}</td><td className="pr-3">{location.vehicle}</td><td className="pr-3 font-mono text-xs">{location.lat.toFixed(5)}, {location.lng.toFixed(5)} ±{Math.round(location.accuracy ?? 0)} m</td><td className="pr-3 text-right">{location.speed == null ? "—" : `${(location.speed * 3.6).toFixed(1)} km/h`}</td><td className="text-right text-xs text-muted-foreground">{new Date(location.updatedAt).toLocaleTimeString()}</td></tr>)}</tbody>
              </table></div> : <p className="text-sm text-muted-foreground">No couriers are sharing a live position.</p>}
            </section>
            <Schedule solution={solution} />
            <ShipmentLifecycle shipments={shipments} onStatusChange={setShipmentStage} />
          </div>
        </main>
        <Footer />
      </div>
    </TooltipProvider>
  );
}

function ShipmentLifecycle({ shipments, onStatusChange }: { shipments: ShipmentRecord[]; onStatusChange: (customerId: string, status: ShipmentStage) => void }) {
  return (
    <section className="panel p-4">
      <div className="mb-3 flex items-center justify-between gap-3"><h3 className="text-sm font-semibold">Shipment lifecycle</h3><span className="font-mono text-xs text-muted-foreground">{shipments.length} shipments</span></div>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[980px] text-sm">
          <thead className="text-left text-xs uppercase text-muted-foreground"><tr className="border-b border-border"><th className="py-2 pr-3">Shipment</th><th className="pr-3">Courier / vehicle</th><th className="pr-3">Stage</th><th className="pr-3">Created at</th><th className="pr-3">Started at</th><th className="pr-3">Delivered at</th><th>Last status update</th></tr></thead>
          <tbody>{shipments.map((shipment) => <tr key={shipment.id} className="border-b border-border/50 align-top">
            <td className="py-2 pr-3"><span className="font-medium">{shipment.name}</span><span className="ml-2 font-mono text-xs text-muted-foreground">{shipment.demand} kg</span></td>
            <td className="pr-3 text-xs">{shipment.assignedCourier ?? "Unassigned"}<br /><span className="text-muted-foreground">{shipment.vehicle ?? "—"}</span></td>
            <td className="pr-3"><select aria-label={`Stage for ${shipment.name}`} className="h-9 rounded-md border border-input bg-background px-2 text-xs" value={shipment.status} onChange={(event) => onStatusChange(shipment.id, event.target.value as ShipmentStage)}>{SHIPMENT_STAGES.map((stage) => <option key={stage} value={stage}>{stage}</option>)}</select></td>
            <td className="pr-3 text-xs text-muted-foreground">{new Date(shipment.createdAt).toLocaleString()}</td>
            <td className="pr-3 text-xs text-muted-foreground">{shipment.startedAt ? new Date(shipment.startedAt).toLocaleString() : "—"}</td>
            <td className="pr-3 text-xs text-muted-foreground">{shipment.deliveredAt ? new Date(shipment.deliveredAt).toLocaleString() : "—"}</td>
            <td className="text-xs text-muted-foreground">{new Date(shipment.updatedAt).toLocaleString()}</td>
          </tr>)}
          {!shipments.length && <tr><td colSpan={7} className="py-6 text-center text-sm text-muted-foreground">Run optimization to create and track shipments.</td></tr>}</tbody>
        </table>
      </div>
    </section>
  );
}

function Kpi({ icon: I, label, value }: { icon: typeof Bike; label: string; value: string }) {
  return <div className="panel p-4"><div className="flex items-center gap-2 text-xs text-muted-foreground"><I className="h-4 w-4 text-accent" />{label}</div><div className="mt-1 font-mono text-2xl font-semibold">{value}</div></div>;
}

function Schedule({ solution }: { solution: Solution | null }) {
  const [q, setQ] = useState(""); const [type, setType] = useState("all");
  const rows = useMemo(() => (solution?.routes ?? []).map((r, i) => ({ r, i })).filter(({ r }) =>
    (type === "all" || r.type === type) && (r.vehicle.toLowerCase().includes(q.toLowerCase()) || r.stops.some((s) => s.name.toLowerCase().includes(q.toLowerCase())))), [solution, q, type]);
  return (
    <section className="panel p-4">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-3"><h3 className="text-sm font-semibold">Delivery schedule</h3>
        <div className="flex gap-2"><div className="relative"><Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" /><Input placeholder="Search vehicle or customer" className="w-56 pl-8" value={q} onChange={(e) => setQ(e.target.value)} /></div>
          <Select value={type} onValueChange={setType}><SelectTrigger className="w-36"><SelectValue /></SelectTrigger><SelectContent>
            <SelectItem value="all">All vehicles</SelectItem><SelectItem value="Motor">Motor</SelectItem><SelectItem value="Mobil Van">Mobil Van</SelectItem><SelectItem value="Truk Kargo">Truk Kargo</SelectItem></SelectContent></Select></div></div>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="text-left text-xs uppercase text-muted-foreground"><tr className="border-b border-border">
            <th className="py-2 pr-3">Vehicle</th><th className="pr-3">Sequence</th><th className="pr-3 text-right">Distance</th><th className="pr-3 text-right">Load</th><th className="pr-3 text-right">Fuel</th><th className="text-right">Hazards</th></tr></thead>
          <tbody>
            {rows.map(({ r, i }) => (
              <tr key={r.vehicle} className="border-b border-border/50 align-top transition-colors hover:bg-secondary/50">
                <td className="py-2 pr-3 whitespace-nowrap"><span className="mr-2 inline-block h-2.5 w-2.5 rounded-full" style={{ background: routeColor(i) }} />{r.vehicle}</td>
                <td className="pr-3 text-xs text-muted-foreground">Depot → {r.stops.map((s, k) => <span key={s.id}><span className="font-mono text-primary">{k + 1}.</span> {s.name} → </span>)}Depot</td>
                <td className="pr-3 text-right font-mono">{r.distance.toFixed(1)} km</td>
                <td className="pr-3 text-right font-mono">{r.load}/{r.capacity} kg</td>
                <td className="pr-3 text-right font-mono">{r.fuel.toFixed(2)} L</td>
                <td className={`text-right font-mono ${r.hazardHits ? "text-destructive" : "text-success"}`}>{r.hazardHits}</td>
              </tr>))}
            {!rows.length && <tr><td colSpan={6} className="py-8 text-center text-muted-foreground">{solution ? "No matching routes." : "No schedule yet — run the optimizer."}</td></tr>}
          </tbody>
        </table>
      </div>
    </section>
  );
}
