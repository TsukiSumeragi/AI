import { i as __toESM } from "../_runtime.mjs";
import { u as require_react } from "../_libs/@floating-ui/react-dom+[...].mjs";
import { r as Slot, s as require_jsx_runtime } from "../_libs/@radix-ui/react-collection+[...].mjs";
import { n as clsx, t as cva } from "../_libs/class-variance-authority+clsx.mjs";
import { t as twMerge } from "../_libs/tailwind-merge.mjs";
//#region node_modules/.nitro/vite/services/ssr/assets/auth-Bbo1Hj6X.js
var import_react = /* @__PURE__ */ __toESM(require_react());
var import_jsx_runtime = require_jsx_runtime();
function cn(...inputs) {
	return twMerge(clsx(inputs));
}
var buttonVariants = cva("inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md text-sm font-medium cursor-pointer transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50 disabled:cursor-not-allowed [&_svg]:pointer-events-none [&_svg]:size-4 [&_svg]:shrink-0", {
	variants: {
		variant: {
			default: "bg-primary text-primary-foreground shadow hover:bg-primary/90",
			destructive: "bg-destructive text-destructive-foreground shadow-sm hover:bg-destructive/90",
			outline: "border border-input bg-background shadow-sm hover:bg-accent hover:text-accent-foreground",
			secondary: "bg-secondary text-secondary-foreground shadow-sm hover:bg-secondary/80",
			ghost: "hover:bg-accent hover:text-accent-foreground",
			link: "text-primary underline-offset-4 hover:underline"
		},
		size: {
			default: "h-9 px-4 py-2",
			sm: "h-8 rounded-md px-3 text-xs",
			lg: "h-10 rounded-md px-8",
			icon: "h-9 w-9"
		}
	},
	defaultVariants: {
		variant: "default",
		size: "default"
	}
});
var Button = import_react.forwardRef(({ className, variant, size, asChild = false, ...props }, ref) => {
	return /* @__PURE__ */ (0, import_jsx_runtime.jsx)(asChild ? Slot : "button", {
		className: cn(buttonVariants({
			variant,
			size,
			className
		})),
		ref,
		...props
	});
});
Button.displayName = "Button";
function Footer() {
	return /* @__PURE__ */ (0, import_jsx_runtime.jsxs)("footer", {
		className: "border-t border-border bg-card/60 px-6 py-5 text-center text-xs text-muted-foreground",
		children: [/* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", { children: "© 2026 LogisAI - Universitas Insan Pembangunan Indonesia (UNIPEM) | Software Engineering Program" }), /* @__PURE__ */ (0, import_jsx_runtime.jsx)("p", {
			className: "mt-1 font-mono text-foreground/80",
			children: "Development Team: Abdurahman | Azzahra | Ryan | Wardiyansyah"
		})]
	});
}
var KEY = "logisai_session";
async function login(username, password) {
	const response = await fetch("/api/auth/login", {
		method: "POST",
		headers: { "Content-Type": "application/json" },
		body: JSON.stringify({
			username,
			password
		})
	});
	if (response.status === 401) return null;
	if (!response.ok) throw new Error(`Login failed (${response.status}).`);
	const result = await response.json();
	const session = {
		user: result.username,
		role: result.role,
		token: result.access_token,
		expiresAt: Date.now() + result.expires_in * 1e3
	};
	sessionStorage.setItem(KEY, JSON.stringify(session));
	return session;
}
function getSession() {
	try {
		const session = JSON.parse(sessionStorage.getItem(KEY) ?? "null");
		if (!session || typeof session.user !== "string" || !session.token || session.role !== "admin" && session.role !== "courier" || !Number.isFinite(session.expiresAt) || session.expiresAt <= Date.now()) {
			sessionStorage.removeItem(KEY);
			return null;
		}
		return session;
	} catch {
		sessionStorage.removeItem(KEY);
		return null;
	}
}
async function logout() {
	const session = getSession();
	try {
		if (session) await fetch("/api/auth/logout", {
			method: "POST",
			headers: { Authorization: `Bearer ${session.token}` }
		});
	} finally {
		sessionStorage.removeItem(KEY);
	}
}
//#endregion
export { login as a, getSession as i, Footer as n, logout as o, cn as r, Button as t };
