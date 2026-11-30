import {
  GA_SNIPPET,
  htmlHasOfficialGa,
  isHtmlContentType,
  isOfficialConfigScript,
  isOfficialLoaderSrc,
  shouldInjectGa,
  signalsFromRequest,
} from "./decision.js";

export function appendGaSnippet(element) {
  element.append(GA_SNIPPET, { html: true });
}

// One instance per <script>. HTMLRewriter constructs a class handler that way.
export class StripOfficialGaScript {
  constructor() {
    this.chunks = [];
    this.inline = false;
  }

  element(element) {
    const src = element.getAttribute("src");
    if (isOfficialLoaderSrc(src)) {
      element.remove();
      return;
    }
    if (src) return;
    this.inline = true;
    const chunks = this.chunks;
    element.onEndTag(() => {
      if (isOfficialConfigScript(chunks.join(""))) element.remove();
    });
  }

  text(text) {
    if (this.inline) this.chunks.push(text.text);
  }
}

export const stripOfficialGaHead = {
  comments(comment) {
    if (comment && typeof comment.text === "string" && comment.text.includes("Google tag (gtag.js)")) {
      comment.remove();
    }
  },
};

async function peekHtml(response) {
  if (typeof response.body === "string") return response.body;
  if (typeof response.clone === "function") {
    const copy = response.clone();
    if (copy && typeof copy.text === "function") return copy.text();
  }
  return null;
}

export async function injectGa(request, origin, Rewriter) {
  if (!origin || !origin.headers || typeof origin.headers.get !== "function") return origin;
  if (!isHtmlContentType(origin.headers.get("content-type"))) return origin;
  if (!origin.body) return origin;

  const html = await peekHtml(origin);
  const present = html == null ? null : htmlHasOfficialGa(html);
  const inject = shouldInjectGa(signalsFromRequest(request));

  if (inject) {
    if (present !== false) return origin;
    if (typeof Rewriter !== "function") return origin;
    return new Rewriter().on("head", { element: appendGaSnippet }).transform(origin.clone());
  }

  if (present === false) return origin;
  if (typeof Rewriter !== "function") return origin;
  return new Rewriter()
    .on("script", StripOfficialGaScript)
    .on("head", stripOfficialGaHead)
    .transform(origin.clone());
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
    console.error("ga4-geo: injection failed; serving origin without GA");
    return origin;
  }
}

export default {
  async fetch(request, env, ctx) {
    return handleRequest(request, env, ctx);
  },
};
