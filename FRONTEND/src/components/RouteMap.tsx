import { useEffect, useState, type ComponentType } from "react";
import type { Customer, Polygon, Solution } from "@/lib/ga";
import type { CourierLocation } from "@/lib/api";

export type RouteMapProps = {
  depot: { name: string; lat: number; lng: number };
  customers: Customer[];
  hazards: Polygon[];
  solution: Solution | null;
  courierLocations?: CourierLocation[];
};

const COLORS = ["var(--route-1)", "var(--route-2)", "var(--route-3)", "var(--route-4)", "var(--route-5)", "var(--route-6)"];
export const routeColor = (i: number) => COLORS[i % COLORS.length];

export function RouteMap(props: RouteMapProps) {
  const [MapView, setMapView] = useState<ComponentType<RouteMapProps> | null>(null);
  const [loadFailed, setLoadFailed] = useState(false);

  useEffect(() => {
    let active = true;
    import("./LeafletRouteMap")
      .then(({ LeafletRouteMap }) => {
        if (active) setMapView(() => LeafletRouteMap);
      })
      .catch(() => {
        if (active) setLoadFailed(true);
      });
    return () => { active = false; };
  }, []);

  if (loadFailed) return <div className="flex h-[360px] items-center justify-center rounded-md border border-border text-sm text-muted-foreground">Unable to load the route map.</div>;
  if (!MapView) return <div className="flex h-[360px] items-center justify-center rounded-md border border-border text-sm text-muted-foreground">Loading route map...</div>;
  return <MapView {...props} />;
}
