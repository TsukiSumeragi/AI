import { i as getSession } from "./auth-Bbo1Hj6X.mjs";
//#region node_modules/.nitro/vite/services/ssr/assets/api-kV327X53.js
var SHIPMENT_STAGES = [
	"Draft",
	"Confirmed",
	"Ready For Pickup",
	"Picked Up",
	"At Warehouse",
	"Delivery Routed",
	"Out For Delivery",
	"Completed"
];
async function apiRequest(path, init = {}) {
	const headers = new Headers(init.headers);
	const session = getSession();
	if (session) headers.set("Authorization", `Bearer ${session.token}`);
	if (init.body) headers.set("Content-Type", "application/json");
	const response = await fetch(path, {
		...init,
		headers
	});
	const result = await response.json().catch(() => null);
	if (!response.ok) {
		const message = typeof result?.detail === "string" ? result.detail : `Request failed (${response.status}).`;
		throw new Error(message);
	}
	return result;
}
function optimizeRoutes(request) {
	return apiRequest("/api/optimize", {
		method: "POST",
		body: JSON.stringify(request)
	});
}
function getCourierTasks() {
	return apiRequest("/api/courier/tasks");
}
function startCourierRoute() {
	return apiRequest("/api/courier/route/start", { method: "POST" });
}
function updateCourierLocation(location) {
	return apiRequest("/api/courier/location", {
		method: "POST",
		body: JSON.stringify({
			lat: location.latitude,
			lng: location.longitude,
			accuracy: location.accuracy,
			heading: location.heading,
			speed: location.speed
		})
	});
}
function getAdminShipments() {
	return apiRequest("/api/admin/shipments");
}
function getAdminLiveCouriers() {
	return apiRequest("/api/admin/live");
}
function updateShipmentStatus(customerId, status) {
	return apiRequest(`/api/shipments/${encodeURIComponent(customerId)}/status`, {
		method: "PATCH",
		body: JSON.stringify({ status })
	});
}
//#endregion
export { optimizeRoutes as a, updateShipmentStatus as c, getCourierTasks as i, getAdminLiveCouriers as n, startCourierRoute as o, getAdminShipments as r, updateCourierLocation as s, SHIPMENT_STAGES as t };
