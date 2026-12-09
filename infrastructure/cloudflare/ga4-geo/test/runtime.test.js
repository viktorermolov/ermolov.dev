import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync } from "node:fs";
import { readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { Miniflare } from "miniflare";

import { GA_SNIPPET, productionGaBlock } from "../src/decision.js";

const workerRoot = join(dirname(fileURLToPath(import.meta.url)), "..");
const repoRoot = join(workerRoot, "../../..");

function counts(html) {
  return {
    loaders: (html.match(/googletagmanager\.com\/gtag\/js\?id=G-CV3FSD2MY4/g) || []).length,
    configs: (html.match(/gtag\(\s*'config'/g) || []).length,
  };
}

function productionIndex() {
  const dest = mkdtempSync(join(tmpdir(), "ga4-hugo-"));
  const built = spawnSync("hugo", ["--environment", "production", "--destination", dest], {
    cwd: repoRoot,
    encoding: "utf8",
  });
  assert.equal(built.status, 0, built.stderr || built.stdout);
  return readFileSync(join(dest, "index.html"), "utf8");
}

test("workerd strips the published snippet and the comment form, and injects only one", async () => {
  const built = productionIndex();
  const published = productionGaBlock();
  assert.equal(built.includes("Google tag (gtag.js)"), false);
  assert.equal(built.includes(GA_SNIPPET), false);
  const builtHasGa = built.includes(published);
  if (builtHasGa) {
    assert.equal(counts(built).loaders, 1);
    assert.equal(counts(built).configs, 1);
  } else {
    assert.equal(counts(built).loaders, 0);
    assert.equal(counts(built).configs, 0);
  }
  const publishedPage = builtHasGa
    ? built
    : `<!doctype html><html><head><script>var keep = 1;</script>\n${published}</head><body><p>Clipstay</p></body></html>`;

  const commented = `<!doctype html><html><head><script>var keep = 1;</script>\n${GA_SNIPPET}</head><body><p>Clipstay</p></body></html>`;
  const bare = "<!doctype html><html><head><script>var keep = 1;</script></head><body><p>Clipstay</p></body></html>";
  let originHtml = publishedPage;
  const originalLog = console.log;
  const logged = [];
  console.log = (...args) => {
    logged.push(args.map(String).join(" "));
    originalLog.apply(console, args);
  };
  const mf = new Miniflare({
    modules: true,
    scriptPath: join(workerRoot, "src/index.js"),
    modulesRoot: join(workerRoot, "src"),
    modulesRules: [{ type: "ESModule", include: ["**/*.js"] }],
    // The installed workerd binary's newest compatibility date is 2026-08-06.
    // wrangler.jsonc keeps 2026-11-30 for the deployed Worker.
    compatibilityDate: "2026-08-06",
    outboundService() {
      return new Response(originHtml, {
        headers: { "content-type": "text/html; charset=utf-8" },
      });
    },
  });
  try {
    function decisionsFrom(start) {
      return logged.slice(start).flatMap((line) => {
        let parsed;
        try {
          parsed = JSON.parse(line);
        } catch {
          return [];
        }
        return parsed && typeof parsed.ga === "string" ? [{ parsed, raw: line }] : [];
      });
    }
    function assertLog(entry, expected) {
      assert.equal(entry.raw.includes("203.0.113.10"), false);
      assert.equal(entry.raw.includes("Mozilla"), false);
      assert.equal(entry.raw.includes("utm_source"), false);
      assert.equal(entry.raw.includes("?"), false);
      assert.equal(entry.raw.includes("http"), false);
      assert.deepEqual(entry.parsed, expected);
    }
    async function run(country, gpc) {
      const headers = {
        "user-agent": "Mozilla/5.0 secret-browser",
        "cf-connecting-ip": "203.0.113.10",
        cookie: "session=secret",
      };
      if (gpc) headers["sec-gpc"] = "1";
      const start = logged.length;
      const response = await mf.dispatchFetch("https://ermolov.dev/?utm_source=secret&q=1", {
        headers,
        cf: country == null ? {} : { country },
      });
      const html = await response.text();
      return { html, ...counts(html), logs: decisionsFrom(start) };
    }

    for (const country of ["DE", "GB", "CH", "JE", "XX", ""]) {
      const got = await run(country);
      assert.equal(got.loaders, 0, country || "missing");
      assert.equal(got.configs, 0, country || "missing");
      assert.equal(got.html.includes("gtag("), false, country || "missing");
      assert.equal(got.logs.length, 1, country || "missing");
      assertLog(got.logs[0], {
        ga: "strip",
        country,
        gpc: false,
        had_snippet: true,
      });
      if (builtHasGa) {
        assert.equal(got.html.includes("beacon.min.js"), true, country);
        assert.equal(got.html.includes("data-theme"), true, country);
      } else {
        assert.equal(got.html.includes("var keep = 1"), true, country);
      }
    }

    const gpc = await run("US", true);
    assert.equal(gpc.loaders, 0);
    assert.equal(gpc.configs, 0);
    assert.equal(gpc.html.includes("gtag("), false);
    assert.equal(gpc.logs.length, 1);
    assertLog(gpc.logs[0], { ga: "strip", country: "US", gpc: true, had_snippet: true });
    if (builtHasGa) assert.equal(gpc.html.includes("beacon.min.js"), true);

    const us = await run("US");
    assert.equal(us.loaders, 1);
    assert.equal(us.configs, 1);
    assert.equal(us.html.includes("gtag("), true);
    assert.equal(us.logs.length, 1);
    assertLog(us.logs[0], { ga: "keep", country: "US", gpc: false, had_snippet: true });
    if (builtHasGa) assert.equal(us.html.includes("beacon.min.js"), true);

    originHtml = commented;
    const commentedDe = await run("DE");
    assert.equal(commentedDe.loaders, 0);
    assert.equal(commentedDe.configs, 0);
    assert.equal(commentedDe.html.includes("var keep = 1"), true);
    assert.equal(commentedDe.html.includes("gtag("), false);
    assert.equal(commentedDe.logs.length, 1);
    assertLog(commentedDe.logs[0], { ga: "strip", country: "DE", gpc: false, had_snippet: true });

    originHtml = bare;
    const injected = await run("US");
    assert.equal(injected.loaders, 1);
    assert.equal(injected.configs, 1);
    assert.equal(injected.html.includes("var keep = 1"), true);
    assert.equal(injected.logs.length, 1);
    assertLog(injected.logs[0], { ga: "inject", country: "US", gpc: false, had_snippet: false });
  } finally {
    console.log = originalLog;
    await mf.dispose();
  }
});

test("workerd: a GA page is never shared-cacheable or revalidated with the origin ETag", async () => {
  const bare = "<!doctype html><html><head><title>Home</title></head><body><p>Clipstay</p></body></html>";
  const withGa = `<!doctype html><html><head><title>Home</title>\n${productionGaBlock()}</head><body><p>Clipstay</p></body></html>`;
  let originHtml = bare;
  const originalLog = console.log;
  console.log = () => {};
  const mf = new Miniflare({
    modules: true,
    scriptPath: join(workerRoot, "src/index.js"),
    modulesRoot: join(workerRoot, "src"),
    modulesRules: [{ type: "ESModule", include: ["**/*.js"] }],
    compatibilityDate: "2026-08-06",
    outboundService() {
      return new Response(originHtml, {
        headers: {
          "content-type": "text/html; charset=utf-8",
          "cache-control": "public, s-maxage=86400",
          etag: '"origin-etag"',
          "last-modified": "Wed, 09 Dec 2026 12:00:00 GMT",
        },
      });
    },
  });
  async function get(country, gpc) {
    const headers = gpc ? { "sec-gpc": "1" } : {};
    const response = await mf.dispatchFetch("https://ermolov.dev/", { headers, cf: { country } });
    const html = await response.text();
    return { html, ...counts(html), headers: response.headers };
  }
  try {
    const us = await get("US");
    assert.equal(us.loaders, 1);
    assert.equal(us.configs, 1);
    assert.equal(us.headers.get("cache-control"), "private, no-cache");
    assert.equal(us.headers.get("etag"), null);
    assert.equal(us.headers.get("last-modified"), null);

    const de = await get("DE");
    assert.equal(de.loaders, 0);
    assert.equal(de.headers.get("cache-control"), "public, s-maxage=86400");
    assert.equal(de.headers.get("etag"), '"origin-etag"');

    originHtml = withGa;
    for (const [country, gpc] of [["DE", false], ["US", true]]) {
      const stripped = await get(country, gpc);
      assert.equal(stripped.loaders, 0, country);
      assert.equal(stripped.configs, 0, country);
      assert.equal(stripped.headers.get("cache-control"), "private, no-cache", country);
      assert.equal(stripped.headers.get("etag"), null, country);
      assert.equal(stripped.headers.get("last-modified"), null, country);
    }
  } finally {
    console.log = originalLog;
    await mf.dispose();
  }
});
