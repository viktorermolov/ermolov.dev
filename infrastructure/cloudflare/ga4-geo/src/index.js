import {
  GA_SNIPPET,
  gpcOptOut,
  htmlHasOfficialGa,
  isHtmlContentType,
  markRewrittenHeaders,
  shouldInjectGa,
  signalsFromRequest,
  stripOfficialGa,
} from "./decision.js";

export function appendGaSnippet(element) {
  element.append(GA_SNIPPET, { html: true });
}

function responseWithBody(origin, html) {
  const headers = markRewrittenHeaders(new Headers(origin.headers));
  headers.delete("content-length");
  return new Response(html, {
    status: origin.status || 200,
    headers,
  });
}

async function peekHtml(response) {
  if (typeof response.body === "string") return response.body;
  if (typeof response.clone === "function") {
    const copy = response.clone();
    if (copy && typeof copy.text === "function") return copy.text();
  }
  return null;
}

export function gaDecisionLine(request, ga, hadSnippet) {
  const signals = signalsFromRequest(request);
  const country = typeof signals.country === "string" ? signals.country.trim() : "";
  return {
    ga,
    country,
    gpc: gpcOptOut(signals.gpcHeader),
    had_snippet: hadSnippet === true,
  };
}

function logGaDecision(request, ga, hadSnippet) {
  console.log(JSON.stringify(gaDecisionLine(request, ga, hadSnippet)));
}

export async function injectGa(request, origin, Rewriter) {
  if (!origin || !origin.headers || typeof origin.headers.get !== "function") return origin;
  if (!isHtmlContentType(origin.headers.get("content-type"))) return origin;
  if (!origin.body) return origin;

  const html = await peekHtml(origin);
  const had = html != null && htmlHasOfficialGa(html);
  const inject = shouldInjectGa(signalsFromRequest(request));

  if (inject) {
    if (html == null) {
      logGaDecision(request, "none", false);
      return origin;
    }
    if (had) {
      logGaDecision(request, "keep", true);
      return origin;
    }
    if (typeof Rewriter !== "function") {
      logGaDecision(request, "none", false);
      return origin;
    }
    const rewritten = new Rewriter().on("head", { element: appendGaSnippet }).transform(origin.clone());
    markRewrittenHeaders(rewritten.headers);
    logGaDecision(request, "inject", false);
    return rewritten;
  }

  if (!had) {
    logGaDecision(request, "none", false);
    return origin;
  }
  const stripped = stripOfficialGa(html);
  if (stripped === html) {
    logGaDecision(request, "none", true);
    return origin;
  }
  logGaDecision(request, "strip", true);
  return responseWithBody(origin, stripped);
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
    return await injectGa(request, origin, Rewriter);
  } catch {
    console.error("ga4-geo: rewrite failed; serving the origin response unchanged");
    return origin;
  }
}

export default {
  async fetch(request, env, ctx) {
    return handleRequest(request, env, ctx);
  },
};
