import { i as __toESM } from "../_runtime.mjs";
import { u as require_react } from "../_libs/@floating-ui/react-dom+[...].mjs";
import { s as require_jsx_runtime } from "../_libs/@radix-ui/react-collection+[...].mjs";
import { i as getSession, n as Footer, o as logout, t as Button } from "./auth-Bbo1Hj6X.mjs";
import { c as updateShipmentStatus, i as getCourierTasks, o as startCourierRoute, s as updateCourierLocation, t as SHIPMENT_STAGES } from "./api-kV327X53.mjs";
import { b as useNavigate } from "../_libs/@tanstack/react-router+[...].mjs";
import { c as MapPin, d as LocateFixed, h as ClipboardList, l as LogOut, n as Truck, s as Package, v as Check } from "../_libs/lucide-react.mjs";
//#region node_modules/.nitro/vite/services/ssr/assets/courier-BUl86O0W.js
var import_react = /* @__PURE__ */ __toESM(require_react());
var import_jsx_runtime = require_jsx_runtime();
function CourierPage() {
	const nav = useNavigate();
	const [tasks, setTasks] = (0, import_react.useState)(null);
	const [error, setError] = (0, import_react.useState)("");
	const [loading, setLoading] = (0, import_react.useState)(true);
	const [updating, setUpdating] = (0, import_react.useState)(null);
	const [startingRoute, setStartingRoute] = (0, import_react.useState)(false);
	const [tracking, setTracking] = (0, import_react.useState)(false);
	const [currentLocation, setCurrentLocation] = (0, import_react.useState)(null);
	const [gpsRetry, setGpsRetry] = (0, import_react.useState)(0);
	const watchId = (0, import_react.useRef)(null);
	const lastLocationPost = (0, import_react.useRef)(0);
	(0, import_react.useEffect)(() => {
		const session = getSession();
		if (!session) {
			nav({
				to: "/",
				replace: true
			});
			return;
		}
		if (session.role === "admin") {
			nav({
				to: "/dashboard",
				replace: true
			});
			return;
		}
		getCourierTasks().then((loaded) => {
			setTasks(loaded);
			setCurrentLocation(loaded.currentLocation);
		}).catch((reason) => setError(reason instanceof Error ? reason.message : "Unable to load assigned tasks.")).finally(() => setLoading(false));
	}, [nav]);
	(0, import_react.useEffect)(() => {
		if (!tasks?.routeStartedAt) return;
		if (!navigator.geolocation) {
			setError("This browser does not support GPS location.");
			return;
		}
		setError("");
		const currentWatchId = navigator.geolocation.watchPosition((position) => {
			const { latitude: lat, longitude: lng } = position.coords;
			const localLocation = {
				courier: tasks.courier,
				vehicle: tasks.vehicle,
				lat,
				lng,
				accuracy: position.coords.accuracy,
				heading: position.coords.heading,
				speed: position.coords.speed,
				updatedAt: new Date(position.timestamp).toISOString(),
				history: currentLocation?.history ?? []
			};
			setCurrentLocation(localLocation);
			if (Date.now() - lastLocationPost.current < 3e3) return;
			lastLocationPost.current = Date.now();
			updateCourierLocation(position.coords).then((savedLocation) => {
				setCurrentLocation(savedLocation);
				setTasks((current) => current ? {
					...current,
					currentLocation: savedLocation
				} : current);
				setTracking(true);
			}).catch((reason) => setError(reason instanceof Error ? reason.message : "Unable to share your GPS location."));
		}, (reason) => {
			setTracking(false);
			if (reason.code === reason.PERMISSION_DENIED) setError("Location access is blocked. Allow location in your browser, then retry GPS.");
			else if (reason.code === reason.POSITION_UNAVAILABLE) setError("Your current GPS position is unavailable. Move to an area with a clear signal and retry.");
			else setError("GPS location timed out. Retry to continue sharing your position.");
		}, {
			enableHighAccuracy: true,
			maximumAge: 3e3,
			timeout: 15e3
		});
		watchId.current = currentWatchId;
		return () => {
			navigator.geolocation.clearWatch(currentWatchId);
			if (watchId.current === currentWatchId) watchId.current = null;
			setTracking(false);
		};
	}, [
		tasks?.routeStartedAt,
		tasks?.courier,
		tasks?.vehicle,
		gpsRetry
	]);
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
	const changeStatus = async (customerId, status) => {
		setUpdating(customerId);
		setError("");
		try {
			const updated = await updateShipmentStatus(customerId, status);
			setTasks((current) => current && {
				...current,
				stops: current.stops.map((stop) => stop.id === customerId ? {
					...stop,
					status: updated.status,
					delivered: updated.status === "Completed",
					createdAt: updated.createdAt,
					startedAt: updated.startedAt,
					deliveredAt: updated.deliveredAt,
					updatedAt: updated.updatedAt,
					history: updated.history
				} : stop)
			});
		} catch (reason) {
			setError(reason instanceof Error ? reason.message : "Unable to update delivery status.");
		} finally {
			setUpdating(null);
		}
	};
	const signOut = async () => {
		await logout().catch(() => void 0);
		nav({
			to: "/",
			replace: true
		});
	};
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
		className: "flex min-h-screen flex-col bg-background",
		children: [
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("header", {
				className: "sticky top-0 z-10 flex items-center justify-between border-b border-border bg-background/95 px-4 py-3 backdrop-blur sm:px-6",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
					className: "flex items-center gap-2 font-semibold",
					children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Truck, { className: "h-5 w-5 text-primary" }), "LogisAI Courier"]
				}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Button, {
					size: "sm",
					variant: "outline",
					onClick: () => void signOut(),
					"aria-label": "Sign out",
					children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(LogOut, { className: "h-4 w-4" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
						className: "hidden sm:inline",
						children: "Sign out"
					})]
				})]
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("main", {
				className: "mx-auto w-full max-w-2xl flex-1 space-y-4 px-4 py-5 sm:px-6",
				children: [
					/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
						className: "flex items-end justify-between gap-3",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
							className: "text-xs font-medium uppercase text-muted-foreground",
							children: "Today's route"
						}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("h1", {
							className: "mt-1 text-2xl font-semibold",
							children: "Delivery tasks"
						})] }), tasks && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "text-right",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("p", {
								className: "font-mono text-sm",
								children: [tasks.totalDistance.toFixed(1), " km"]
							}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
								className: "text-xs text-muted-foreground",
								children: tasks.vehicle
							})]
						})]
					}),
					tasks && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
						className: "panel flex flex-wrap items-center justify-between gap-3 p-4",
						"aria-label": "Live GPS tracking",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "flex min-w-0 items-center gap-3",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(LocateFixed, { className: `h-5 w-5 shrink-0 ${tracking ? "text-success" : "text-muted-foreground"}` }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
								className: "min-w-0",
								children: [
									/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
										className: "text-sm font-medium",
										children: tracking ? "GPS sharing live" : tasks.routeStartedAt ? "Route started · GPS paused" : "Location sharing is off"
									}),
									currentLocation && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("p", {
										className: "truncate font-mono text-xs text-muted-foreground",
										children: [
											currentLocation.lat.toFixed(5),
											", ",
											currentLocation.lng.toFixed(5),
											" · ±",
											Math.round(currentLocation.accuracy ?? 0),
											" m"
										]
									}),
									!currentLocation && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
										className: "text-xs text-muted-foreground",
										children: "Location is requested when you start your route."
									})
								]
							})]
						}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Button, {
							onClick: () => void startRoute(),
							disabled: startingRoute,
							className: "w-full sm:w-auto",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(LocateFixed, { className: "h-4 w-4" }), startingRoute ? "Starting route..." : tasks.routeStartedAt ? "Retry GPS" : "Start route & share location"]
						})]
					}),
					loading && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
						className: "py-12 text-center text-sm text-muted-foreground",
						children: "Loading your assigned route..."
					}),
					error && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
						role: "alert",
						className: "rounded-md border border-border bg-card p-4 text-sm text-muted-foreground",
						children: error
					}),
					!loading && !error && tasks && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(import_jsx_runtime.Fragment, { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
						className: "grid grid-cols-2 gap-3",
						"aria-label": "Route summary",
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "panel p-4",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
								className: "text-xs text-muted-foreground",
								children: "Vehicle"
							}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("p", {
								className: "mt-1 flex items-center gap-2 font-medium",
								children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Truck, { className: "h-4 w-4 text-primary" }), tasks.type]
							})]
						}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "panel p-4",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
								className: "text-xs text-muted-foreground",
								children: "Total package load"
							}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("p", {
								className: "mt-1 flex items-center gap-2 font-medium",
								children: [
									/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Package, { className: "h-4 w-4 text-accent" }),
									tasks.totalLoad,
									" kg"
								]
							})]
						})]
					}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("section", {
						className: "space-y-3",
						"aria-label": "Assigned stops",
						children: tasks.stops.map((stop) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("article", {
							className: `panel p-4 ${stop.delivered ? "opacity-70" : ""}`,
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
									className: "flex items-start gap-3",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
										className: "flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-secondary font-mono text-sm font-semibold",
										children: stop.sequence
									}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
										className: "min-w-0 flex-1",
										children: [
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h2", {
												className: "font-semibold",
												children: stop.name
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
												className: "mt-1 text-xs font-medium text-primary",
												children: stop.status
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("p", {
												className: "mt-1 flex items-center gap-1.5 text-sm text-muted-foreground",
												children: [
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Package, { className: "h-4 w-4" }),
													stop.demand,
													" kg"
												]
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("p", {
												className: "mt-1 flex items-center gap-1.5 text-xs text-muted-foreground",
												children: [
													/* @__PURE__ */ (0, import_jsx_runtime.jsx)(MapPin, { className: "h-3.5 w-3.5" }),
													stop.lat.toFixed(5),
													", ",
													stop.lng.toFixed(5),
													" · ",
													stop.legDistance.toFixed(1),
													" km leg"
												]
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
												className: "mt-2 grid grid-cols-1 gap-x-3 gap-y-1 text-xs text-muted-foreground sm:grid-cols-2",
												children: [
													/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: ["Created: ", new Date(stop.createdAt).toLocaleString()] }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: ["Started: ", stop.startedAt ? new Date(stop.startedAt).toLocaleString() : "—"] }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: ["Delivered: ", stop.deliveredAt ? new Date(stop.deliveredAt).toLocaleString() : "—"] }),
													/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: ["Updated: ", new Date(stop.updatedAt).toLocaleString()] })
												]
											})
										]
									})]
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("label", {
									className: "mt-4 block space-y-1 text-xs text-muted-foreground",
									children: ["Shipment stage", /* @__PURE__ */ (0, import_jsx_runtime.jsx)("select", {
										className: "h-10 w-full rounded-md border border-input bg-background px-3 text-sm text-foreground",
										value: stop.status,
										disabled: updating === stop.id,
										onChange: (event) => void changeStatus(stop.id, event.target.value),
										children: SHIPMENT_STAGES.map((stage) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", {
											value: stage,
											children: stage
										}, stage))
									})]
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Button, {
									className: "mt-3 w-full",
									variant: stop.delivered ? "secondary" : "default",
									disabled: !tasks.routeStartedAt || stop.delivered || updating === stop.id,
									onClick: () => void changeStatus(stop.id, "Completed"),
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Check, { className: "h-4 w-4" }), stop.delivered ? "Delivered" : updating === stop.id ? "Updating..." : "Mark as delivered"]
								})
							]
						}, stop.id))
					})] }),
					!loading && !error && !tasks && /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
						className: "panel p-6 text-center",
						children: [
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)(ClipboardList, { className: "mx-auto h-8 w-8 text-muted-foreground" }),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
								className: "mt-3 font-medium",
								children: "No route assigned"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
								className: "mt-1 text-sm text-muted-foreground",
								children: "Ask dispatch to run route optimization."
							})
						]
					})
				]
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Footer, {})
		]
	});
}
//#endregion
export { CourierPage as component };
