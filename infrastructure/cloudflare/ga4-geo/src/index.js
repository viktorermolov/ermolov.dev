import {
  GA_SNIPPET,
  isHtmlContentType,
  shouldInjectGa,
  signalsFromRequest,
} from "./decision.js";

export function appendGaSnippet(element) {
  element.append(GA_SNIPPET, { html: true });
}

export function injectGa(request, origin, Rewriter) {
  if (!shouldInjectGa(signalsFromRequest(request))) return origin;
  if (!origin || !origin.headers || typeof origin.headers.get !== "function") return origin;
  if (!isHtmlContentType(origin.headers.get("content-type"))) return origin;
  if (!origin.body) return origin;
  if (typeof Rewriter !== "function") return origin;
  const copy = origin.clone();
  return new Rewriter().on("head", { element: appendGaSnippet }).transform(copy);
}

export async function handleRequest(request, env, ctx, deps) {
  const options = deps || {};
  const fetchImpl = options.fetch || fetch;
  const Rewriter = options.HTMLRewriter || globalThis.HTMLRewriter;
  if (ctx && typeof ctx.passThroughOnException === "function") {
    ctx.passThroughOnException();
  }
  const origin = await fetchImpl(request);
  try {
    return injectGa(request, origin, Rewriter);
  } catch {
    console.error("ga4-geo: injection failed; serving origin without GA");
    return origin;
  }
}

export default {
  async fetch(request, env, ctx) {
    return handleRequest(request, env, ctx);
  },
};
