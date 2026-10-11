from __future__ import annotations

from typing import Dict, List, Optional
import folium
from folium import plugins

from core.models import Customer, Depot, HazardZone, OptimizationResult, Route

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


def render_route_map(
    depot: Depot,
    customers: List[Customer],
    hazards: List[HazardZone],
    result: Optional[OptimizationResult] = None,
    courier_locations: Optional[Dict[str, dict]] = None,
    shipments: Optional[dict] = None,
) -> folium.Map:
    """
    Renders an interactive, aesthetic Folium map showing Depot, Customers,
    Hazard Zones, GA Optimized Routes, and Live Courier locations.
    """
    # Center map on Depot
    m = folium.Map(
        location=[depot.lat, depot.lng],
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

    # 1. Render Hazard Polygons
    for hz in hazards:
        # Folium takes polygon coordinates as [lat, lng]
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
        ).add_to(m)

    # 2. Render Depot
    folium.Marker(
        location=[depot.lat, depot.lng],
        popup=folium.Popup(
            f"""
            <div style="font-family: sans-serif; font-size: 13px;">
                <b style="color: #dc2626;">🏢 {depot.name}</b><br/>
                <i>Hub Distribusi Utama</i><br/>
                Koordinat: {depot.lat:.4f}, {depot.lng:.4f}
            </div>
            """,
            max_width=250,
        ),
        tooltip=f"🏢 Hub / Depot: {depot.name}",
        icon=folium.Icon(color="red", icon="home", prefix="fa"),
    ).add_to(m)

    # 3. Render Routes if available
    if result and result.routes:
        for idx, route in enumerate(result.routes):
            color = ROUTE_COLORS[idx % len(ROUTE_COLORS)]

            # Route coordinates: Depot -> Stop 1 -> ... -> Stop N -> Depot
            path_coords = [[depot.lat, depot.lng]]
            for stop_idx, stop in enumerate(route.stops, start=1):
                path_coords.append([stop.lat, stop.lng])

                status_label = "Draft"
                if shipments and stop.id in shipments:
                    status_label = shipments[stop.id].status

                status_color = "#10b981" if status_label == "Completed" else "#3b82f6"

                # Stop Marker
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
                ).add_to(m)

            path_coords.append([depot.lat, depot.lng])

            # Draw Route Line
            folium.PolyLine(
                locations=path_coords,
                color=color,
                weight=4,
                opacity=0.85,
                tooltip=f"Rute: {route.vehicle_id} ({route.distance:.1f} km, {route.load}/{route.capacity} kg)",
            ).add_to(m)

        # Highlight unassigned customers
        for un in result.unassigned:
            folium.CircleMarker(
                location=[un.lat, un.lng],
                radius=6,
                color="#64748b",
                weight=1,
                fill=True,
                fill_color="#94a3b8",
                fill_opacity=0.6,
                tooltip=f"❌ Belum Terangkut: {un.name} ({un.demand} kg)",
            ).add_to(m)

    else:
        # No routes optimized yet: just plot all customer points
        for c in customers:
            folium.CircleMarker(
                location=[c.lat, c.lng],
                radius=6,
                color="#0284c7",
                weight=2,
                fill=True,
                fill_color="#38bdf8",
                fill_opacity=0.8,
                tooltip=f"📦 {c.name} ({c.demand} kg)",
            ).add_to(m)

    # 4. Live Courier Positions
    if courier_locations:
        for courier_id, loc in courier_locations.items():
            c_lat = loc.get("lat")
            c_lng = loc.get("lng")
            c_veh = loc.get("vehicle", "Armada")
            speed = loc.get("speed", 0.0)
            updated_at = loc.get("updated_at", "")

            if c_lat is not None and c_lng is not None:
                # Add pulsing live icon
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
                ).add_to(m)

                # Trail if available
                history = loc.get("history", [])
                if len(history) > 1:
                    trail_coords = [[pt["lat"], pt["lng"]] for pt in history]
                    folium.PolyLine(
                        locations=trail_coords,
                        color="#10b981",
                        weight=3,
                        dash_array="5, 10",
                        opacity=0.7,
                    ).add_to(m)

    return m
