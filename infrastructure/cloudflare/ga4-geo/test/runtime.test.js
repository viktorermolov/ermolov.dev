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
    async function run(country, gpc) {
      const headers = gpc ? { "sec-gpc": "1" } : undefined;
      const response = await mf.dispatchFetch("https://ermolov.dev/", {
        headers,
        cf: country ? { country } : {},
      });
      const html = await response.text();
      return { html, ...counts(html) };
    }

    for (const country of ["DE", "GB", "CH", "JE", "XX"]) {
      const got = await run(country);
      assert.equal(got.loaders, 0, country);
      assert.equal(got.configs, 0, country);
      assert.equal(got.html.includes("gtag("), false, country);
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
    if (builtHasGa) assert.equal(gpc.html.includes("beacon.min.js"), true);

    const us = await run("US");
    assert.equal(us.loaders, 1);
    assert.equal(us.configs, 1);
    assert.equal(us.html.includes("gtag("), true);
    if (builtHasGa) assert.equal(us.html.includes("beacon.min.js"), true);

    originHtml = commented;
    const commentedDe = await run("DE");
    assert.equal(commentedDe.loaders, 0);
    assert.equal(commentedDe.configs, 0);
    assert.equal(commentedDe.html.includes("var keep = 1"), true);
    assert.equal(commentedDe.html.includes("gtag("), false);

    originHtml = bare;
    const injected = await run("US");
    assert.equal(injected.loaders, 1);
    assert.equal(injected.configs, 1);
    assert.equal(injected.html.includes("var keep = 1"), true);
  } finally {
    await mf.dispose();
  }
});
