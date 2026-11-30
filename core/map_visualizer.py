from __future__ import annotations

from typing import Any, Dict, List, Optional

import folium

from core.models import Customer, Depot, HazardZone, OptimizationResult


ROUTE_COLORS = [
    "#2563eb",  # Blue
    "#16a34a",  # Green
    "#dc2626",  # Red
    "#d97706",  # Amber
    "#9333ea",  # Purple
    "#0891b2",  # Cyan
    "#e11d48",  # Rose
    "#4f46e5",  # Indigo
]


class MapVisualizer:
    """Visualisasi peta Leaflet/Folium untuk rute, hazard, dan kurir."""

    def __init__(
        self,
        depot: Depot,
        customers: List[Any],
        hazards: List[HazardZone],
        result: Optional[OptimizationResult] = None,
        courier_locations: Optional[Dict[str, dict]] = None,
        shipments: Optional[dict] = None,
    ) -> None:
        self.depot = depot
        self.customers = customers
        self.hazards = hazards
        self.result = result
        self.courier_locations = courier_locations or {}
        self.shipments = shipments or {}
        self.map = self._build_base_map()

    def _build_base_map(self) -> folium.Map:
        m = folium.Map(
            location=[self.depot.lat, self.depot.lng],
            zoom_start=11,
            tiles=None,
            control_scale=True,
        )

        # ESRI Satellite Imagery
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Tiles © Esri — Source: Esri, Maxar, Earthstar Geographics, and the GIS User Community",
            name="ESRI Satellite",
            overlay=False,
            control=True,
        ).add_to(m)

        # Optional: Add light label overlay for road names
        folium.TileLayer(
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
            attr="Labels © Esri",
            name="ESRI Labels",
            overlay=True,
            control=True,
        ).add_to(m)

        folium.LayerControl(collapsed=False).add_to(m)
        return m

    def gambar_zona_macet(self) -> None:
        for hz in self.hazards:
            lat_lng_coords = [[lat, lng] for (lng, lat) in hz.coords]
            color = "#ef4444" if hz.severity == "High" else "#f59e0b"

            folium.Polygon(
                locations=lat_lng_coords,
                color=color,
                weight=2,
                fill=True,
                fill_color=color,
                fill_opacity=0.25,
                popup=folium.Popup(
                    f"""
                    <div style="font-family: sans-serif; font-size: 13px;">
                        <b style="color: {color};">⚠️ {hz.name}</b><br/>
                        <b>Tingkat Bahaya:</b> {hz.severity}<br/>
                        <small>{hz.description}</small>
                    </div>
                    """,
                    max_width=260,
                ),
                tooltip=f"⚠️ Zona Hambatan: {hz.name}",
            ).add_to(self.map)

    def gambar_depot(self) -> None:
        folium.Marker(
            location=[self.depot.lat, self.depot.lng],
            popup=folium.Popup(
                f"""
                <div style="font-family: sans-serif; font-size: 13px;">
                    <b style="color: #dc2626;">🏢 {self.depot.name}</b><br/>
                    <i>Hub Distribusi Utama</i><br/>
                    Koordinat: {self.depot.lat:.4f}, {self.depot.lng:.4f}
                </div>
                """,
                max_width=250,
            ),
            tooltip=f"🏢 Hub / Depot: {self.depot.name}",
            icon=folium.Icon(color="red", icon="home", prefix="fa"),
        ).add_to(self.map)

    def gambar_rute_polyline(self) -> None:
        if not self.result or not self.result.routes:
            # No routes optimized yet: just plot all customer points
            for customer in self.customers:
                folium.CircleMarker(
                    location=[customer.lat, customer.lng],
                    radius=6,
                    color="#0284c7",
                    weight=2,
                    fill=True,
                    fill_color="#38bdf8",
                    fill_opacity=0.8,
                    tooltip=f"📦 {customer.name} ({customer.demand} kg)",
                ).add_to(self.map)
            return

        for idx, route in enumerate(self.result.routes):
            color = ROUTE_COLORS[idx % len(ROUTE_COLORS)]
            path_coords = [[self.depot.lat, self.depot.lng]]

            for stop_idx, stop in enumerate(route.stops, start=1):
                path_coords.append([stop.lat, stop.lng])

                status_label = "Draft"
                if stop.id in self.shipments:
                    status_label = self.shipments[stop.id].status

                status_color = "#10b981" if status_label == "Completed" else "#3b82f6"

                folium.CircleMarker(
                    location=[stop.lat, stop.lng],
                    radius=8,
                    color=color,
                    weight=2,
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.9,
                    popup=folium.Popup(
                        f"""
                        <div style="font-family: sans-serif; font-size: 12px; min-width: 170px;">
                            <b style="color: {color};">Stop #{stop_idx} — {route.vehicle_id}</b><br/>
                            <b>Nama:</b> {stop.name}<br/>
                            <b>Muatan:</b> {stop.demand} kg<br/>
                            <b>Status:</b> <span style="color: {status_color}; font-weight: bold;">{status_label}</span><br/>
                            <a href="https://www.google.com/maps/search/?api=1&query={stop.lat},{stop.lng}" target="_blank" style="display:inline-block; margin-top:4px; color:#2563eb; text-decoration:none;">🗺️ Buka Google Maps</a>
                        </div>
                        """,
                        max_width=260,
                    ),
                    tooltip=f"#{stop_idx} {stop.name} ({stop.demand} kg) - {route.vehicle_id}",
                ).add_to(self.map)

            path_coords.append([self.depot.lat, self.depot.lng])

            folium.PolyLine(
                locations=path_coords,
                color=color,
                weight=4,
                opacity=0.85,
                tooltip=f"Rute: {route.vehicle_id} ({route.distance:.1f} km, {route.load}/{route.capacity} kg)",
            ).add_to(self.map)

        # Highlight unassigned customers
        for unassigned in self.result.unassigned:
            folium.CircleMarker(
                location=[unassigned.lat, unassigned.lng],
                radius=6,
                color="#64748b",
                weight=1,
                fill=True,
                fill_color="#94a3b8",
                fill_opacity=0.6,
                tooltip=f"❌ Belum Terangkut: {unassigned.name} ({unassigned.demand} kg)",
            ).add_to(self.map)

    def gambar_posisi_kurir(self) -> None:
        for courier_id, loc in self.courier_locations.items():
            c_lat = loc.get("lat")
            c_lng = loc.get("lng")
            c_veh = loc.get("vehicle", "Armada")
            speed = loc.get("speed", 0.0)
            updated_at = loc.get("updated_at", "")

            if c_lat is None or c_lng is None:
                continue

            folium.Marker(
                location=[c_lat, c_lng],
                popup=folium.Popup(
                    f"""
                    <div style="font-family: sans-serif; font-size: 13px;">
                        <b style="color: #059669;">🛰️ Live GPS: {courier_id}</b><br/>
                        <b>Armada:</b> {c_veh}<br/>
                        <b>Kecepatan:</b> {speed:.1f} km/h<br/>
                        <b>Update:</b> {updated_at}
                    </div>
                    """,
                    max_width=250,
                ),
                tooltip=f"🛰️ Posisi Real-time {courier_id} ({c_veh})",
                icon=folium.Icon(color="green", icon="truck", prefix="fa"),
            ).add_to(self.map)

            history = loc.get("history", [])
            if len(history) > 1:
                trail_coords = [[pt["lat"], pt["lng"]] for pt in history]
                folium.PolyLine(
                    locations=trail_coords,
                    color="#10b981",
                    weight=3,
                    dash_array="5, 10",
                    opacity=0.7,
                ).add_to(self.map)

    def render(self) -> folium.Map:
        self.gambar_zona_macet()
        self.gambar_depot()
        self.gambar_rute_polyline()
        self.gambar_posisi_kurir()
        return self.map


def render_route_map(
    depot: Depot,
    customers: List[Customer],
    hazards: List[HazardZone],
    result: Optional[OptimizationResult] = None,
    courier_locations: Optional[Dict[str, dict]] = None,
    shipments: Optional[dict] = None,
) -> folium.Map:
    """Fungsi kompatibilitas untuk app.py."""
    return MapVisualizer(
        depot=depot,
        customers=customers,
        hazards=hazards,
        result=result,
        courier_locations=courier_locations,
        shipments=shipments,
    ).render()
