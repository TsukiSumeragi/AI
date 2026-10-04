globalThis.__nitro_main__ = import.meta.url;
import { n as defineLazyEventHandler, r as HTTPError, t as H3Core } from "./_libs/h3+rou3+srvx.mjs";
import { t as HookableCore } from "./_libs/hookable.mjs";
import { r as FastResponse } from "./_libs/h3-v2+rou3+srvx.mjs";
//#region #nitro-vite-setup
function lazyService(loader) {
	let promise, mod;
	return { fetch(req) {
		if (mod) return mod.fetch(req);
		if (!promise) promise = loader().then((_mod) => mod = _mod.default || _mod);
		return promise.then((mod) => mod.fetch(req));
	} };
}
var services = { ["ssr"]: lazyService(() => import("./_ssr/ssr.mjs")) };
globalThis.__nitro_vite_envs__ = services;
//#endregion
//#region #nitro/virtual/public-assets-data
var public_assets_data_default = {
	"/assets/api-BCjQGjtV.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"623-w/elpVfZ1d+91Xmu1mOiAM2KaX0\"",
		"mtime": "2026-10-04T20:01:16.203Z",
		"size": 1571,
		"path": "../public/assets/api-BCjQGjtV.js"
	},
	"/assets/courier-D9IEN54i.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"2473-gPPojS512gaq6dYpD36miHnf2AE\"",
		"mtime": "2026-10-04T20:01:16.203Z",
		"size": 9331,
		"path": "../public/assets/courier-D9IEN54i.js"
	},
	"/assets/auth-D0Iszfeq.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"89a3-hSBdUD4xt5ANR6dLF86Pzla5MKg\"",
		"mtime": "2026-10-04T20:01:16.203Z",
		"size": 35235,
		"path": "../public/assets/auth-D0Iszfeq.js"
	},
	"/assets/dist-DO_dUOcU.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"71d-VaSTXJQxpae6PX2TT3p3pBe30No\"",
		"mtime": "2026-10-04T20:01:16.208Z",
		"size": 1821,
		"path": "../public/assets/dist-DO_dUOcU.js"
	},
	"/assets/ga-CU1qxerm.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"e19-0gCgJHdwn67eBCrEJ88RxLa8V+g\"",
		"mtime": "2026-10-04T20:01:16.209Z",
		"size": 3609,
		"path": "../public/assets/ga-CU1qxerm.js"
	},
	"/assets/jsx-runtime-BNakU3Ej.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"2033-47YAxgGkbm2ycQNrMAKOXRZi2a8\"",
		"mtime": "2026-10-04T20:01:16.211Z",
		"size": 8243,
		"path": "../public/assets/jsx-runtime-BNakU3Ej.js"
	},
	"/assets/LeafletRouteMap-LCa37oO_.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"1460-vILDEnNBFfNmiM00GKBo/c+UrUk\"",
		"mtime": "2026-10-04T20:01:16.202Z",
		"size": 5216,
		"path": "../public/assets/LeafletRouteMap-LCa37oO_.js"
	},
	"/assets/routes-C3OFqfR3.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"f39-ggoe0ZXJz9fE4MhUY4CwSU8RtGA\"",
		"mtime": "2026-10-04T20:01:16.220Z",
		"size": 3897,
		"path": "../public/assets/routes-C3OFqfR3.js"
	},
	"/assets/leaflet-src-KhVH0Xxi.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"24552-Ild8h9KnHhvS4dxYCSAeOwNHsRg\"",
		"mtime": "2026-10-04T20:01:16.212Z",
		"size": 148818,
		"path": "../public/assets/leaflet-src-KhVH0Xxi.js"
	},
	"/assets/dashboard-KaPiLle8.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"7a557-4EbWLsRBKc05wO0CFmW6opb0TaI\"",
		"mtime": "2026-10-04T20:01:16.206Z",
		"size": 501079,
		"path": "../public/assets/dashboard-KaPiLle8.js"
	},
	"/assets/rolldown-runtime-hePW80VL.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"2cc-fA8td6k29UVF6JoPfhOPkceTK1M\"",
		"mtime": "2026-10-04T20:01:16.213Z",
		"size": 716,
		"path": "../public/assets/rolldown-runtime-hePW80VL.js"
	},
	"/assets/index-CzlYC4rR.js": {
		"type": "text/javascript; charset=utf-8",
		"etag": "\"5856d-Suex8JudIQfyN5hjjSZqrfFR4nc\"",
		"mtime": "2026-10-04T20:01:16.201Z",
		"size": 361837,
		"path": "../public/assets/index-CzlYC4rR.js"
	},
	"/assets/styles-DdMwzRtk.css": {
		"type": "text/css; charset=utf-8",
		"etag": "\"12101-ErrXUc4BfYpCLQnIL17dYeMKoYs\"",
		"mtime": "2026-10-04T20:01:16.231Z",
		"size": 73985,
		"path": "../public/assets/styles-DdMwzRtk.css"
	}
};
//#endregion
//#region #nitro/virtual/public-assets
var publicAssetBases = {};
function isPublicAssetURL(id = "") {
	if (public_assets_data_default[id]) return true;
	for (const base in publicAssetBases) if (id.startsWith(base)) return true;
	return false;
}
//#endregion
//#region node_modules/nitro/dist/runtime/internal/route-rules.mjs
var headers = ((m) => function headersRouteRule(event) {
	for (const [key, value] of Object.entries(m.options || {})) event.res.headers.set(key, value);
});
//#endregion
//#region #nitro/virtual/routing
var findRouteRules = /* @__PURE__ */ (() => {
	const $0 = [{
		name: "headers",
		route: "/assets/**",
		handler: headers,
		options: { "cache-control": "public, max-age=31536000, immutable" }
	}];
	return (m, p) => {
		let r = [];
		if (p.charCodeAt(p.length - 1) === 47) p = p.slice(0, -1) || "/";
		let s = p.split("/");
		if (s.length > 1) {
			if (s[1] === "assets") r.unshift({
				data: $0,
				params: { "_": s.slice(2).join("/") }
			});
		}
		return r;
	};
})();
var _lazy_tmXaen = defineLazyEventHandler(() => import("./_chunks/renderer-template.mjs"));
var findRoute = /* @__PURE__ */ (() => {
	const data = {
		route: "/**",
		handler: _lazy_tmXaen
	};
	return ((_m, p) => {
		return {
			data,
			params: { "_": p.slice(1) }
		};
	});
})();
[].filter(Boolean);
//#endregion
//#region node_modules/nitro/dist/runtime/internal/error/prod.mjs
var errorHandler = (error, event) => {
	const res = defaultHandler(error, event);
	return new FastResponse(typeof res.body === "string" ? res.body : JSON.stringify(res.body, null, 2), res);
};
function defaultHandler(error, event) {
	const unhandled = error.unhandled ?? !HTTPError.isError(error);
	const { status = 500, statusText = "" } = unhandled ? {} : error;
	if (status === 404) {
		const url = event.url || new URL(event.req.url);
		const baseURL = "/";
		if (/^\/[^/]/.test(baseURL) && !url.pathname.startsWith(baseURL)) return {
			status: 302,
			headers: new Headers({ location: `${baseURL}${url.pathname.slice(1)}${url.search}` })
		};
	}
	const headers = new Headers(unhandled ? {} : error.headers);
	headers.set("content-type", "application/json; charset=utf-8");
	return {
		status,
		statusText,
		headers,
		body: {
			error: true,
			...unhandled ? {
				status,
				unhandled: true
			} : typeof error.toJSON === "function" ? error.toJSON() : {
				status,
				statusText,
				message: error.message
			}
		}
	};
}
//#endregion
//#region #nitro/virtual/error-handler
var errorHandlers = [errorHandler];
async function error_handler_default(error, event) {
	for (const handler of errorHandlers) try {
		const response = await handler(error, event, { defaultHandler });
		if (response) return response;
	} catch (error) {
		console.error(error);
	}
}
//#endregion
//#region #nitro/virtual/app
function createNitroApp() {
	const captureError = (error, errorCtx) => {
		if (errorCtx?.event) {
			const errors = errorCtx.event.req.context?.nitro?.errors;
			if (errors) errors.push({
				error,
				context: errorCtx
			});
		}
	};
	const h3App = createH3App({ onError(error, event) {
		return error_handler_default(error, event);
	} });
	let appHandler = (req) => {
		req.context ||= {};
		req.context.nitro = req.context.nitro || { errors: [] };
		return h3App.fetch(req);
	};
	return {
		fetch: appHandler,
		h3: h3App,
		hooks: void 0,
		captureError
	};
}
function createH3App(config) {
	const h3App = new H3Core(config);
	h3App["~findRoute"] = (event) => findRoute(event.req.method, event.url.pathname);
	h3App["~getMiddleware"] = (event, route) => {
		const pathname = event.url.pathname;
		const method = event.req.method;
		const middleware = [];
		const routeRules = getRouteRules(method, pathname);
		event.context.routeRules = routeRules?.routeRules;
		if (routeRules?.routeRuleMiddleware.length) middleware.push(...routeRules.routeRuleMiddleware);
		if (route?.data?.middleware?.length) middleware.push(...route.data.middleware);
		return middleware;
	};
	return h3App;
}
//#endregion
//#region node_modules/nitro/dist/runtime/internal/app.mjs
var APP_ID = "default";
function useNitroApp() {
	let instance = useNitroApp._instance;
	if (instance) return instance;
	instance = useNitroApp._instance = createNitroApp();
	globalThis.__nitro__ = globalThis.__nitro__ || {};
	globalThis.__nitro__[APP_ID] = instance;
	return instance;
}
function useNitroHooks() {
	const nitroApp = useNitroApp();
	const hooks = nitroApp.hooks;
	if (hooks) return hooks;
	return nitroApp.hooks = new HookableCore();
}
function getRouteRules(method, pathname) {
	const m = findRouteRules(method, pathname);
	if (!m?.length) return { routeRuleMiddleware: [] };
	const routeRules = {};
	for (const layer of m) for (const rule of layer.data) {
		const currentRule = routeRules[rule.name];
		if (currentRule) {
			if (rule.options === false) {
				delete routeRules[rule.name];
				continue;
			}
			if (typeof currentRule.options === "object" && typeof rule.options === "object") currentRule.options = {
				...currentRule.options,
				...rule.options
			};
			else currentRule.options = rule.options;
			currentRule.route = rule.route;
			currentRule.params = {
				...currentRule.params,
				...layer.params
			};
		} else if (rule.options !== false) routeRules[rule.name] = {
			...rule,
			params: layer.params
		};
	}
	const middleware = [];
	const orderedRules = Object.values(routeRules).sort((a, b) => (a.handler?.order || 0) - (b.handler?.order || 0));
	for (const rule of orderedRules) {
		if (rule.options === false || !rule.handler) continue;
		middleware.push(rule.handler(rule));
	}
	return {
		routeRules,
		routeRuleMiddleware: middleware
	};
}
//#endregion
//#region node_modules/nitro/dist/presets/cloudflare/runtime/_module-handler.mjs
function createHandler(hooks) {
	const nitroApp = useNitroApp();
	const nitroHooks = useNitroHooks();
	return {
		async fetch(request, env, context) {
			globalThis.__env__ = env;
			augmentReq(request, {
				env,
				context
			});
			const ctxExt = {};
			const url = new URL(request.url);
			if (hooks.fetch) {
				const res = await hooks.fetch(request, env, context, url, ctxExt);
				if (res) return res;
			}
			return await nitroApp.fetch(request);
		},
		scheduled(controller, env, context) {
			globalThis.__env__ = env;
			context.waitUntil(nitroHooks.callHook("cloudflare:scheduled", {
				controller,
				env,
				context
			}) || Promise.resolve());
		},
		email(message, env, context) {
			globalThis.__env__ = env;
			context.waitUntil(nitroHooks.callHook("cloudflare:email", {
				message,
				event: message,
				env,
				context
			}) || Promise.resolve());
		},
		queue(batch, env, context) {
			globalThis.__env__ = env;
			context.waitUntil(nitroHooks.callHook("cloudflare:queue", {
				batch,
				event: batch,
				env,
				context
			}) || Promise.resolve());
		},
		tail(traces, env, context) {
			globalThis.__env__ = env;
			context.waitUntil(nitroHooks.callHook("cloudflare:tail", {
				traces,
				env,
				context
			}) || Promise.resolve());
		},
		trace(traces, env, context) {
			globalThis.__env__ = env;
			context.waitUntil(nitroHooks.callHook("cloudflare:trace", {
				traces,
				env,
				context
			}) || Promise.resolve());
		}
	};
}
function augmentReq(cfReq, ctx) {
	const req = cfReq;
	req.ip = cfReq.headers.get("cf-connecting-ip") || void 0;
	req.runtime ??= { name: "cloudflare" };
	req.runtime.cloudflare = {
		...req.runtime.cloudflare,
		...ctx
	};
	req.waitUntil = ctx.context?.waitUntil.bind(ctx.context);
}
//#endregion
//#region node_modules/nitro/dist/presets/cloudflare/runtime/cloudflare-module.mjs
var cloudflare_module_default = createHandler({ fetch(cfRequest, env, context, url) {
	if (env.ASSETS && isPublicAssetURL(url.pathname)) return env.ASSETS.fetch(cfRequest);
} });
//#endregion
export { cloudflare_module_default as default };
