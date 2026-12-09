// EEA (EU27 + IS, LI, NO) + GB + CH, plus territories Cloudflare reports
// under their own ISO codes: EU outermost regions GF GP MQ RE YT MF
// (TFEU Art. 349/355(1)), Åland AX, and GI JE GG IM (GDPR-equivalent laws).
// Issue #109 named 32 codes and also said "31". The unit test locks this
// full set. Do not drop a code to make an earlier count.

export const GA_MEASUREMENT_ID = "G-CV3FSD2MY4";

export const BLOCKED_COUNTRIES = new Set([
  "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
  "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
  "PL", "PT", "RO", "SK", "SI", "ES", "SE",
  "IS", "LI", "NO",
  "GB", "CH",
  "GF", "GP", "MQ", "RE", "YT", "MF",
  "AX",
  "GI", "JE", "GG", "IM",
]);

// Same official install previously emitted by layouts/partials/head.html.
// No config object: GA4 keeps the default page_view and reads campaign
// parameters from the page address. assets/js/app.js sends cws_click only
// when this snippet has defined window.gtag.
export const GA_SNIPPET = [
  "<!-- Google tag (gtag.js) -->",
  '<script async src="https://www.googletagmanager.com/gtag/js?id=G-CV3FSD2MY4"></script>',
  "<script>",
  "  window.dataLayer = window.dataLayer || [];",
  "  function gtag(){dataLayer.push(arguments);}",
  "  gtag('js', new Date());",
  "",
  "  gtag('config', 'G-CV3FSD2MY4');",
  "</script>",
].join("\n");

export const GA_LOADER_MARK = `googletagmanager.com/gtag/js?id=${GA_MEASUREMENT_ID}`;

function quotedConfigCall(quote) {
  return "gtag(" + quote + "config" + quote + ", " + quote + GA_MEASUREMENT_ID + quote + ")";
}

export function htmlHasOfficialGa(html) {
  if (typeof html !== "string" || html === "") return false;
  return html.includes(GA_LOADER_MARK)
    || html.includes(quotedConfigCall("'"))
    || html.includes(quotedConfigCall('"'));
}

export function officialLoaderTag() {
  return '<script async src="https://www.googletagmanager.com/gtag/js?id=' + GA_MEASUREMENT_ID + '"></script>';
}

export function officialConfigScript() {
  const configCall = quotedConfigCall("'");
  return [
    "<script>",
    "  window.dataLayer = window.dataLayer || [];",
    "  function gtag(){dataLayer.push(arguments);}",
    "  gtag('js', new Date());",
    "",
    "  " + configCall + ";",
    "</script>",
  ].join("\n");
}

export function officialComment() {
  return "<!-- Google tag (gtag.js) -->";
}

// Published HTML. Hugo drops the literal HTML comment, so the live page is
// the loader and the config script only. GA_SNIPPET still includes the comment
// for the template source and for a non-minified copy that kept it.
export function productionGaBlock() {
  return officialLoaderTag() + "\n" + officialConfigScript();
}

// Removes the exact Hugo template snippet from HTML that peekHtml already read.
// String removal, not HTMLRewriter: the runtime does not construct a class
// passed to HTMLRewriter.on, and element.remove() inside onEndTag throws.
export function stripOfficialGa(html) {
  if (typeof html !== "string" || html === "") return html;
  return html
    .split(GA_SNIPPET).join("")
    .split(officialComment()).join("")
    .split(officialLoaderTag()).join("")
    .split(officialConfigScript()).join("");
}

export function normalizeCountry(country) {
  if (typeof country !== "string") return "";
  return country.trim().toUpperCase();
}

export function gpcOptOut(headerValue) {
  if (headerValue == null) return false;
  return String(headerValue)
    .split(",")
    .some((part) => part.trim() === "1");
}

// Fail closed: missing, empty, unknown, XX, T1, a blocked country, a
// non-alpha-2 value, or Sec-GPC: 1 all skip GA.
export function shouldInjectGa({ country, gpcHeader } = {}) {
  if (gpcOptOut(gpcHeader)) return false;
  const code = normalizeCountry(country);
  if (!code || code === "XX" || code === "T1") return false;
  if (!/^[A-Z]{2}$/.test(code)) return false;
  if (BLOCKED_COUNTRIES.has(code)) return false;
  return true;
}

// A rewritten page differs by country and Sec-GPC, which no Vary header can
// express, while the origin sends `public, s-maxage=86400` and a strong ETag
// for the unmodified file. Without this, a shared cache outside Cloudflare
// could hand a GA page to a visitor in a blocked country, and a browser that
// kept a GA page could revalidate it with the origin ETag (304) after the
// visitor turned on GPC or moved. `private` keeps shared caches out,
// `no-cache` makes the browser ask again, and with no validators it gets a
// fresh decision every time (#120).
export const REWRITTEN_CACHE_CONTROL = "private, no-cache";

export function markRewrittenHeaders(headers) {
  headers.set("cache-control", REWRITTEN_CACHE_CONTROL);
  headers.delete("etag");
  headers.delete("last-modified");
  return headers;
}

export function isHtmlContentType(contentType) {
  if (contentType == null || contentType === "") return false;
  const media = String(contentType).split(";", 1)[0].trim().toLowerCase();
  return media === "text/html";
}

export function signalsFromRequest(request) {
  try {
    if (!request || typeof request !== "object") {
      return { country: "", gpcHeader: "1" };
    }
    const cf = request.cf;
    const country = cf && typeof cf === "object" ? cf.country : "";
    const headers = request.headers;
    if (!headers || typeof headers.get !== "function") {
      return { country: "", gpcHeader: "1" };
    }
    return { country, gpcHeader: headers.get("sec-gpc") };
  } catch {
    return { country: "", gpcHeader: "1" };
  }
}

// HTMLRewriter element.append on head inserts the snippet as the last child,
// immediately before the closing tag. Tests use this to materialize that
// placement. The Worker itself streams through HTMLRewriter.
export function insertBeforeHeadClose(html, snippet) {
  if (typeof html !== "string" || html === "") return html;
  const match = /<\/head\s*>/i.exec(html);
  if (!match) return html;
  return html.slice(0, match.index) + snippet + html.slice(match.index);
}
