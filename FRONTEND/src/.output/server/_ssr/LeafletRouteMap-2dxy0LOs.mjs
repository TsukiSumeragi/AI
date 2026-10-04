import { i as __toESM } from "../_runtime.mjs";
import { u as require_react } from "../_libs/@floating-ui/react-dom+[...].mjs";
import { s as require_jsx_runtime } from "../_libs/@radix-ui/react-collection+[...].mjs";
import { a as haversine, c as routeColor } from "./ga-CDLg08wI.mjs";
//#region node_modules/.nitro/vite/services/ssr/assets/LeafletRouteMap-2dxy0LOs.js
var import_react = /* @__PURE__ */ __toESM(require_react());
var import_jsx_runtime = require_jsx_runtime();
function toLatLng([lng, lat]) {
	return [lat, lng];
}
function pointIsInside(point, polygon) {
	const [lat, lng] = point;
	let inside = false;
	for (let index = 0, previous = polygon.length - 1; index < polygon.length; previous = index++) {
		const current = polygon[index];
		const previousPoint = polygon[previous];
		if (!current || !previousPoint) continue;
		const [currentLng, currentLat] = current;
		const [previousLng, previousLat] = previousPoint;
		if (currentLat > lat !== previousLat > lat && lng < (previousLng - currentLng) * (lat - currentLat) / (previousLat - currentLat) + currentLng) inside = !inside;
	}
	return inside;
}
function segmentIsClear(start, end, polygon) {
	for (let step = 1; step < 50; step++) {
		const fraction = step / 50;
		if (pointIsInside([start[0] + (end[0] - start[0]) * fraction, start[1] + (end[1] - start[1]) * fraction], polygon)) return false;
	}
	return true;
}
function boundaryArc(vertices, startIndex, endIndex, direction) {
	const first = vertices[startIndex];
	if (!first) return [];
	const arc = [first];
	let index = startIndex;
	while (index !== endIndex && arc.length <= vertices.length) {
		index = (index + direction + vertices.length) % vertices.length;
		const vertex = vertices[index];
		if (vertex) arc.push(vertex);
	}
	return arc;
}
function detourAroundPolygon(start, end, polygon) {
	if (segmentIsClear(start, end, polygon)) return [start, end];
	const first = polygon[0];
	const last = polygon.at(-1);
	const vertices = (polygon.length > 3 && first !== void 0 && last !== void 0 && first[0] === last[0] && first[1] === last[1] ? polygon.slice(0, -1) : polygon).map(toLatLng);
	let bestPath = null;
	let bestDistance = Number.POSITIVE_INFINITY;
	for (let entry = 0; entry < vertices.length; entry++) {
		const entryVertex = vertices[entry];
		if (!entryVertex || !segmentIsClear(start, entryVertex, polygon)) continue;
		for (let exit = 0; exit < vertices.length; exit++) {
			const exitVertex = vertices[exit];
			if (!exitVertex || !segmentIsClear(exitVertex, end, polygon)) continue;
			for (const direction of [1, -1]) {
				const candidate = [
					start,
					...boundaryArc(vertices, entry, exit, direction),
					end
				];
				let distance = 0;
				for (let index = 1; index < candidate.length; index++) {
					const from = candidate[index - 1];
					const to = candidate[index];
					if (from && to) distance += haversine({
						lat: from[0],
						lng: from[1]
					}, {
						lat: to[0],
						lng: to[1]
					});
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
function routeAroundHazards(points, hazards) {
	if (!points.length) return [];
	let path = points;
	for (const hazard of hazards) {
		const first = path[0];
		if (!first) continue;
		const detoured = [first];
		for (let index = 0; index < path.length - 1; index++) {
			const start = path[index];
			const end = path[index + 1];
			if (start && end) detoured.push(...detourAroundPolygon(start, end, hazard.coords).slice(1));
		}
		path = detoured;
	}
	return path;
}
function LeafletRouteMap({ depot, customers, hazards, solution, courierLocations = [] }) {
	const mapHost = (0, import_react.useRef)(null);
	const mapRef = (0, import_react.useRef)(null);
	const routeLayersRef = (0, import_react.useRef)(null);
	const courierLayersRef = (0, import_react.useRef)(null);
	const [leaflet, setLeaflet] = (0, import_react.useState)(null);
	const [mapFailed, setMapFailed] = (0, import_react.useState)(false);
	(0, import_react.useEffect)(() => {
		let disposed = false;
		let resizeObserver;
		import("../_libs/leaflet.mjs").then((n) => /* @__PURE__ */ __toESM(n.t())).then(({ default: L }) => {
			const container = mapHost.current;
			if (disposed || !container) return;
			const map = L.map(container, { scrollWheelZoom: true }).setView([depot.lat, depot.lng], 9);
			mapRef.current = map;
			L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { attribution: "&copy; OpenStreetMap contributors" }).addTo(map);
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
	(0, import_react.useEffect)(() => {
		if (!leaflet || !mapRef.current) return;
		routeLayersRef.current?.remove();
		const layers = leaflet.layerGroup();
		for (const hazard of hazards) leaflet.polygon(hazard.coords.map(toLatLng), {
			color: "var(--hazard)",
			fillColor: "var(--hazard)",
			fillOpacity: .18,
			dashArray: "4 3"
		}).bindPopup(hazard.name).addTo(layers);
		for (const [index, route] of solution?.routes.entries() ?? []) {
			const points = routeAroundHazards([
				depot,
				...route.stops,
				depot
			].map(({ lat, lng }) => [lat, lng]), hazards);
			leaflet.polyline(points, {
				color: routeColor(index),
				weight: 13,
				opacity: .22,
				lineCap: "round",
				lineJoin: "round"
			}).addTo(layers);
			leaflet.polyline(points, {
				color: routeColor(index),
				weight: 4,
				opacity: .96,
				lineCap: "round",
				lineJoin: "round"
			}).bindPopup(`${route.vehicle}: ${route.stops.length} stops, ${route.distance.toFixed(1)} km`).addTo(layers);
		}
		for (const customer of customers) leaflet.circleMarker([customer.lat, customer.lng], {
			radius: 6,
			color: "var(--foreground)",
			fillColor: "var(--foreground)",
			fillOpacity: 1
		}).bindPopup(`${customer.name} · ${customer.demand} kg`).addTo(layers);
		leaflet.circleMarker([depot.lat, depot.lng], {
			radius: 9,
			color: "var(--primary)",
			fillColor: "var(--primary)",
			fillOpacity: 1
		}).bindPopup(depot.name).addTo(layers);
		layers.addTo(mapRef.current);
		routeLayersRef.current = layers;
		const points = [
			[depot.lat, depot.lng],
			...customers.map(({ lat, lng }) => [lat, lng]),
			...hazards.flatMap((hazard) => hazard.coords.map(toLatLng))
		];
		if (points.length > 1) mapRef.current.fitBounds(points, { padding: [24, 24] });
		return () => {
			layers.remove();
		};
	}, [
		leaflet,
		depot,
		customers,
		hazards,
		solution
	]);
	(0, import_react.useEffect)(() => {
		if (!leaflet || !mapRef.current) return;
		courierLayersRef.current?.remove();
		const layers = leaflet.layerGroup();
		for (const courier of courierLocations) {
			if (courier.history.length > 1) leaflet.polyline(courier.history.map(({ lat, lng }) => [lat, lng]), {
				color: "#38bdf8",
				weight: 3,
				opacity: .5,
				dashArray: "5 7"
			}).addTo(layers);
			leaflet.circleMarker([courier.lat, courier.lng], {
				radius: 10,
				color: "#e0f2fe",
				weight: 3,
				fillColor: "#0284c7",
				fillOpacity: 1
			}).bindPopup(`${courier.courier} · ${courier.vehicle}<br>${courier.lat.toFixed(5)}, ${courier.lng.toFixed(5)}`).addTo(layers);
		}
		layers.addTo(mapRef.current);
		courierLayersRef.current = layers;
		return () => {
			layers.remove();
		};
	}, [leaflet, courierLocations]);
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
		className: "min-w-0",
		children: [
			/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
				ref: mapHost,
				"aria-label": "Interactive route map",
				className: "h-[360px] min-w-0 w-full overflow-hidden rounded-md sm:h-[480px]"
			}),
			mapFailed && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
				role: "alert",
				className: "mt-2 text-sm text-destructive",
				children: "Unable to load the route map."
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
				className: "mt-2 flex flex-wrap gap-4 text-xs text-muted-foreground",
				children: [
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
						className: "flex items-center gap-1.5",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "h-2.5 w-2.5 rounded-full bg-primary" }), "Depot"]
					}),
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
						className: "flex items-center gap-1.5",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "h-2.5 w-2.5 rounded-full bg-foreground" }), "Customer"]
					}),
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
						className: "flex items-center gap-1.5",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "h-2.5 w-2.5 border border-dashed border-hazard bg-hazard/20" }), "Hazard zone"]
					}),
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
						className: "flex items-center gap-1.5",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "h-0.5 w-4 bg-accent" }), "Optimized route"]
					}),
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
						className: "flex items-center gap-1.5",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { className: "h-2.5 w-2.5 rounded-full bg-sky-500" }), "Live courier"]
					})
				]
			})
		]
	});
}
//#endregion
export { LeafletRouteMap };
