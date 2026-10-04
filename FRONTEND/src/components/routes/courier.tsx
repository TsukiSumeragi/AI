import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useEffect, useRef, useState } from "react";
import { Check, ClipboardList, LocateFixed, LogOut, MapPin, Navigation, Package, Truck } from "lucide-react";
import { Button } from "@/ui/button";
import { Footer } from "@/Footer";
import { getCourierTasks, SHIPMENT_STAGES, startCourierRoute, updateCourierLocation, updateShipmentStatus, type CourierLocation, type CourierTasks, type ShipmentStage } from "@/lib/api";
import { getSession, logout } from "@/lib/auth";

export const Route = createFileRoute("/courier")({
  head: () => ({
    meta: [
      { title: "My delivery route — LogisAI" },
      { name: "description", content: "Courier delivery tasks and route sequence." },
    ],
  }),
  component: CourierPage,
});

function CourierPage() {
  const nav = useNavigate();
  const [tasks, setTasks] = useState<CourierTasks | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState<string | null>(null);
  const [startingRoute, setStartingRoute] = useState(false);
  const [tracking, setTracking] = useState(false);
  const [currentLocation, setCurrentLocation] = useState<CourierLocation | null>(null);
  const [gpsRetry, setGpsRetry] = useState(0);
  const watchId = useRef<number | null>(null);
  const lastLocationPost = useRef(0);

  useEffect(() => {
    const session = getSession();
    if (!session) {
      nav({ to: "/", replace: true });
      return;
    }
    if (session.role === "admin") {
      nav({ to: "/dashboard", replace: true });
      return;
    }
    getCourierTasks()
      .then((loaded) => {
        setTasks(loaded);
        setCurrentLocation(loaded.currentLocation);
      })
      .catch((reason: unknown) => setError(reason instanceof Error ? reason.message : "Unable to load assigned tasks."))
      .finally(() => setLoading(false));
  }, [nav]);

  useEffect(() => {
    if (!tasks?.routeStartedAt) return;
    if (!navigator.geolocation) {
      setError("This browser does not support GPS location.");
      return;
    }

    setError("");
    const currentWatchId = navigator.geolocation.watchPosition(
      (position) => {
        const { latitude: lat, longitude: lng } = position.coords;
        const localLocation: CourierLocation = {
          courier: tasks.courier,
          vehicle: tasks.vehicle,
          lat,
          lng,
          accuracy: position.coords.accuracy,
          heading: position.coords.heading,
          speed: position.coords.speed,
          updatedAt: new Date(position.timestamp).toISOString(),
          history: currentLocation?.history ?? [],
        };
        setCurrentLocation(localLocation);

        if (Date.now() - lastLocationPost.current < 3000) return;
        lastLocationPost.current = Date.now();
        void updateCourierLocation(position.coords)
          .then((savedLocation) => {
            setCurrentLocation(savedLocation);
            setTasks((current) => current ? { ...current, currentLocation: savedLocation } : current);
            setTracking(true);
          })
          .catch((reason: unknown) => setError(reason instanceof Error ? reason.message : "Unable to share your GPS location."));
      },
      (reason) => {
        setTracking(false);
        if (reason.code === reason.PERMISSION_DENIED) setError("Location access is blocked. Allow location in your browser, then retry GPS.");
        else if (reason.code === reason.POSITION_UNAVAILABLE) setError("Your current GPS position is unavailable. Move to an area with a clear signal and retry.");
        else setError("GPS location timed out. Retry to continue sharing your position.");
      },
      { enableHighAccuracy: true, maximumAge: 3000, timeout: 15000 },
    );
    watchId.current = currentWatchId;
    return () => {
      navigator.geolocation.clearWatch(currentWatchId);
      if (watchId.current === currentWatchId) watchId.current = null;
      setTracking(false);
    };
  }, [tasks?.routeStartedAt, tasks?.courier, tasks?.vehicle, gpsRetry]);

  const startRoute = async () => {
    if (tasks?.routeStartedAt) {
      setGpsRetry((attempt) => attempt + 1);
      return;
    }
    setStartingRoute(true);
    setError("");
    try {
      const started = await startCourierRoute();
      setTasks(started);
      setCurrentLocation(started.currentLocation);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to start your route.");
    } finally {
      setStartingRoute(false);
    }
  };

  const changeStatus = async (customerId: string, status: ShipmentStage) => {
    setUpdating(customerId);
    setError("");
    try {
      const updated = await updateShipmentStatus(customerId, status);
      setTasks((current) => current && ({
        ...current,
        stops: current.stops.map((stop) => stop.id === customerId ? {
          ...stop,
          status: updated.status,
          delivered: updated.status === "Completed",
          createdAt: updated.createdAt,
          startedAt: updated.startedAt,
          deliveredAt: updated.deliveredAt,
          updatedAt: updated.updatedAt,
          history: updated.history,
        } : stop),
      }));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to update delivery status.");
    } finally {
      setUpdating(null);
    }
  };

  const signOut = async () => {
    await logout().catch(() => undefined);
    nav({ to: "/", replace: true });
  };

  return (
    <div className="flex min-h-screen flex-col bg-background">
      <header className="sticky top-0 z-10 flex items-center justify-between border-b border-border bg-background/95 px-4 py-3 backdrop-blur sm:px-6">
        <div className="flex items-center gap-2 font-semibold"><Truck className="h-5 w-5 text-primary" />LogisAI Courier</div>
        <Button size="sm" variant="outline" onClick={() => void signOut()} aria-label="Sign out"><LogOut className="h-4 w-4" /><span className="hidden sm:inline">Sign out</span></Button>
      </header>
      <main className="mx-auto w-full max-w-2xl flex-1 space-y-4 px-4 py-5 sm:px-6">
        <div className="flex items-end justify-between gap-3">
          <div><p className="text-xs font-medium uppercase text-muted-foreground">Today&apos;s route</p><h1 className="mt-1 text-2xl font-semibold">Delivery tasks</h1></div>
          {tasks && <div className="text-right"><p className="font-mono text-sm">{tasks.totalDistance.toFixed(1)} km</p><p className="text-xs text-muted-foreground">{tasks.vehicle}</p></div>}
        </div>

        {tasks && <section className="panel flex flex-wrap items-center justify-between gap-3 p-4" aria-label="Live GPS tracking">
          <div className="flex min-w-0 items-center gap-3">
            <LocateFixed className={`h-5 w-5 shrink-0 ${tracking ? "text-success" : "text-muted-foreground"}`} />
            <div className="min-w-0">
              <p className="text-sm font-medium">{tracking ? "GPS sharing live" : tasks.routeStartedAt ? "Route started · GPS paused" : "Location sharing is off"}</p>
              {currentLocation && <p className="truncate font-mono text-xs text-muted-foreground">{currentLocation.lat.toFixed(5)}, {currentLocation.lng.toFixed(5)} · ±{Math.round(currentLocation.accuracy ?? 0)} m</p>}
              {!currentLocation && <p className="text-xs text-muted-foreground">Location is requested when you start your route.</p>}
            </div>
          </div>
          <Button onClick={() => void startRoute()} disabled={startingRoute} className="w-full sm:w-auto">
            <LocateFixed className="h-4 w-4" />{startingRoute ? "Starting route..." : tasks.routeStartedAt ? "Retry GPS" : "Start route & share location"}
          </Button>
        </section>}

        {loading && <p className="py-12 text-center text-sm text-muted-foreground">Loading your assigned route...</p>}
        {error && <div role="alert" className="rounded-md border border-border bg-card p-4 text-sm text-muted-foreground">{error}</div>}
        {!loading && !error && tasks && <>
          <section className="grid grid-cols-2 gap-3" aria-label="Route summary">
            <div className="panel p-4"><p className="text-xs text-muted-foreground">Vehicle</p><p className="mt-1 flex items-center gap-2 font-medium"><Truck className="h-4 w-4 text-primary" />{tasks.type}</p></div>
            <div className="panel p-4"><p className="text-xs text-muted-foreground">Total package load</p><p className="mt-1 flex items-center gap-2 font-medium"><Package className="h-4 w-4 text-accent" />{tasks.totalLoad} kg</p></div>
          </section>
          <section className="space-y-3" aria-label="Assigned stops">
            {tasks.stops.map((stop) => (
              <article key={stop.id} className={`panel p-4 ${stop.delivered ? "opacity-70" : ""}`}>
                <div className="flex items-start gap-3">
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-secondary font-mono text-sm font-semibold">{stop.sequence}</span>
                  <div className="min-w-0 flex-1">
                    <h2 className="font-semibold">{stop.name}</h2>
                    <p className="mt-1 text-xs font-medium text-primary">{stop.status}</p>
                    <p className="mt-1 flex items-center gap-1.5 text-sm text-muted-foreground"><Package className="h-4 w-4" />{stop.demand} kg</p>
                    <p className="mt-1 flex items-center gap-1.5 text-xs text-muted-foreground"><MapPin className="h-3.5 w-3.5" />{stop.lat.toFixed(5)}, {stop.lng.toFixed(5)} · {stop.legDistance.toFixed(1)} km leg</p>
                    <a
                      href={`https://www.google.com/maps/search/?api=1&query=${stop.lat},${stop.lng}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      aria-label={`Navigate to ${stop.name} in Google Maps`}
                      className="mt-3 inline-flex h-10 w-full items-center justify-center gap-2 rounded-md bg-primary px-4 text-sm font-semibold text-primary-foreground shadow-sm transition-colors hover:bg-primary/90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                    >
                      <Navigation className="h-4 w-4" />Navigate in Google Maps
                    </a>
                    <div className="mt-2 grid grid-cols-1 gap-x-3 gap-y-1 text-xs text-muted-foreground sm:grid-cols-2">
                      <span>Created: {new Date(stop.createdAt).toLocaleString()}</span>
                      <span>Started: {stop.startedAt ? new Date(stop.startedAt).toLocaleString() : "—"}</span>
                      <span>Delivered: {stop.deliveredAt ? new Date(stop.deliveredAt).toLocaleString() : "—"}</span>
                      <span>Updated: {new Date(stop.updatedAt).toLocaleString()}</span>
                    </div>
                  </div>
                </div>
                <label className="mt-4 block space-y-1 text-xs text-muted-foreground">
                  Shipment stage
                  <select className="h-10 w-full rounded-md border border-input bg-background px-3 text-sm text-foreground" value={stop.status} disabled={updating === stop.id} onChange={(event) => void changeStatus(stop.id, event.target.value as ShipmentStage)}>
                    {SHIPMENT_STAGES.map((stage) => <option key={stage} value={stage}>{stage}</option>)}
                  </select>
                </label>
                <Button className="mt-3 w-full" variant={stop.delivered ? "secondary" : "default"} disabled={!tasks.routeStartedAt || stop.delivered || updating === stop.id} onClick={() => void changeStatus(stop.id, "Completed")}>
                  <Check className="h-4 w-4" />{stop.delivered ? "Delivered" : updating === stop.id ? "Updating..." : "Mark as delivered"}
                </Button>
              </article>
            ))}
          </section>
        </>}
        {!loading && !error && !tasks && <div className="panel p-6 text-center"><ClipboardList className="mx-auto h-8 w-8 text-muted-foreground" /><p className="mt-3 font-medium">No route assigned</p><p className="mt-1 text-sm text-muted-foreground">Ask dispatch to run route optimization.</p></div>}
      </main>
      <Footer />
    </div>
  );
}