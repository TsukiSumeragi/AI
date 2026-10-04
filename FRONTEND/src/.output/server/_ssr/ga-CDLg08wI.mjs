import { i as __toESM } from "../_runtime.mjs";
import { u as require_react } from "../_libs/@floating-ui/react-dom+[...].mjs";
import { s as require_jsx_runtime } from "../_libs/@radix-ui/react-collection+[...].mjs";
//#region node_modules/.nitro/vite/services/ssr/assets/ga-CDLg08wI.js
var import_react = /* @__PURE__ */ __toESM(require_react());
var import_jsx_runtime = require_jsx_runtime();
var COLORS = [
	"var(--route-1)",
	"var(--route-2)",
	"var(--route-3)",
	"var(--route-4)",
	"var(--route-5)",
	"var(--route-6)"
];
var routeColor = (i) => COLORS[i % COLORS.length];
function RouteMap(props) {
	const [MapView, setMapView] = (0, import_react.useState)(null);
	const [loadFailed, setLoadFailed] = (0, import_react.useState)(false);
	(0, import_react.useEffect)(() => {
		let active = true;
		import("./LeafletRouteMap-2dxy0LOs.mjs").then(({ LeafletRouteMap }) => {
			if (active) setMapView(() => LeafletRouteMap);
		}).catch(() => {
			if (active) setLoadFailed(true);
		});
		return () => {
			active = false;
		};
	}, []);
	if (loadFailed) return /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
		className: "flex h-[360px] items-center justify-center rounded-md border border-border text-sm text-muted-foreground",
		children: "Unable to load the route map."
	});
	if (!MapView) return /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
		className: "flex h-[360px] items-center justify-center rounded-md border border-border text-sm text-muted-foreground",
		children: "Loading route map..."
	});
	return /* @__PURE__ */ (0, import_jsx_runtime.jsx)(MapView, { ...props });
}
function haversine(a, b) {
	const R = 6371, r = Math.PI / 180;
	const dLat = (b.lat - a.lat) * r, dLng = (b.lng - a.lng) * r;
	const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLng / 2) ** 2;
	return 2 * R * Math.asin(Math.sqrt(h));
}
function parseCSV(text) {
	const lines = text.trim().split(/\r?\n/);
	const head = lines[0].toLowerCase().split(/[,;]/).map((h) => h.trim());
	const ix = (k) => head.findIndex((h) => k.includes(h));
	const n = ix(["name", "nama"]), la = ix(["lat", "latitude"]), lo = ix([
		"lng",
		"lon",
		"long",
		"longitude"
	]), d = ix([
		"demand",
		"kg",
		"demand_kg",
		"berat"
	]);
	if (la < 0 || lo < 0) throw new Error("CSV needs lat and lng columns");
	return lines.slice(1).map((l, i) => {
		const c = l.split(/[,;]/);
		return {
			id: `C${i + 1}`,
			name: n >= 0 ? c[n].trim() : `Customer ${i + 1}`,
			lat: +c[la],
			lng: +c[lo],
			demand: d >= 0 ? +c[d] : 10
		};
	}).filter((c) => !isNaN(c.lat) && !isNaN(c.lng));
}
function parseGeoJSON(text) {
	const g = JSON.parse(text);
	const feats = g.type === "FeatureCollection" ? g.features : [g];
	const out = [];
	feats.forEach((f, i) => {
		const geom = f.geometry ?? f;
		const name = f.properties?.name ?? `Zone ${i + 1}`;
		if (geom.type === "Polygon") out.push({
			name,
			coords: geom.coordinates[0]
		});
		if (geom.type === "MultiPolygon") geom.coordinates.forEach((p) => out.push({
			name,
			coords: p[0]
		}));
	});
	return out;
}
var DEFAULT_DEPOT = {
	name: "Depot Jakarta Pusat",
	lat: -6.1754,
	lng: 106.8272
};
var DEFAULT_CUSTOMERS = [
	[
		"Toko Sinar Tangerang",
		-6.178,
		106.63,
		45
	],
	[
		"Gudang Bitung",
		-6.215,
		106.565,
		120
	],
	[
		"Cikupa Retail",
		-6.228,
		106.51,
		60
	],
	[
		"Serpong Mall",
		-6.24,
		106.666,
		35
	],
	[
		"BSD Office",
		-6.301,
		106.652,
		25
	],
	[
		"Kebayoran Shop",
		-6.244,
		106.8,
		15
	],
	[
		"Depok Market",
		-6.402,
		106.818,
		55
	],
	[
		"Bogor Kota",
		-6.595,
		106.806,
		80
	],
	[
		"Cibinong Hub",
		-6.481,
		106.854,
		70
	],
	[
		"Bekasi Barat",
		-6.234,
		106.99,
		40
	],
	[
		"Cikarang Industri",
		-6.307,
		107.152,
		150
	],
	[
		"Kelapa Gading",
		-6.159,
		106.905,
		20
	],
	[
		"Pluit Store",
		-6.117,
		106.79,
		18
	],
	[
		"Cengkareng Depot",
		-6.152,
		106.735,
		65
	],
	[
		"Bintaro Hub",
		-6.27,
		106.735,
		30
	],
	[
		"Ciputat Toko",
		-6.31,
		106.75,
		22
	],
	[
		"Cibubur Mart",
		-6.37,
		106.89,
		48
	],
	[
		"Pulogadung Warehouse",
		-6.19,
		106.905,
		95
	],
	[
		"Tanjung Priok Port",
		-6.104,
		106.88,
		110
	],
	[
		"Karawaci Shop",
		-6.205,
		106.605,
		28
	],
	[
		"Pondok Indah",
		-6.265,
		106.783,
		12
	],
	[
		"Cawang Office",
		-6.244,
		106.872,
		16
	],
	[
		"Tambun Retail",
		-6.26,
		107.06,
		38
	],
	[
		"Sawangan Toko",
		-6.4,
		106.75,
		26
	]
].map(([name, lat, lng, demand], i) => ({
	id: `C${i + 1}`,
	name,
	lat,
	lng,
	demand
}));
var DEFAULT_HAZARDS = [
	{
		name: "Bitung Industrial Bottleneck",
		coords: [
			[106.53, -6.19],
			[106.6, -6.19],
			[106.6, -6.245],
			[106.53, -6.245],
			[106.53, -6.19]
		]
	},
	{
		name: "Tomang Interchange Congestion",
		coords: [
			[106.77, -6.16],
			[106.81, -6.16],
			[106.81, -6.2],
			[106.77, -6.2],
			[106.77, -6.16]
		]
	},
	{
		name: "Cikarang Toll Gate",
		coords: [
			[107.08, -6.27],
			[107.13, -6.27],
			[107.13, -6.32],
			[107.08, -6.32],
			[107.08, -6.27]
		]
	}
];
//#endregion
export { haversine as a, routeColor as c, RouteMap as i, DEFAULT_DEPOT as n, parseCSV as o, DEFAULT_HAZARDS as r, parseGeoJSON as s, DEFAULT_CUSTOMERS as t };
