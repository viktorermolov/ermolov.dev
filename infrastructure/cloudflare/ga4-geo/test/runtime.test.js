import assert from "node:assert/strict";
import { dirname, join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { Miniflare } from "miniflare";

import { GA_SNIPPET } from "../src/decision.js";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");

function page(withSnippet) {
  const head = withSnippet
    ? `<script>var keep = 1;</script>\n${GA_SNIPPET}`
    : "<script>var keep = 1;</script>";
  return `<!doctype html><html><head>${head}</head><body><p>Clipstay</p></body></html>`;
}

function counts(html) {
  return {
    loaders: (html.match(/googletagmanager\.com\/gtag\/js\?id=G-CV3FSD2MY4/g) || []).length,
    configs: (html.match(/gtag\(\s*'config'/g) || []).length,
  };
}

test("workerd strips an existing snippet and injects only one", async () => {
  let originHtml = page(true);
  const mf = new Miniflare({
    modules: true,
    scriptPath: join(root, "src/index.js"),
    modulesRoot: join(root, "src"),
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
      assert.equal(got.html.includes("var keep = 1"), true, country);
      assert.equal(got.html.includes("gtag("), false, country);
    }

    const gpc = await run("US", true);
    assert.equal(gpc.loaders, 0);
    assert.equal(gpc.configs, 0);
    assert.equal(gpc.html.includes("var keep = 1"), true);

    const us = await run("US");
    assert.equal(us.loaders, 1);
    assert.equal(us.configs, 1);
    assert.equal(us.html.includes("var keep = 1"), true);

    originHtml = page(false);
    const injected = await run("US");
    assert.equal(injected.loaders, 1);
    assert.equal(injected.configs, 1);
    assert.equal(injected.html.includes("var keep = 1"), true);
  } finally {
    await mf.dispose();
  }
});
