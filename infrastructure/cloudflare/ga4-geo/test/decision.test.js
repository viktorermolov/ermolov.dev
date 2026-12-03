import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import {
  BLOCKED_COUNTRIES,
  GA_MEASUREMENT_ID,
  GA_SNIPPET,
  insertBeforeHeadClose,
  isHtmlContentType,
  productionGaBlock,
  shouldInjectGa,
  signalsFromRequest,
  stripOfficialGa,
} from "../src/decision.js";
import { appendGaSnippet, handleRequest, headersForRewritten } from "../src/index.js";

const NAMED_BLOCKED = (
  "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE " +
  "IS LI NO GB CH " +
  "GF GP MQ RE YT MF AX GI JE GG IM"
).split(" ");

const TERRITORY_BLOCKED = ["GF", "GP", "MQ", "RE", "YT", "MF", "AX", "GI", "JE", "GG", "IM"];

const PAGE = "<!doctype html><html><head><title>Home</title><meta charset=\"utf-8\"></head><body><p>Clipstay</p></body></html>";

function htmlResponse(body, contentType = "text/html; charset=utf-8", extraHeaders = {}) {
  const headers = new Headers();
  if (contentType != null) headers.set("content-type", contentType);
  for (const [name, value] of Object.entries(extraHeaders)) {
    headers.set(name, value);
  }
  return {
    status: 200,
    headers,
    body,
    clone() {
      return htmlResponse(body, contentType, extraHeaders);
    },
  };
}

function makeRequest(options = {}) {
  const hasCountry = Object.prototype.hasOwnProperty.call(options, "country");
  const extra = options.headers || {};
  return {
    method: "GET",
    url: options.url || "https://ermolov.dev/",
    cf: hasCountry ? { country: options.country } : undefined,
    headers: {
      get(name) {
        if (options.brokenHeaders) throw new Error("header read failed");
        const key = String(name).toLowerCase();
        if (key === "sec-gpc") {
          return options.gpc == null ? null : options.gpc;
        }
        if (Object.prototype.hasOwnProperty.call(extra, key)) return extra[key];
        return null;
      },
    },
  };
}

function recordingRewriter(log) {
  return class RecordingRewriter {
    on(selector, handler) {
      log.selectors.push(selector);
      this.handler = handler;
      return this;
    }

    transform(response) {
      const html = response.body;
      if (!/<head[\s>]/i.test(html)) return response;
      const element = {
        append: (value, options) => {
          log.appends.push({ value, options });
        },
      };
      this.handler.element(element);
      assert.equal(log.appends.length, 1);
      const snippet = log.appends[0].value;
      return htmlResponse(insertBeforeHeadClose(html, snippet), response.headers.get("content-type"));
    }
  };
}

function freshLog() {
  return { appends: [], selectors: [] };
}

class ThrowingRewriter {
  on() {
    return this;
  }

  transform() {
    throw new Error("rewrite failed");
  }
}

function context() {
  return {
    passed: false,
    passThroughOnException() {
      this.passed = true;
    },
  };
}

async function run(request, response, Rewriter) {
  const ctx = context();
  let fetched = 0;
  const result = await handleRequest(request, {}, ctx, {
    fetch: async () => {
      fetched += 1;
      return response;
    },
    HTMLRewriter: Rewriter,
  });
  assert.equal(ctx.passed, true);
  assert.equal(fetched, 1);
  return result;
}

test("blocked country list is the named EEA, UK, Switzerland, and territory set", () => {
  assert.equal(new Set(NAMED_BLOCKED).size, NAMED_BLOCKED.length);
  assert.equal(NAMED_BLOCKED.length, 43);
  assert.deepEqual([...BLOCKED_COUNTRIES].sort(), [...NAMED_BLOCKED].sort());
  for (const code of NAMED_BLOCKED) {
    assert.equal(shouldInjectGa({ country: code }), false, code);
    assert.equal(shouldInjectGa({ country: code.toLowerCase() }), false, code);
  }
});

test("missing, unknown, XX, and T1 countries do not inject", () => {
  for (const country of ["", "   ", "XX", "xx", "T1", "t1", "USA", "U", null, undefined, 1]) {
    assert.equal(shouldInjectGa({ country }), false, String(country));
  }
  assert.equal(shouldInjectGa({}), false);
  assert.equal(shouldInjectGa(signalsFromRequest(undefined)), false);
  assert.equal(shouldInjectGa(signalsFromRequest({})), false);
  assert.equal(shouldInjectGa(signalsFromRequest({ cf: {}, headers: { get() { return null; } } })), false);
  assert.equal(shouldInjectGa(signalsFromRequest(makeRequest({}))), false);
  assert.equal(shouldInjectGa(signalsFromRequest(makeRequest({ country: "" }))), false);
  assert.equal(shouldInjectGa(signalsFromRequest(makeRequest({ country: "XX" }))), false);
  assert.equal(shouldInjectGa(signalsFromRequest(makeRequest({ country: "T1" }))), false);
});

test("Global Privacy Control blocks GA even outside the country list", () => {
  assert.equal(shouldInjectGa({ country: "US", gpcHeader: "1" }), false);
  assert.equal(shouldInjectGa({ country: "US", gpcHeader: " 1 " }), false);
  assert.equal(shouldInjectGa({ country: "US", gpcHeader: "1, 1" }), false);
  assert.equal(shouldInjectGa({ country: "JP", gpcHeader: "1" }), false);
  assert.equal(shouldInjectGa({ country: "US", gpcHeader: "0" }), true);
  assert.equal(shouldInjectGa({ country: "US", gpcHeader: null }), true);
  assert.equal(shouldInjectGa({ country: "us", gpcHeader: null }), true);
  assert.equal(shouldInjectGa(signalsFromRequest(makeRequest({ country: "US", gpc: "1" }))), false);
  assert.equal(shouldInjectGa(signalsFromRequest(makeRequest({ country: "US" }))), true);
  assert.equal(shouldInjectGa(signalsFromRequest(makeRequest({ country: "DE", gpc: "1" }))), false);
  assert.equal(
    shouldInjectGa(signalsFromRequest(makeRequest({ country: "US", brokenHeaders: true }))),
    false,
  );
});

test("EU outermost regions, Åland, and Crown Dependencies do not get the gtag snippet", async () => {
  assert.equal(TERRITORY_BLOCKED.length, 11);
  for (const code of TERRITORY_BLOCKED) {
    assert.equal(NAMED_BLOCKED.includes(code), true, code);
    assert.equal(BLOCKED_COUNTRIES.has(code), true, code);
    assert.equal(shouldInjectGa({ country: code }), false, code);
    assert.equal(shouldInjectGa({ country: code.toLowerCase() }), false, code);
    const log = freshLog();
    const origin = htmlResponse(PAGE);
    const result = await run(makeRequest({ country: code }), origin, recordingRewriter(log));
    assert.equal(result, origin, code);
    assert.equal(result.body.includes(GA_SNIPPET), false, code);
    assert.equal(result.body.includes("googletagmanager.com"), false, code);
    assert.equal(result.body.includes("gtag("), false, code);
    assert.equal(log.appends.length, 0, code);
  }
});

test("a US page that already has the official snippet keeps one loader and one config", async () => {
  const log = freshLog();
  const origin = htmlResponse(insertBeforeHeadClose(PAGE, GA_SNIPPET));
  const result = await run(makeRequest({ country: "US" }), origin, recordingRewriter(log));
  assert.equal(result, origin);
  assert.equal((result.body.match(/googletagmanager\.com\/gtag\/js\?id=G-CV3FSD2MY4/g) || []).length, 1);
  assert.equal((result.body.match(/gtag\(\s*'config'/g) || []).length, 1);
  assert.equal(log.appends.length, 0);
});

test("blocked countries, a territory, GPC, and fail-closed strip an existing snippet", async () => {
  const requests = [
    makeRequest({ country: "DE" }),
    makeRequest({ country: "GB" }),
    makeRequest({ country: "CH" }),
    makeRequest({ country: "JE" }),
    makeRequest({ country: "US", gpc: "1" }),
    makeRequest({ country: "XX" }),
    makeRequest({}),
  ];
  const published = productionGaBlock();
  assert.equal(published.includes("Google tag (gtag.js)"), false);
  assert.equal(GA_SNIPPET.includes(published), true);
  assert.notEqual(published, GA_SNIPPET);
  const shells = [
    "<!doctype html><html><head><script>var keep = 1;</script></head><body><p>Clipstay</p></body></html>",
  ];
  for (const snippet of [published, GA_SNIPPET]) {
    for (const request of requests) {
      const html = insertBeforeHeadClose(shells[0], snippet);
      const origin = htmlResponse(html);
      const result = await run(request, origin, recordingRewriter(freshLog()));
      const body = typeof result.text === "function" ? await result.text() : result.body;
      assert.equal(body.includes("googletagmanager.com"), false);
      assert.equal(body.includes("gtag("), false);
      assert.equal(body.includes("Google tag (gtag.js)"), false);
      assert.equal(body.includes("var keep = 1"), true);
      assert.equal((body.match(/gtag\(\s*'config'/g) || []).length, 0);
      assert.equal(stripOfficialGa(html).includes("var keep = 1"), true);
      assert.equal(stripOfficialGa(html).includes("googletagmanager.com"), false);
    }
  }
});

test("countries outside EEA, UK, and Switzerland inject", () => {
  for (const country of ["US", "CA", "JP", "AU", "BR", "MX", "KR", "SG", "IN"]) {
    assert.equal(BLOCKED_COUNTRIES.has(country), false, country);
    assert.equal(shouldInjectGa({ country }), true, country);
  }
});

test("HTML content type is recognized with charset and mixed case", () => {
  assert.equal(isHtmlContentType("text/html"), true);
  assert.equal(isHtmlContentType("text/html; charset=utf-8"), true);
  assert.equal(isHtmlContentType("Text/HTML;charset=UTF-8"), true);
  assert.equal(isHtmlContentType("text/plain"), false);
  assert.equal(isHtmlContentType("application/xhtml+xml"), false);
  assert.equal(isHtmlContentType(""), false);
  assert.equal(isHtmlContentType(null), false);
});

test("HTML injection appends the official snippet once inside head", () => {
  const calls = [];
  appendGaSnippet({
    append(value, options) {
      calls.push({ value, options });
    },
  });
  assert.deepEqual(calls, [{ value: GA_SNIPPET, options: { html: true } }]);

  const html = "<html><head><meta charset=\"utf-8\"></head><body>keep</body></html>";
  const out = insertBeforeHeadClose(html, GA_SNIPPET);
  assert.ok(out.indexOf(GA_SNIPPET) !== -1);
  assert.ok(out.indexOf(GA_SNIPPET) < out.toLowerCase().indexOf("</head>"));
  assert.ok(out.endsWith("<body>keep</body></html>"));
  assert.equal(out.split(GA_MEASUREMENT_ID).length - 1, 2);
  assert.equal((out.match(/gtag\(\s*'config'/g) || []).length, 1);
  assert.match(out, /<script async src="https:\/\/www\.googletagmanager\.com\/gtag\/js\?id=G-CV3FSD2MY4"><\/script>/);
  assert.match(out, /gtag\('js', new Date\(\)\);/);
  assert.equal(out.includes("send_page_view"), false);
  assert.equal(out.includes("page_location"), false);
  assert.equal(insertBeforeHeadClose("<html><body>keep</body></html>", GA_SNIPPET), "<html><body>keep</body></html>");
  assert.equal(insertBeforeHeadClose("", GA_SNIPPET), "");
});

async function responseBody(result) {
  return typeof result.text === "function" ? result.text() : result.body;
}

test("a US HTML response receives the snippet inside head and keeps the body", async () => {
  const log = freshLog();
  const origin = htmlResponse(PAGE);
  const result = await run(makeRequest({ country: "US" }), origin, recordingRewriter(log));
  assert.notEqual(result, origin);
  const body = await responseBody(result);
  assert.equal(body.includes(GA_SNIPPET), true);
  assert.ok(body.indexOf(GA_SNIPPET) < body.toLowerCase().indexOf("</head>"));
  assert.ok(body.endsWith("<body><p>Clipstay</p></body></html>"));
  assert.deepEqual(log.selectors, ["head"]);
  assert.deepEqual(log.appends, [{ value: GA_SNIPPET, options: { html: true } }]);
  assert.equal((body.match(/gtag\(\s*'config'/g) || []).length, 1);
});

test("rewritten HTML drops the origin ETag and is not shared-cacheable", async () => {
  const published = productionGaBlock();
  const shell = "<!doctype html><html><head><script>var keep = 1;</script></head><body><p>Clipstay</p></body></html>";
  const cached = {
    "etag": "\"strong-etag\"",
    "cache-control": "public, s-maxage=86400",
    "vary": "Accept-Encoding",
  };
  const withSnippet = htmlResponse(insertBeforeHeadClose(shell, published), "text/html; charset=utf-8", cached);
  const withoutSnippet = htmlResponse(shell, "text/html; charset=utf-8", cached);

  const stripped = await run(makeRequest({ country: "DE" }), withSnippet);
  assert.notEqual(stripped, withSnippet);
  assert.equal(stripped.headers.get("etag"), null);
  assert.equal(stripped.headers.get("cache-control"), "private");
  assert.match(stripped.headers.get("vary") || "", /Sec-GPC/i);
  assert.match(stripped.headers.get("vary") || "", /Accept-Encoding/i);
  assert.equal(stripped.status, 200);
  assert.equal((await responseBody(stripped)).includes("googletagmanager.com"), false);

  const injected = await run(makeRequest({ country: "US" }), withoutSnippet, recordingRewriter(freshLog()));
  assert.notEqual(injected, withoutSnippet);
  assert.equal(injected.headers.get("etag"), null);
  assert.equal(injected.headers.get("cache-control"), "private");
  assert.match(injected.headers.get("vary") || "", /Sec-GPC/i);
  assert.equal((await responseBody(injected)).includes(GA_SNIPPET), true);

  const kept = await run(makeRequest({ country: "US" }), withSnippet);
  assert.equal(kept, withSnippet);
  assert.equal(kept.headers.get("etag"), "\"strong-etag\"");
  assert.equal(kept.headers.get("cache-control"), "public, s-maxage=86400");

  const helper = headersForRewritten(withSnippet.headers);
  assert.equal(helper.get("etag"), null);
  assert.equal(helper.get("cache-control"), "private");
  assert.match(helper.get("vary") || "", /Sec-GPC/i);
});

test("blocked countries, GPC, missing country, and non-HTML stay untouched", async () => {
  for (const request of [
    makeRequest({ country: "DE" }),
    makeRequest({ country: "GB" }),
    makeRequest({ country: "CH" }),
    makeRequest({ country: "IS" }),
    makeRequest({ country: "US", gpc: "1" }),
    makeRequest({ country: "" }),
    makeRequest({ country: "XX" }),
    makeRequest({ country: "T1" }),
    makeRequest({}),
  ]) {
    const log = freshLog();
    const origin = htmlResponse(PAGE);
    const result = await run(request, origin, recordingRewriter(log));
    assert.equal(result, origin);
    assert.equal(result.body.includes("googletagmanager.com"), false);
    assert.equal(log.appends.length, 0);
  }

  const cssLog = freshLog();
  const css = htmlResponse("body{}", "text/css");
  const cssResult = await run(makeRequest({ country: "US" }), css, recordingRewriter(cssLog));
  assert.equal(cssResult, css);
  assert.equal(cssLog.appends.length, 0);

  const emptyLog = freshLog();
  const empty = htmlResponse(PAGE, null);
  empty.body = "";
  const emptyType = await run(makeRequest({ country: "US" }), empty, recordingRewriter(emptyLog));
  assert.equal(emptyType, empty);
  assert.equal(emptyLog.appends.length, 0);
});

test("a rewriter failure or a missing HTMLRewriter returns the origin response", async () => {
  const origin = htmlResponse(PAGE);
  const errors = [];
  const original = console.error;
  console.error = (...args) => {
    errors.push(args.join(" "));
  };
  try {
    const failed = await run(makeRequest({ country: "US" }), origin, ThrowingRewriter);
    assert.equal(failed, origin);
    assert.equal(failed.body, PAGE);
    assert.deepEqual(errors, ["ga4-geo: rewrite failed; serving the origin response unchanged"]);
  } finally {
    console.error = original;
  }

  const ctx = context();
  const untouched = await handleRequest(makeRequest({ country: "US" }), {}, ctx, {
    fetch: async () => origin,
  });
  assert.equal(untouched, origin);
  assert.equal(ctx.passed, true);
});

test("an origin fetch failure stays an exception after fail-open is armed", async () => {
  let armed = false;
  await assert.rejects(
    () => handleRequest(makeRequest({ country: "US" }), {}, {
      passThroughOnException() {
        armed = true;
      },
    }, {
      fetch: async () => {
        throw new Error("origin down");
      },
      HTMLRewriter: ThrowingRewriter,
    }),
    /origin down/,
  );
  assert.equal(armed, true);
});

function gaLogs(lines) {
  return lines.flatMap((line) => {
    let parsed;
    try {
      parsed = JSON.parse(line);
    } catch {
      return [];
    }
    return parsed && typeof parsed.ga === "string" ? [parsed] : [];
  });
}

async function logged(request, origin, Rewriter) {
  const lines = [];
  const original = console.log;
  console.log = (...args) => {
    lines.push(args.map(String).join(" "));
  };
  try {
    const result = await run(
      request,
      origin,
      Rewriter === undefined ? recordingRewriter(freshLog()) : Rewriter,
    );
    return { result, lines, decisions: gaLogs(lines) };
  } finally {
    console.log = original;
  }
}

function assertDecisionLog(parsed, expected, raw) {
  assert.deepEqual(Object.keys(parsed).sort(), ["country", "ga", "gpc", "had_snippet"]);
  assert.deepEqual(parsed, expected);
  assert.equal(/\b(?:\d{1,3}\.){3}\d{1,3}\b/.test(raw), false);
  assert.equal(raw.includes("Mozilla"), false);
  assert.equal(raw.includes("?"), false);
  assert.equal(raw.includes("http"), false);
  assert.equal(raw.includes("cookie"), false);
  assert.equal(raw.includes("user-agent"), false);
}

test("each HTML response logs one GA decision and nothing identifying", async () => {
  const published = productionGaBlock();
  const shell = "<!doctype html><html><head><script>var keep = 1;</script></head><body><p>Clipstay</p></body></html>";
  const withSnippet = htmlResponse(insertBeforeHeadClose(shell, published));
  const withoutSnippet = htmlResponse(shell);
  const secret = makeRequest({
    country: "DE",
    url: "https://ermolov.dev/?utm_source=secret&q=1",
    headers: {
      "user-agent": "Mozilla/5.0 secret-browser",
      cookie: "session=secret",
      "cf-connecting-ip": "203.0.113.10",
    },
  });

  const cases = [
    { request: makeRequest({ country: "DE" }), origin: withSnippet, ga: "strip", country: "DE", gpc: false, had_snippet: true },
    { request: makeRequest({ country: "GB" }), origin: withSnippet, ga: "strip", country: "GB", gpc: false, had_snippet: true },
    { request: makeRequest({ country: "CH" }), origin: withSnippet, ga: "strip", country: "CH", gpc: false, had_snippet: true },
    { request: makeRequest({ country: "JE" }), origin: withSnippet, ga: "strip", country: "JE", gpc: false, had_snippet: true },
    { request: makeRequest({}), origin: withSnippet, ga: "strip", country: "", gpc: false, had_snippet: true },
    { request: makeRequest({ country: "US" }), origin: withSnippet, ga: "keep", country: "US", gpc: false, had_snippet: true },
    { request: makeRequest({ country: "US" }), origin: withoutSnippet, ga: "inject", country: "US", gpc: false, had_snippet: false },
    { request: makeRequest({ country: "US", gpc: "1" }), origin: withSnippet, ga: "strip", country: "US", gpc: true, had_snippet: true },
    { request: makeRequest({ country: "DE" }), origin: withoutSnippet, ga: "none", country: "DE", gpc: false, had_snippet: false },
    { request: secret, origin: withSnippet, ga: "strip", country: "DE", gpc: false, had_snippet: true },
  ];

  for (const item of cases) {
    const got = await logged(item.request, item.origin);
    assert.equal(got.decisions.length, 1, item.ga + " " + item.country);
    assertDecisionLog(got.decisions[0], {
      ga: item.ga,
      country: item.country,
      gpc: item.gpc,
      had_snippet: item.had_snippet,
    }, got.lines[0]);
  }

  const plain = await logged(makeRequest({ country: "US" }), {
    headers: { get: () => "text/plain" },
    body: "hello",
  });
  assert.deepEqual(plain.decisions, []);

  const usKeep = await logged(makeRequest({ country: "US" }), withSnippet);
  assert.equal(usKeep.decisions.length, 1);
  assert.equal(usKeep.decisions[0].ga, "keep");
  assert.equal(usKeep.decisions.filter((line) => line.ga === "inject").length, 0);
  assert.equal((typeof usKeep.result.text === "function" ? await usKeep.result.text() : usKeep.result.body).match(/googletagmanager\.com\/gtag\/js/g).length, 1);

  const usNone = await logged(makeRequest({ country: "US" }), withoutSnippet, null);
  assert.equal(usNone.decisions.length, 1);
  assertDecisionLog(usNone.decisions[0], {
    ga: "none",
    country: "US",
    gpc: false,
    had_snippet: false,
  }, usNone.lines[0]);
  assert.equal(usNone.result, withoutSnippet);
});

test("the page script still sends cws_click only when gtag exists", () => {
  const appPath = join(dirname(fileURLToPath(import.meta.url)), "../../../../assets/js/app.js");
  const app = readFileSync(appPath, "utf8");
  assert.match(app, /typeof window\.gtag !== "function"/);
  assert.match(app, /window\.gtag\("event", "cws_click"/);
  assert.match(app, /transport_type: "beacon"/);
  assert.match(app, /cta:\s*ctaFromUrl\(url\)/);
  assert.match(app, /searchParams\.get\("utm_content"\)/);
  assert.equal(app.includes(GA_MEASUREMENT_ID), false);
});
