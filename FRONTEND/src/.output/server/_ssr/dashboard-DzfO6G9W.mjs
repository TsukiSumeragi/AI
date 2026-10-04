import { i as __toESM } from "../_runtime.mjs";
import { u as require_react } from "../_libs/@floating-ui/react-dom+[...].mjs";
import { s as require_jsx_runtime } from "../_libs/@radix-ui/react-collection+[...].mjs";
import { c as routeColor, i as RouteMap, n as DEFAULT_DEPOT, o as parseCSV, r as DEFAULT_HAZARDS, s as parseGeoJSON, t as DEFAULT_CUSTOMERS } from "./ga-CDLg08wI.mjs";
import { i as getSession, n as Footer, o as logout, r as cn, t as Button } from "./auth-Bbo1Hj6X.mjs";
import { a as optimizeRoutes, c as updateShipmentStatus, n as getAdminLiveCouriers, r as getAdminShipments, t as SHIPMENT_STAGES } from "./api-kV327X53.mjs";
import { b as useNavigate } from "../_libs/@tanstack/react-router+[...].mjs";
import { _ as ChevronDown, a as Route, b as Bike, c as MapPin, f as Fuel, g as ChevronUp, i as Search, l as LogOut, m as Dna, n as Truck, o as Play, p as FileUp, r as ShieldAlert, v as Check, y as Car } from "../_libs/lucide-react.mjs";
import { t as Input } from "./input-B0GgTDa3.mjs";
import { a as CartesianGrid, c as Legend, i as Line, n as YAxis, o as ResponsiveContainer, r as XAxis, s as Tooltip, t as LineChart } from "../_libs/recharts+[...].mjs";
import { a as SelectItemIndicator, c as SelectPortal, d as SelectSeparator$1, f as SelectTrigger$1, i as SelectItem$1, l as SelectScrollDownButton$1, m as SelectViewport, n as SelectContent$1, o as SelectItemText, p as SelectValue$1, r as SelectIcon, s as SelectLabel$1, t as Select$1, u as SelectScrollUpButton$1 } from "../_libs/@radix-ui/react-select+[...].mjs";
import { i as SliderTrack, n as SliderRange, r as SliderThumb, t as Slider$1 } from "../_libs/radix-ui__react-slider.mjs";
import { a as Trigger, i as Root3, n as Portal, r as Provider, t as Content2 } from "../_libs/radix-ui__react-tooltip.mjs";
//#region node_modules/.nitro/vite/services/ssr/assets/dashboard-DzfO6G9W.js
var import_react = /* @__PURE__ */ __toESM(require_react());
var import_jsx_runtime = require_jsx_runtime();
var Slider = import_react.forwardRef(({ className, ...props }, ref) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Slider$1, {
	ref,
	className: cn("relative flex w-full touch-none select-none items-center", className),
	...props,
	children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(SliderTrack, {
		className: "relative h-1.5 w-full grow overflow-hidden rounded-full bg-primary/20",
		children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SliderRange, { className: "absolute h-full bg-primary" })
	}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SliderThumb, { className: "block h-4 w-4 rounded-full border border-primary/50 bg-background shadow transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50" })]
}));
Slider.displayName = Slider$1.displayName;
var Select = Select$1;
var SelectValue = SelectValue$1;
var SelectTrigger = import_react.forwardRef(({ className, children, ...props }, ref) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(SelectTrigger$1, {
	ref,
	className: cn("flex h-9 w-full items-center justify-between whitespace-nowrap rounded-md border border-input bg-transparent px-3 py-2 text-sm shadow-sm ring-offset-background cursor-pointer data-[placeholder]:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring disabled:cursor-not-allowed disabled:opacity-50 [&>span]:line-clamp-1", className),
	...props,
	children: [children, /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectIcon, {
		asChild: true,
		children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(ChevronDown, { className: "h-4 w-4 opacity-50" })
	})]
}));
SelectTrigger.displayName = SelectTrigger$1.displayName;
var SelectScrollUpButton = import_react.forwardRef(({ className, ...props }, ref) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectScrollUpButton$1, {
	ref,
	className: cn("flex cursor-default items-center justify-center py-1", className),
	...props,
	children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(ChevronUp, { className: "h-4 w-4" })
}));
SelectScrollUpButton.displayName = SelectScrollUpButton$1.displayName;
var SelectScrollDownButton = import_react.forwardRef(({ className, ...props }, ref) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectScrollDownButton$1, {
	ref,
	className: cn("flex cursor-default items-center justify-center py-1", className),
	...props,
	children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(ChevronDown, { className: "h-4 w-4" })
}));
SelectScrollDownButton.displayName = SelectScrollDownButton$1.displayName;
var SelectContent = import_react.forwardRef(({ className, children, position = "popper", ...props }, ref) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectPortal, { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(SelectContent$1, {
	ref,
	className: cn("relative z-50 max-h-(--radix-select-content-available-height) min-w-[8rem] overflow-y-auto overflow-x-hidden rounded-md border bg-popover text-popover-foreground shadow-md data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0 data-[state=closed]:zoom-out-95 data-[state=open]:zoom-in-95 data-[side=bottom]:slide-in-from-top-2 data-[side=left]:slide-in-from-right-2 data-[side=right]:slide-in-from-left-2 data-[side=top]:slide-in-from-bottom-2 origin-(--radix-select-content-transform-origin)", position === "popper" && "data-[side=bottom]:translate-y-1 data-[side=left]:-translate-x-1 data-[side=right]:translate-x-1 data-[side=top]:-translate-y-1", className),
	position,
	...props,
	children: [
		/* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectScrollUpButton, {}),
		/* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectViewport, {
			className: cn("p-1", position === "popper" && "h-[var(--radix-select-trigger-height)] w-full min-w-[var(--radix-select-trigger-width)]"),
			children
		}),
		/* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectScrollDownButton, {})
	]
}) }));
SelectContent.displayName = SelectContent$1.displayName;
var SelectLabel = import_react.forwardRef(({ className, ...props }, ref) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectLabel$1, {
	ref,
	className: cn("px-2 py-1.5 text-sm font-semibold", className),
	...props
}));
SelectLabel.displayName = SelectLabel$1.displayName;
var SelectItem = import_react.forwardRef(({ className, children, ...props }, ref) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(SelectItem$1, {
	ref,
	className: cn("relative flex w-full cursor-default select-none items-center rounded-sm py-1.5 pl-2 pr-8 text-sm outline-none focus:bg-accent focus:text-accent-foreground data-[disabled]:pointer-events-none data-[disabled]:opacity-50", className),
	...props,
	children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
		className: "absolute right-2 flex h-3.5 w-3.5 items-center justify-center",
		children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectItemIndicator, { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Check, { className: "h-4 w-4" }) })
	}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectItemText, { children })]
}));
SelectItem.displayName = SelectItem$1.displayName;
var SelectSeparator = import_react.forwardRef(({ className, ...props }, ref) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectSeparator$1, {
	ref,
	className: cn("-mx-1 my-1 h-px bg-muted", className),
	...props
}));
SelectSeparator.displayName = SelectSeparator$1.displayName;
var TooltipProvider = Provider;
var Tooltip$1 = Root3;
var TooltipTrigger = Trigger;
var TooltipContent = import_react.forwardRef(({ className, sideOffset = 4, ...props }, ref) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Portal, { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Content2, {
	ref,
	sideOffset,
	className: cn("z-50 overflow-hidden rounded-md bg-primary px-3 py-1.5 text-xs text-primary-foreground animate-in fade-in-0 zoom-in-95 data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=closed]:zoom-out-95 data-[side=bottom]:slide-in-from-top-2 data-[side=left]:slide-in-from-right-2 data-[side=right]:slide-in-from-left-2 data-[side=top]:slide-in-from-bottom-2 origin-(--radix-tooltip-content-transform-origin)", className),
	...props
}) }));
TooltipContent.displayName = Content2.displayName;
var ICONS = {
	Motor: Bike,
	"Mobil Van": Car,
	"Truk Kargo": Truck
};
function Dashboard() {
	const nav = useNavigate();
	const [user, setUser] = (0, import_react.useState)(null);
	(0, import_react.useEffect)(() => {
		const session = getSession();
		if (!session) nav({
			to: "/",
			replace: true
		});
		else if (session.role === "courier") nav({
			to: "/courier",
			replace: true
		});
		else setUser(session.user);
	}, [nav]);
	(0, import_react.useEffect)(() => {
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
					logout().finally(() => nav({
						to: "/",
						replace: true
					}));
					return;
				}
				setCourierLocations([]);
			}
		};
		refreshTracking();
		const interval = window.setInterval(() => void refreshTracking(), 5e3);
		return () => {
			active = false;
			window.clearInterval(interval);
		};
	}, [user]);
	const [customers, setCustomers] = (0, import_react.useState)(DEFAULT_CUSTOMERS);
	const [hazards, setHazards] = (0, import_react.useState)(DEFAULT_HAZARDS);
	const [fleet, setFleet] = (0, import_react.useState)({
		Motor: {
			count: 4,
			capacity: 60
		},
		"Mobil Van": {
			count: 2,
			capacity: 300
		},
		"Truk Kargo": {
			count: 1,
			capacity: 600
		}
	});
	const [params, setParams] = (0, import_react.useState)({
		popSize: 60,
		generations: 200,
		mutationRate: .3
	});
	const [running, setRunning] = (0, import_react.useState)(false);
	const [history, setHistory] = (0, import_react.useState)([]);
	const [solution, setSolution] = (0, import_react.useState)(null);
	const [msg, setMsg] = (0, import_react.useState)("");
	const [shipments, setShipments] = (0, import_react.useState)([]);
	const [courierLocations, setCourierLocations] = (0, import_react.useState)([]);
	const csvRef = (0, import_react.useRef)(null), geoRef = (0, import_react.useRef)(null);
	const totalDemand = customers.reduce((a, c) => a + c.demand, 0);
	const totalCap = Object.keys(fleet).reduce((a, t) => a + fleet[t].count * fleet[t].capacity, 0);
	const readFile = (f, fn) => f.text().then((t) => {
		try {
			fn(t);
		} catch (e) {
			setMsg(`Error: ${e.message}`);
		}
	});
	const run = async () => {
		setRunning(true);
		setHistory([]);
		setSolution(null);
		setMsg("");
		try {
			const sol = await optimizeRoutes({
				customers,
				depot: DEFAULT_DEPOT,
				fleet,
				hazards,
				params
			});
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
		logout().catch(() => void 0).then(() => nav({
			to: "/",
			replace: true
		}));
	};
	const setShipmentStage = async (customerId, status) => {
		try {
			const updated = await updateShipmentStatus(customerId, status);
			setShipments((current) => current.map((shipment) => shipment.id === customerId ? updated : shipment));
		} catch (error) {
			setMsg(`Shipment update failed: ${error instanceof Error ? error.message : "Backend unavailable."}`);
		}
	};
	if (!user) return null;
	return /* @__PURE__ */ (0, import_jsx_runtime.jsx)(TooltipProvider, { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
		className: "flex min-h-screen flex-col",
		children: [
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("header", {
				className: "sticky top-0 z-20 flex items-center justify-between border-b border-border bg-background/90 px-6 py-3 backdrop-blur",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
					className: "flex items-center gap-2",
					children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Dna, { className: "h-5 w-5 text-primary" }),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
							className: "font-bold",
							children: "LogisAI"
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
							className: "hidden text-sm text-muted-foreground sm:inline",
							children: "· Genetic Algorithm Courier Route Optimization"
						})
					]
				}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
					className: "flex items-center gap-3 text-sm",
					children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
						className: "font-mono text-muted-foreground",
						children: user
					}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Button, {
						size: "sm",
						variant: "outline",
						onClick: signOut,
						children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(LogOut, { className: "h-4 w-4" }), "Sign out"]
					})]
				})]
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("main", {
				className: "mx-auto grid w-full max-w-[1500px] flex-1 gap-5 p-5 lg:grid-cols-[360px_1fr]",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("aside", {
					className: "space-y-5",
					children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
							className: "panel p-4",
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("h3", {
									className: "mb-3 flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(FileUp, { className: "h-4 w-4" }), "Datasets"]
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
									ref: csvRef,
									type: "file",
									accept: ".csv",
									hidden: true,
									onChange: (e) => e.target.files?.[0] && readFile(e.target.files[0], (t) => {
										const c = parseCSV(t);
										setCustomers(c);
										setSolution(null);
										setMsg(`Loaded ${c.length} customers.`);
									})
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("input", {
									ref: geoRef,
									type: "file",
									accept: ".geojson,.json",
									hidden: true,
									onChange: (e) => e.target.files?.[0] && readFile(e.target.files[0], (t) => {
										const h = parseGeoJSON(t);
										setHazards(h);
										setSolution(null);
										setMsg(`Loaded ${h.length} hazard zones.`);
									})
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
									className: "grid gap-2",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Tooltip$1, { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(TooltipTrigger, {
										asChild: true,
										children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Button, {
											variant: "secondary",
											className: "justify-start",
											onClick: () => csvRef.current?.click(),
											children: [
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)(MapPin, { className: "h-4 w-4" }),
												"Upload customers CSV ",
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
													className: "ml-auto font-mono text-xs",
													children: customers.length
												})
											]
										})
									}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)(TooltipContent, { children: "Columns: name, lat, lng, demand (kg)" })] }), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Tooltip$1, { children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(TooltipTrigger, {
										asChild: true,
										children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Button, {
											variant: "secondary",
											className: "justify-start",
											onClick: () => geoRef.current?.click(),
											children: [
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)(ShieldAlert, { className: "h-4 w-4" }),
												"Upload hazard GeoJSON ",
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
													className: "ml-auto font-mono text-xs",
													children: hazards.length
												})
											]
										})
									}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)(TooltipContent, { children: "FeatureCollection of Polygon / MultiPolygon" })] })]
								}),
								msg && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
									className: "mt-2 text-xs text-accent",
									children: msg
								})
							]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
							className: "panel space-y-4 p-4",
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("h3", {
									className: "flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Truck, { className: "h-4 w-4" }), "Heterogeneous fleet"]
								}),
								Object.keys(fleet).map((t) => {
									const I = ICONS[t];
									return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
										className: "space-y-2 rounded-md bg-secondary p-3",
										children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
											className: "flex items-center gap-2 text-sm font-medium",
											children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(I, { className: "h-4 w-4 text-primary" }), t]
										}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
											className: "grid grid-cols-2 gap-2",
											children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("label", {
												className: "text-xs text-muted-foreground",
												children: ["Units", /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Input, {
													type: "number",
													min: 0,
													max: 20,
													value: fleet[t].count,
													onChange: (e) => setFleet({
														...fleet,
														[t]: {
															...fleet[t],
															count: Math.max(0, +e.target.value)
														}
													})
												})]
											}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("label", {
												className: "text-xs text-muted-foreground",
												children: ["Capacity (kg)", /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Input, {
													type: "number",
													min: 1,
													value: fleet[t].capacity,
													onChange: (e) => setFleet({
														...fleet,
														[t]: {
															...fleet[t],
															capacity: Math.max(1, +e.target.value)
														}
													})
												})]
											})]
										})]
									}, t);
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
									className: "flex justify-between font-mono text-xs",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
										className: "text-muted-foreground",
										children: "Demand / Capacity"
									}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
										className: totalDemand > totalCap ? "text-destructive" : "text-success",
										children: [
											totalDemand,
											" / ",
											totalCap,
											" kg"
										]
									})]
								})
							]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
							className: "panel space-y-4 p-4",
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("h3", {
									className: "flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-muted-foreground",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Dna, { className: "h-4 w-4" }), "GA parameters"]
								}),
								[
									[
										"popSize",
										"Population",
										20,
										200,
										10
									],
									[
										"generations",
										"Generations",
										50,
										1e3,
										50
									],
									[
										"mutationRate",
										"Mutation rate",
										.05,
										.9,
										.05
									]
								].map(([k, l, mi, ma, st]) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
									className: "space-y-2",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
										className: "flex justify-between text-xs",
										children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", { children: l }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
											className: "font-mono text-primary",
											children: params[k]
										})]
									}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Slider, {
										min: mi,
										max: ma,
										step: st,
										value: [params[k]],
										onValueChange: ([v]) => setParams({
											...params,
											[k]: +(v ?? 0).toFixed(2)
										}),
										disabled: running
									})]
								}, k)),
								/* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Button, {
									className: "w-full",
									onClick: run,
									disabled: running || !customers.length,
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Play, { className: "h-4 w-4" }), running ? "Optimizing..." : "Run optimization"]
								})
							]
						})
					]
				}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
					className: "min-w-0 space-y-5",
					children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "grid grid-cols-2 gap-3 md:grid-cols-5",
							children: [
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Kpi, {
									icon: Route,
									label: "Total distance",
									value: solution ? `${solution.distance.toFixed(1)} km` : "—"
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Kpi, {
									icon: Fuel,
									label: "Fuel (LFCM)",
									value: solution ? `${solution.fuel.toFixed(1)} L` : "—"
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Kpi, {
									icon: Fuel,
									label: "Operational cost",
									value: solution ? `Rp ${solution.cost.toLocaleString("id-ID", { maximumFractionDigits: 0 })}` : "—"
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Kpi, {
									icon: Truck,
									label: "Vehicles used",
									value: solution ? `${solution.routes.length}` : "—"
								}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Kpi, {
									icon: ShieldAlert,
									label: "Hazard crossings",
									value: solution ? `${solution.routes.reduce((a, r) => a + r.hazardHits, 0)}` : "—"
								})
							]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
							className: "grid gap-5 xl:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
								className: "panel min-w-0 p-4",
								children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h3", {
									className: "mb-3 text-sm font-semibold",
									children: "Route map"
								}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)(RouteMap, {
									depot: DEFAULT_DEPOT,
									customers,
									hazards,
									solution,
									courierLocations
								})]
							}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
								className: "panel min-w-0 p-4",
								children: [
									/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h3", {
										className: "mb-3 text-sm font-semibold",
										children: "Fitness convergence"
									}),
									/* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
										className: "h-[320px]",
										children: history.length ? /* @__PURE__ */ (0, import_jsx_runtime.jsx)(ResponsiveContainer, { children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(LineChart, {
											data: history,
											children: [
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)(CartesianGrid, { stroke: "var(--grid)" }),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)(XAxis, {
													dataKey: "gen",
													stroke: "var(--muted-foreground)",
													fontSize: 11
												}),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)(YAxis, {
													stroke: "var(--muted-foreground)",
													fontSize: 11,
													domain: ["auto", "auto"]
												}),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Tooltip, { contentStyle: {
													background: "var(--popover)",
													border: "1px solid var(--border)",
													borderRadius: 6
												} }),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Legend, {}),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Line, {
													dataKey: "best",
													name: "Best fitness",
													stroke: "var(--route-1)",
													dot: false,
													strokeWidth: 2,
													isAnimationActive: false
												}),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Line, {
													dataKey: "avg",
													name: "Avg fitness",
													stroke: "var(--route-2)",
													dot: false,
													isAnimationActive: false
												})
											]
										}) }) : /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
											className: "flex h-full items-center justify-center text-sm text-muted-foreground",
											children: "Run the optimizer to see convergence."
										})
									}),
									/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
										className: "mt-2 text-xs text-muted-foreground",
										children: "Fitness = distance + 5 × fuel + 25 × hazard crossings (+ penalty for unassigned)."
									})
								]
							})]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
							className: "panel p-4",
							"aria-label": "Live courier GPS",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
								className: "mb-3 flex items-center justify-between gap-3",
								children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h3", {
									className: "text-sm font-semibold",
									children: "Live courier GPS"
								}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
									className: "font-mono text-xs text-muted-foreground",
									children: [courierLocations.length, " active"]
								})]
							}), courierLocations.length ? /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
								className: "overflow-x-auto",
								children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("table", {
									className: "w-full text-sm",
									children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("thead", {
										className: "text-left text-xs uppercase text-muted-foreground",
										children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", {
											className: "border-b border-border",
											children: [
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
													className: "py-2 pr-3",
													children: "Courier"
												}),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
													className: "pr-3",
													children: "Vehicle"
												}),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
													className: "pr-3",
													children: "Coordinates"
												}),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
													className: "pr-3 text-right",
													children: "Speed"
												}),
												/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
													className: "text-right",
													children: "Last update"
												})
											]
										})
									}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("tbody", { children: courierLocations.map((location) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", {
										className: "border-b border-border/50",
										children: [
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
												className: "py-2 pr-3 font-medium",
												children: location.courier
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
												className: "pr-3",
												children: location.vehicle
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", {
												className: "pr-3 font-mono text-xs",
												children: [
													location.lat.toFixed(5),
													", ",
													location.lng.toFixed(5),
													" ±",
													Math.round(location.accuracy ?? 0),
													" m"
												]
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
												className: "pr-3 text-right",
												children: location.speed == null ? "—" : `${(location.speed * 3.6).toFixed(1)} km/h`
											}),
											/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
												className: "text-right text-xs text-muted-foreground",
												children: new Date(location.updatedAt).toLocaleTimeString()
											})
										]
									}, location.courier)) })]
								})
							}) : /* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
								className: "text-sm text-muted-foreground",
								children: "No couriers are sharing a live position."
							})]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Schedule, { solution }),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)(ShipmentLifecycle, {
							shipments,
							onStatusChange: setShipmentStage
						})
					]
				})]
			}),
			/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Footer, {})
		]
	}) });
}
function ShipmentLifecycle({ shipments, onStatusChange }) {
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
		className: "panel p-4",
		children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
			className: "mb-3 flex items-center justify-between gap-3",
			children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h3", {
				className: "text-sm font-semibold",
				children: "Shipment lifecycle"
			}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
				className: "font-mono text-xs text-muted-foreground",
				children: [shipments.length, " shipments"]
			})]
		}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
			className: "overflow-x-auto",
			children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("table", {
				className: "w-full min-w-[980px] text-sm",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("thead", {
					className: "text-left text-xs uppercase text-muted-foreground",
					children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", {
						className: "border-b border-border",
						children: [
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "py-2 pr-3",
								children: "Shipment"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "pr-3",
								children: "Courier / vehicle"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "pr-3",
								children: "Stage"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "pr-3",
								children: "Created at"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "pr-3",
								children: "Started at"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "pr-3",
								children: "Delivered at"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", { children: "Last status update" })
						]
					})
				}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tbody", { children: [shipments.map((shipment) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", {
					className: "border-b border-border/50 align-top",
					children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", {
							className: "py-2 pr-3",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
								className: "font-medium",
								children: shipment.name
							}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
								className: "ml-2 font-mono text-xs text-muted-foreground",
								children: [shipment.demand, " kg"]
							})]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", {
							className: "pr-3 text-xs",
							children: [
								shipment.assignedCourier ?? "Unassigned",
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("br", {}),
								/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
									className: "text-muted-foreground",
									children: shipment.vehicle ?? "—"
								})
							]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
							className: "pr-3",
							children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("select", {
								"aria-label": `Stage for ${shipment.name}`,
								className: "h-9 rounded-md border border-input bg-background px-2 text-xs",
								value: shipment.status,
								onChange: (event) => onStatusChange(shipment.id, event.target.value),
								children: SHIPMENT_STAGES.map((stage) => /* @__PURE__ */ (0, import_jsx_runtime.jsx)("option", {
									value: stage,
									children: stage
								}, stage))
							})
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
							className: "pr-3 text-xs text-muted-foreground",
							children: new Date(shipment.createdAt).toLocaleString()
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
							className: "pr-3 text-xs text-muted-foreground",
							children: shipment.startedAt ? new Date(shipment.startedAt).toLocaleString() : "—"
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
							className: "pr-3 text-xs text-muted-foreground",
							children: shipment.deliveredAt ? new Date(shipment.deliveredAt).toLocaleString() : "—"
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
							className: "text-xs text-muted-foreground",
							children: new Date(shipment.updatedAt).toLocaleString()
						})
					]
				}, shipment.id)), !shipments.length && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("tr", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
					colSpan: 7,
					className: "py-6 text-center text-sm text-muted-foreground",
					children: "Run optimization to create and track shipments."
				}) })] })]
			})
		})]
	});
}
function Kpi({ icon: I, label, value }) {
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
		className: "panel p-4",
		children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
			className: "flex items-center gap-2 text-xs text-muted-foreground",
			children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(I, { className: "h-4 w-4 text-accent" }), label]
		}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
			className: "mt-1 font-mono text-2xl font-semibold",
			children: value
		})]
	});
}
function Schedule({ solution }) {
	const [q, setQ] = (0, import_react.useState)("");
	const [type, setType] = (0, import_react.useState)("all");
	const rows = (0, import_react.useMemo)(() => (solution?.routes ?? []).map((r, i) => ({
		r,
		i
	})).filter(({ r }) => (type === "all" || r.type === type) && (r.vehicle.toLowerCase().includes(q.toLowerCase()) || r.stops.some((s) => s.name.toLowerCase().includes(q.toLowerCase())))), [
		solution,
		q,
		type
	]);
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("section", {
		className: "panel p-4",
		children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
			className: "mb-3 flex flex-wrap items-center justify-between gap-3",
			children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("h3", {
				className: "text-sm font-semibold",
				children: "Delivery schedule"
			}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
				className: "flex gap-2",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("div", {
					className: "relative",
					children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(Search, { className: "absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)(Input, {
						placeholder: "Search vehicle or customer",
						className: "w-56 pl-8",
						value: q,
						onChange: (e) => setQ(e.target.value)
					})]
				}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(Select, {
					value: type,
					onValueChange: setType,
					children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectTrigger, {
						className: "w-36",
						children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectValue, {})
					}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)(SelectContent, { children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectItem, {
							value: "all",
							children: "All vehicles"
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectItem, {
							value: "Motor",
							children: "Motor"
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectItem, {
							value: "Mobil Van",
							children: "Mobil Van"
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)(SelectItem, {
							value: "Truk Kargo",
							children: "Truk Kargo"
						})
					] })]
				})]
			})]
		}), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("div", {
			className: "overflow-x-auto",
			children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("table", {
				className: "w-full text-sm",
				children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("thead", {
					className: "text-left text-xs uppercase text-muted-foreground",
					children: /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", {
						className: "border-b border-border",
						children: [
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "py-2 pr-3",
								children: "Vehicle"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "pr-3",
								children: "Sequence"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "pr-3 text-right",
								children: "Distance"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "pr-3 text-right",
								children: "Load"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "pr-3 text-right",
								children: "Fuel"
							}),
							/* @__PURE__ */ (0, import_jsx_runtime.jsx)("th", {
								className: "text-right",
								children: "Hazards"
							})
						]
					})
				}), /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tbody", { children: [rows.map(({ r, i }) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("tr", {
					className: "border-b border-border/50 align-top transition-colors hover:bg-secondary/50",
					children: [
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", {
							className: "py-2 pr-3 whitespace-nowrap",
							children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("span", {
								className: "mr-2 inline-block h-2.5 w-2.5 rounded-full",
								style: { background: routeColor(i) }
							}), r.vehicle]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", {
							className: "pr-3 text-xs text-muted-foreground",
							children: [
								"Depot → ",
								r.stops.map((s, k) => /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", { children: [
									/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("span", {
										className: "font-mono text-primary",
										children: [k + 1, "."]
									}),
									" ",
									s.name,
									" → "
								] }, s.id)),
								"Depot"
							]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", {
							className: "pr-3 text-right font-mono",
							children: [r.distance.toFixed(1), " km"]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", {
							className: "pr-3 text-right font-mono",
							children: [
								r.load,
								"/",
								r.capacity,
								" kg"
							]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsxs)("td", {
							className: "pr-3 text-right font-mono",
							children: [r.fuel.toFixed(2), " L"]
						}),
						/* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
							className: `text-right font-mono ${r.hazardHits ? "text-destructive" : "text-success"}`,
							children: r.hazardHits
						})
					]
				}, r.vehicle)), !rows.length && /* @__PURE__ */ (0, import_jsx_runtime.jsx)("tr", { children: /* @__PURE__ */ (0, import_jsx_runtime.jsx)("td", {
					colSpan: 6,
					className: "py-8 text-center text-muted-foreground",
					children: solution ? "No matching routes." : "No schedule yet — run the optimizer."
				}) })] })]
			})
		})]
	});
}
//#endregion
export { Dashboard as component };
