# Operations

The site is static Hugo on DigitalOcean App Platform behind Cloudflare. Pushes to `master` deploy it (see [Site deploy and rollback](#site-deploy-and-rollback)). The contact form was removed in October 2026, together with its Worker, D1 database, Turnstile widget, Pi relay and Notification Bot source; nothing here depends on them. The former `/api/` security-header exclusion was removed on 2026-11-05: missing API paths serve the site's HTML 404 and need the same headers. The separate www canonical-redirect exclusion remains unchanged.

## Resources

| Resource | Identifier |
| --- | --- |
| Cloudflare account | `52a5f4d5c9b84f6ab34ad87c1651f61d` |
| Zone | `3532291be695455e1ce46639f0a7dcb4` |
| Canonical redirect ruleset | `925c1da6060a4fff90f20e7879f8424c` |
| Static security-header ruleset | `04393da9a4634d67a815b6af4ef0acec` |
| GA4 geo Worker | `ermolov-ga4-geo` (routes are created at deploy; do not invent route IDs) |

Never commit or print credentials.

Do not touch `clipstay-license` and its KV namespace: they belong to Clipstay.

## Scoped Cloudflare rules

The desired definitions are [canonical-redirects.json](../infrastructure/cloudflare/canonical-redirects.json) and [security-headers.json](../infrastructure/cloudflare/security-headers.json). Those rules use Free-plan features and do not themselves run a Worker. Google Analytics injection is a separate Workers Free route, documented under Analytics and privacy. It is the only Worker this site runs. Treat the JSON files as reviewed definitions, not as permission to replace an entire existing phase ruleset. Read current rules before every change and preserve unrelated rules.

| Phase / ruleset | Rule ref | Scope and behavior |
| --- | --- | --- |
| `http_request_dynamic_redirect` / `925c1da6060a4fff90f20e7879f8424c` | `ermolov_index_canonical` | First: GET/HEAD `/index.html` on apex/www → `https://ermolov.dev/`, 301, preserve query. |
| Same redirect ruleset | `ermolov_notes_removed` | Then: GET/HEAD of `/notes/dependable-automation`, `/notes/does-this-need-ai` and `/notes/first-saas-release`, each with and without a trailing slash, on apex/www → `https://ermolov.dev/`, 301, query dropped. `/notes`, `/notes/` and any other article under `/notes/` are not matched. |
| Same redirect ruleset | `ermolov_notes_to_articles` | Then: GET/HEAD of `/notes/` and each `/notes/<slug>/` article alias on apex/www → the same slug under `https://ermolov.dev/articles/`, 301, query kept. `/notes/index.xml` and the three removed notes are not matched. |
| Same redirect ruleset | `ermolov_trailing_slash` | Then: GET/HEAD of `/clipstay`, `/pagestay`, `/workspace-mcp`, `/clipstay/alternatives`, `/pagestay/alternatives`, `/clipstay/privacy`, `/pagestay/privacy`, `/clipstay/refunds` and `/pagestay/refunds` on apex/www → the same path on `https://ermolov.dev` with a trailing slash, 301, preserve query. |
| Same redirect ruleset | `ermolov_www_canonical` | Last: GET/HEAD on www → apex with the same path/query, 301; excludes `/api/` and `/cdn-cgi/` prefixes. |
| `http_response_headers_transform` / `04393da9a4634d67a815b6af4ef0acec` | `ermolov_static_security` | Apex/www responses, including `/api/` 404s; excludes only the `/cdn-cgi/` prefix. |

On 2026-11-19, `ermolov_notes_removed` and `ermolov_trailing_slash` were added live between the index and www rules. `/notes` was retired in commit `9c1d4d56`. `ermolov_notes_to_articles` goes after `ermolov_notes_removed` (repository definition added 2026-12-11; the live rule is a separate single-rule addition). Keep that order: the notes and trailing-slash rules match both apex and www, so a www request for a path they match reaches the final apex URL in one hop. The www rule stays last.

The repository definition of `ermolov_trailing_slash` now includes `/workspace-mcp`. CI checks that JSON only; it does not change the live zone. After the Workspace MCP page is deployed, update only that live rule. Replace its expression with:

```text
(http.host in {"ermolov.dev" "www.ermolov.dev"}) and (http.request.method in {"GET" "HEAD"}) and (http.request.uri.path in {"/clipstay" "/pagestay" "/workspace-mcp" "/clipstay/alternatives" "/pagestay/alternatives" "/clipstay/privacy" "/pagestay/privacy" "/clipstay/refunds" "/pagestay/refunds"})
```

Leave the action as it is: 301 to `concat("https://ermolov.dev", http.request.uri.path, "/")`, query preserved. Do not change the other rules. `curl -sI https://ermolov.dev/workspace-mcp` should then return 301 to `https://ermolov.dev/workspace-mcp/`.

`ermolov_notes_to_articles` sits after `ermolov_notes_removed` and before `ermolov_trailing_slash`. Its path list is exactly `/notes/` plus the `/notes/<slug>/` aliases in `content/articles/*.md`; `check_canonical_redirects.py` fails if an article alias is missing from the rule or the rule lists a path no article declares. Adding an article therefore means adding its alias path to this rule and updating the live rule. The Hugo aliases stay as the origin fallback.

The repository definition of `ermolov_notes_removed` matches only `/notes/dependable-automation`, `/notes/does-this-need-ai` and `/notes/first-saas-release`, each with and without a trailing slash. The previous prefix match covered both slash forms. `/notes`, `/notes/` and any other article are not matched. CI does not deploy this JSON; changing the live rule is a separate single-rule update.

The homepage publishes the same six paths as Hugo aliases (`content/_index.md`). The build writes `notes/<slug>/index.html` for each slug: a `noindex` refresh to `https://ermolov.dev/`. Hugo keeps one file for both slash forms. Those files are not sitemap URLs. The edge rule still returns the 301; the alias is the origin copy of that redirect.

Exact hostname conditions exclude unrelated subdomains. Non-GET/HEAD requests are not affected by these redirect rules. Existing HTTPS behavior and Cloudflare protection remain separate from these rules.

The static response rule sets:

```text
Content-Security-Policy: base-uri 'self'; object-src 'none'; frame-ancestors 'none'; form-action 'self'; upgrade-insecure-requests
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=()
Strict-Transport-Security: max-age=31536000
```

It removes `x-do-app-origin` and `x-rgw-object-type`. This CSP restricts base URLs, embedded objects, framing and form destinations; it is not a strict script policy. There is no `script-src`/`default-src` restriction. Any later strict CSP needs separate browser tests for Hugo's inline theme setup and analytics. HSTS intentionally omits `includeSubDomains` and preload; a browser that learns it still applies HTTPS to that hostname's API paths.

After an edge change, use an honest user agent such as `ermolov-release-check/1.0 (+https://ermolov.dev)` and inspect redirects without following them first. Check apex `/` is 200, www `/` and apex/www `/index.html` are 301 to the intended canonical, and query strings survive. Check `/notes/dependable-automation`, `/notes/does-this-need-ai` and `/notes/first-saas-release`, each with and without a trailing slash, are 301 to `https://ermolov.dev/` with the query dropped, and that `/notes`, `/notes/` and `/notes/__probe-notes-unlock__/` are not 301 to the homepage. Check `/notes/clipboard-permissions-chrome/` is 301 to `https://ermolov.dev/articles/clipboard-permissions-chrome/`, `/notes/` is 301 to `https://ermolov.dev/articles/`, and `/notes/index.xml` is still 200. Check each slashless directory path in `ermolov_trailing_slash` is 301 to that path on the apex with a trailing slash and the query kept. Verify `/robots.txt`, `/sitemap.xml`, static CSS/JS, a missing path (404), and `/api/missing` (404) on both apex and www. Confirm all six security headers have the values above on the HTML responses. Check that another existing subdomain retains its expected response. Do not submit an inquiry merely to inspect headers.

If robots/sitemap still show an older build, inspect the public body and cache response first. `robots.txt` once was a stale Cloudflare HIT; purging only `https://ermolov.dev/robots.txt` and `https://ermolov.dev/sitemap.xml` fixed it. Prefer this targeted purge after confirming publication; do not purge the whole zone for a static metadata update.

### Regression and live-drift checks

The existing `site` CI job runs `python3 scripts/check_security_headers.py` without credentials or network access. It guards the repository's exact apex/www expression, enabled rewrite action, six header values and two header removals. The same job runs `python3 scripts/check_canonical_redirects.py`, which guards the redirect ruleset name, phase, rule order, the exact writable fields of the three non-notes rules, the narrowed `ermolov_notes_removed` path list, and the `ermolov_notes_to_articles` path list against the article aliases. It also runs `python3 scripts/check_email_obfuscation.py` on the Hugo build, which guards the recorded `email_obfuscation=off` value and the built `mailto:` exceptions. None of these scripts queries Cloudflare or DigitalOcean, and a green CI result alone does not establish that live settings match. `scripts/check_live_email.py` reads public HTML after a deploy and is not part of this job.

To compare a fresh live rule, use the authorized Cloudflare connection to read `GET /zones/3532291be695455e1ce46639f0a7dcb4/rulesets/04393da9a4634d67a815b6af4ef0acec`. Save only the returned JSON ruleset or successful response envelope to a temporary local file, then run:

```sh
python3 scripts/check_security_headers.py --live-ruleset /tmp/ermolov-live-ruleset.json
```

The comparison requires exactly one `ermolov_static_security` rule and compares all its fields except response-only `id`, `version` and `last_updated`. It ignores unrelated rules and does not change anything. Keep exports and credentials out of the repository. Repeat the public response checks above as well; a ruleset snapshot does not verify routing or delivery. Automatic live API polling is not configured.

### Cache rules and zone settings

Two dashboard-managed Cache Rules (`http_request_cache_settings`) apply to the apex host only:

| Rule | Match | Edge TTL | Browser TTL |
| --- | --- | --- | --- |
| Static CSS and JS (fingerprinted) | path starts with `/css/` or `/js/` | 1 year, ignore origin | 1 year |
| Fonts | path starts with `/fonts/` | 1 month, ignore origin | 1 month |

CSS and JS URLs carry a content fingerprint, so a year is safe; the font filename is fixed, so it stays shorter. HTML is intentionally not edge-cached: the Free plan's minimum Edge TTL is two hours and DigitalOcean deploys do not purge Cloudflare. A renamed font needs no purge; replacing the same font file needs a targeted purge of that URL.

### Versioned static/img URLs

Files under `static/img/` (favicons, product icons, the Workspace MCP dashboard shot, PWA icons) are referenced from generated HTML, the web manifest, Open Graph/Twitter image tags when they point at `/img/…`, and JSON-LD `image` fields with a content-derived query: `/img/…?v=<first 12 hex of the file's md5>`, computed by Hugo at build time (`layouts/partials/img-url.html`, plus the `img-url` shortcode and the Markdown image render hook). A changed file gets a new URL and therefore a new Cloudflare cache key, so page-referenced assets show up after a deploy without a manual purge.

The bare canonical path without `?v` (for example `/img/clipstay/icon-128.png`) can still be edge-cached up to the origin `s-maxage` after a same-name replacement, because DigitalOcean deploys do not purge Cloudflare. When something still requests that bare URL, purge that exact URL in Cloudflare (as done for #184). Renaming the file or keeping references on the versioned URL avoids the stale HIT. `scripts/check_site.py` fails if built HTML references a `static/img` file without a matching `?v=`.

Email Address Obfuscation for this zone is recorded in [email-obfuscation.json](../infrastructure/cloudflare/email-obfuscation.json): zone `3532291be695455e1ce46639f0a7dcb4`, setting `email_obfuscation`, value `off`. That file records only this setting. It does not list or manage cache rules, redirect rules, security-header rules, Page Rules, Workers, or any other zone setting. CI checks the file and does not deploy it. A green `site` job does not change Cloudflare.

The zone setting was already `off` on 2026-11-22 (last modified 2026-09-29). Live HTML on the apex still contained `/cdn-cgi/l/email-protection` after a cache purge, and after a temporary Configuration Rule that set `email_obfuscation` to false for the apex and www. That ruleset was deleted. Do not recreate it, and do not change the live zone from this repository. Leave the www always-use-HTTPS Page Rule, the Audiobookshelf late-transform rule, the canonical redirects, the security-header rule, and the CSS/JS/font cache rules as they are. The origin is DigitalOcean App Platform (`ermolov-dev-wz3bi.ondigitalocean.app`), which is also behind Cloudflare, so HTML can still be rewritten on the origin path while this zone's setting stays off.

The footer, the homepage contact address, the product-page support address, the engineering-note contact line, and every Markdown `mailto:` link are wrapped in Cloudflare's exception `<!--email_off-->` … `<!--/email_off-->`. Hugo drops HTML comments written literally in a template, so the markers are emitted with `safeHTML`. The Markdown renderer matches Hugo 0.166.0 for every link that is not `mailto:`; when `.hugo-version` changes, compare that renderer with Hugo's embedded `render-link.html` before keeping it. The visible words stay the same. `scripts/check_email_obfuscation.py` runs in the `site` job against the Hugo build: the JSON value stays `off`, and every built HTML page keeps `mailto:viktor@ermolov.dev` inside those comments, with no address left outside them. That job does not fetch production. Production keeps the rewrite until this template change is deployed, so a live fetch in the required `site` check would fail the pull request.

After the deploy is live, run:

```sh
python3 scripts/check_live_email.py
```

It requests the homepage, `/clipstay/`, `/pagestay/`, both privacy pages, both refund pages, both alternatives pages, `/404.html`, and the product, support and privacy pages of MDRW, Orefall and Voltgrave, each with a fresh query string, and fails if a response contains `/cdn-cgi/l/email-protection`, `__cf_email__` or `email-decode.min.js`, or does not contain `mailto:viktor@ermolov.dev`. It only reads public HTML.

The DigitalOcean static-site component sets build variable `HUGO_VERSION=0.166.0`; keep it in step with `.hugo-version`.

## DigitalOcean starter-domain redirect

On 2026-11-05, the existing App Platform app gained a temporary HTTPS 302 redirect matching only its starter hostname, currently `ermolov-dev-wz3bi.ondigitalocean.app`. The app's existing component route and apex/www domain settings remain unchanged. This is the added ingress rule, not a complete App Spec:

```yaml
- match:
    authority:
      exact: ${STARTER_DOMAIN}
    path:
      prefix: /
  redirect:
    authority: ermolov.dev
    redirect_code: 302
    scheme: https
```

App Platform resolves `${STARTER_DOMAIN}`. No redirect path or query override is set: `/`, missing paths and `/api/missing` retain their path and query while moving to `https://ermolov.dev`. Keep the authority match starter-only; an all-host redirect would risk a loop on the canonical domain. Read the current full App Spec and preserve every unrelated setting before any authorized change. Changes and rollback still require the owner's explicit production approval.

This is canonicalization, not origin authentication or network lockdown. The initial DigitalOcean 302 has none of the six security headers; the final canonical HTML response goes through Cloudflare and has them. The starter URL no longer directly serves the site's HTML for the verified routes. No origin response-header support, authenticated-origin protection, new service or paid infrastructure is claimed.

Verification for [#50](https://github.com/viktorermolov/ermolov.dev/issues/50) completed on 2026-11-05 at 04:02 UTC: starter `/` returned 302 then apex 200; starter missing and `/api/missing` paths returned 302 then matching apex 404s. The encoded query `?probe=security50%26keep` survived exactly, all final responses carried the six intended values, and no redirect loops occurred. Apex home, www canonical redirect and the unauthenticated Audiobookshelf response on `ab.ermolov.dev` were unchanged. The live Cloudflare rule was also compared with the repository definition after removing only its `/api/` exclusion; all eight header operations were unchanged.

For later verification, repeat both the first-hop and followed-request checks with a fresh query string. The repository sync was delivered through [PR #61](https://github.com/viktorermolov/ermolov.dev/pull/61): owner-approved master merge `688b557cba6a734617981b28ee2866b19321acb8`, successful [master CI](https://github.com/viktorermolov/ermolov.dev/actions/runs/41966238504), and DigitalOcean publication at **2026-11-05 04:12:07 UTC**. The PR records the exact deployment and independent public checks at 04:12:47–04:13:08 UTC, including the final headers, path/query-preserving redirect and unchanged Audiobookshelf response. These are dated delivery observations, not a fresh live inspection by this documentation update. Issue [#50](https://github.com/viktorermolov/ermolov.dev/issues/50) was closed as completed on **2026-11-05 at 12:48:16 UTC**. The repository guard and optional export comparison do not themselves provide scheduled live checks. Future master merges still need explicit approval because they trigger a site deploy. No automatic deployment of the JSON definitions or DigitalOcean settings was added.

## Edge rollback

Rollback only the implicated scoped rule. In the Cloudflare zone's Rules interface, locate it by its description/ref above and disable it. The rule IDs are distinct from the ruleset IDs; do not use a ruleset ID as a rule ID. Do not delete either whole phase ruleset or overwrite it with the local JSON, because unrelated rules may have been added since this audit.

For an API-based rollback using the existing authorized connector:

1. Read `GET /zones/3532291be695455e1ce46639f0a7dcb4/rulesets/<ruleset-id>` and save its current definition privately. Find exactly one rule matching each intended `ref`; stop if the match is missing or ambiguous.
2. For redirect rollback, target `ermolov_index_canonical`, `ermolov_notes_removed`, `ermolov_notes_to_articles`, `ermolov_trailing_slash` and/or `ermolov_www_canonical` in ruleset `925c1da6060a4fff90f20e7879f8424c`. For header rollback, target only `ermolov_static_security` in ruleset `04393da9a4634d67a815b6af4ef0acec`.
3. Call `PATCH /zones/3532291be695455e1ce46639f0a7dcb4/rulesets/<ruleset-id>/rules/<resolved-rule-id>` with the existing writable definition (`ref`, `description`, `expression`, `action`, `action_parameters`, and any other currently configured writable rule fields), changing only `enabled` to `false`. Preserve the existing rule order and omit response-only IDs/version/timestamps. Cloudflare requires the rule fields to be retained in an update; a bare partial body must not silently drop them.
4. Read the ruleset again. Confirm only the selected rules changed, then repeat the status/header checks above in a fresh client. A browser may retain a cached 301; disabling an edge redirect does not clear that browser cache. Re-enable only after the cause is corrected and preserve this rule order: `ermolov_index_canonical`, `ermolov_notes_removed`, `ermolov_notes_to_articles`, `ermolov_trailing_slash`, `ermolov_www_canonical`.

If the rollback specifically needs to retract HSTS, disabling the header rule is insufficient for browsers that already cached it. Keep valid HTTPS available. Use the same single-rule update with `enabled: true` and set its HSTS value to `max-age=0`, retaining the intended remaining fields and original hostname scope; verify that HTTPS responses emit it. Remove a problematic individual header from that definition if necessary instead of disabling the HSTS-clearing response. Clients clear the learned policy only when they receive that response; other clients can retain the prior one-year policy until expiry. Do not switch the site to HTTP or disable TLS as an incident workaround. Ordinary rollback of a CSP/header regression does not require removing HTTPS or HSTS.

References: [Cloudflare single-rule updates](https://developers.cloudflare.com/ruleset-engine/rulesets-api/update-rule/) and [HSTS requirements](https://developers.cloudflare.com/ssl/edge-certificates/additional-options/http-strict-transport-security/).

## Site deploy and rollback

A merge to `master` deploys the new Hugo build through DigitalOcean App Platform. It does not create a GitHub Release or publish anything to a Store. Even a documentation-only merge triggers the site deploy, so the owner's explicit approval for the merge and the resulting deploy comes first (see [AGENTS.md](../AGENTS.md)).

After an authorized deploy, verify the actual deployed commit and check the homepage, `/clipstay/`, `/clipstay/privacy/`, and the affected pages with a unique `?v=<commit>` query to avoid stale fetch results. If the expected content is missing, check the DigitalOcean deployment status, revision, and caching before reporting a failure. Report the merged and deployed result, not merely green CI.

To roll back, redeploy the previous site commit through GitHub/DigitalOcean. A rollback PR needs the same approval as any other merge to `master`.

## Analytics and privacy

Cloudflare Web Analytics measures visits and performance with a public token (`analyticsToken` in `config.toml`; not a secret). The beacon stays in the Hugo HTML.

Google Analytics 4 uses measurement ID `G-CV3FSD2MY4` (`gaMeasurementId` in `config.toml`; the same constant is in the Worker). The Hugo template does not contain the official gtag.js snippet. The Worker [ga4-geo](../infrastructure/cloudflare/ga4-geo/) is the only place that adds it, and only when measurement is allowed:

- `request.cf.country` is a two-letter code, and it is not empty, `XX`, or `T1`;
- that code is outside the blocked set: the EU27, Iceland (`IS`), Liechtenstein (`LI`), Norway (`NO`), the United Kingdom (`GB`), Switzerland (`CH`), the EU outermost regions Cloudflare reports on their own (`GF` French Guiana, `GP` Guadeloupe, `MQ` Martinique, `RE` Réunion, `YT` Mayotte, `MF` Saint Martin), Åland (`AX`), Gibraltar (`GI`), and the Crown Dependencies Jersey (`JE`), Guernsey (`GG`), and the Isle of Man (`IM`);
- the request header `Sec-GPC` is not `1`.

Anything else, including a missing `request.cf` object or an error while reading it, does not add a snippet and removes an official snippet that is already there. The tag uses GA4's default `page_view` and campaign parsing, so parameters such as `utm_source`, `utm_medium`, and `utm_campaign` stay on the page address. A click on a link to the Clipstay or Pagestay Chrome Web Store listing still sends one `cws_click` event (`product`, `link_location`, `link_url`, `cta`, `transport_type` `beacon`) from `assets/js/app.js`, and only when `window.gtag` exists. Links to other extensions' listings are not tracked. `link_location` is `{path}/{section}` where `{path}` is the page path without leading or trailing slashes (`home` on `/`) and `{section}` is `hero` (`.product-hero`), `article` (`.prose`), `cta` (`.button-row`), `article-cta` (`.article-product`, the article product block), or `page` otherwise. `cta` is the clicked URL's `utm_content` (for example `hero-add` vs `home-card`); GA often truncates `link_url` before that value is readable. There is no consent banner and no Consent Mode. The visible email stays in the footer and the contact section. Product privacy pages describe this website measurement under "This website"; the extensions still have no analytics. Internal article and product-page links must not carry UTM parameters; a mid-session UTM would attach to later events and credit `cws_click` to `ermolov.dev / referral` instead of the inbound source. Chrome Web Store and other external CTAs keep their UTM tags (`utm_campaign` is the article slug on article product blocks, with `utm_content` `article-top` or `article-bottom`).

The decision is per request. `fetch(request)` inside the Worker reads the cache or the origin, then HTMLRewriter runs on that response. Origin HTML does not contain the snippet, so a cache HIT still gets a fresh decision and the cached body has no gtag. The Worker does not write the rewritten body back with `caches.default.put`. If an older cached or origin page still contains the official snippet, the Worker does not append a second copy, and it removes that snippet for a blocked country, `Sec-GPC: 1`, or an unknown country. HTML is still not given an edge cache rule. Every response whose body the Worker changes (GA added, or an official snippet removed) gets `Cache-Control: private, no-cache` and loses the origin `ETag` and `Last-Modified`: the body depends on country and `Sec-GPC`, which no `Vary` header can express, so no shared cache outside Cloudflare may store it and a browser cannot revalidate a GA copy with the origin validator after `Sec-GPC` or the country changes ([#120](https://github.com/viktorermolov/ermolov.dev/issues/120)). HTML served unchanged keeps the origin headers. A client-supplied `CF-IPCountry` header is ignored; Cloudflare sets `request.cf.country`.

This Worker is Workers Free only: no KV, D1, R2, Durable Objects, Queues, Analytics Engine, higher CPU limit, custom domains, workers.dev hostname, or preview URLs. Routes attach to the existing proxied apex and www hostnames. Deploy does not change DNS or SSL. CI checks the repository files and does not deploy the Worker or create routes. A green `site` job does not change Cloudflare.

Wrangler 4.169.1 cannot set the route fail-open flag (`request_limit_fail_open` is not in its config schema). The flag defaults to `false`. The desired value is recorded in [routes.json](../infrastructure/cloudflare/ga4-geo/routes.json) and must be applied with the API after every deploy. With the flag `true`, a request that hits the Free daily limit (100,000 requests per account, Error 1027) bypasses the Worker and is served from origin. After this follow-up is merged, that origin HTML has no gtag, so fail-open serves no GA. Before it is merged, origin HTML still contains gtag, which is today's behaviour. Inside the Worker, `ctx.passThroughOnException()` is armed before the origin fetch, and any exception during injection or removal returns the origin response already in hand. `passThroughOnException` does not cover CPU or memory limits (Error 1102). Those are not the same switch as the route flag.

The rollout below is complete: the Worker from [#111](https://github.com/viktorermolov/ermolov.dev/pull/111) is deployed, and the snippet was removed from the template together with [#110](https://github.com/viktorermolov/ermolov.dev/pull/110). The origin HTML has no gtag.

### Rollout

Workers Free only: no DNS or SSL changes. Both routes fail open. This repository's CI does not deploy the Worker. Rollback is removing the routes.

Step 1 (done). [#111](https://github.com/viktorermolov/ermolov.dev/pull/111) merged; at that point the published HTML still contained the gtag snippet.

Step 2. After that merge, deploy script `ermolov-ga4-geo` and both routes, then set fail-open before treating the deploy as finished. From the repository root, with a token that can edit Workers scripts and routes on this zone (do not print the token):

```sh
npx --yes wrangler@4.169.1 deploy --config infrastructure/cloudflare/ga4-geo/wrangler.jsonc
```

That publishes the script and attaches these routes on zone `3532291be695455e1ce46639f0a7dcb4`:

- `ermolov.dev/*`
- `www.ermolov.dev/*`

Single Redirects run before Worker routes, so a www GET/HEAD that matches `ermolov_www_canonical` is still a 301 to the apex and the Worker does not see it. The www route covers requests that rule does not match.

Wrangler 4.169.1 cannot set `request_limit_fail_open` (it is absent from the config schema, and the default is `false`). Repeat the API update after every later `wrangler deploy`. Stop if the list is not exactly those two patterns for this script.

```sh
ZONE=3532291be695455e1ce46639f0a7dcb4
API="https://api.cloudflare.com/client/v4/zones/${ZONE}/workers/routes"
curl -sS -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" "$API" \
  | jq -r '.result[] | select(.script=="ermolov-ga4-geo") | [.id,.pattern] | @tsv' \
  | while IFS="$(printf '\t')" read -r id pattern; do
      curl -sS -X PUT \
        -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" \
        -H "Content-Type: application/json" \
        "$API/${id}" \
        --data "$(jq -n --arg pattern "$pattern" --arg script "ermolov-ga4-geo" \
          '{pattern:$pattern, script:$script, request_limit_fail_open:true}')"
    done
curl -sS -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" "$API" \
  | jq '.result[] | select(.script=="ermolov-ga4-geo") | {id, pattern, script, request_limit_fail_open}'
```

Both objects must show `request_limit_fail_open: true`.

Verify with a fresh query string and user agent `ermolov-release-check/1.0 (+https://ermolov.dev)`, and repeat the same URL immediately (cache HIT):

- a US response has exactly one `https://www.googletagmanager.com/gtag/js?id=G-CV3FSD2MY4` and exactly one `gtag('config', 'G-CV3FSD2MY4')`;
- Germany (`DE`), the United Kingdom (`GB`), and Switzerland (`CH`) have no `googletagmanager.com` and no `gtag(`;
- `Sec-GPC: 1` has no gtag.

Step 3 (done). [#110](https://github.com/viktorermolov/ermolov.dev/pull/110) and the template change that removed the snippet from `layouts/partials/head.html` were merged in one window. The disclosure in #110 must be live no later than the HTML that no longer contains gtag, so do not merge this pull request before #110. Repeat the same three checks. After this step a US visitor gets the snippet only from the Worker.

If the Worker fails or a route fails open because the Free daily limit is exceeded, the origin HTML has no gtag, so no visitor gets GA4 until the Worker serves again.

### Rollback

Remove the two `ermolov-ga4-geo` routes. Leave DNS, SSL, redirect rules, header rules, and cache rules as they are.

```sh
ZONE=3532291be695455e1ce46639f0a7dcb4
API="https://api.cloudflare.com/client/v4/zones/${ZONE}/workers/routes"
curl -sS -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" "$API" \
  | jq -r '.result[] | select(.script=="ermolov-ga4-geo") | .id' \
  | while read -r id; do
      curl -sS -X DELETE -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" "$API/${id}"
    done
```

Confirm the script is gone from the route list and that a public HTML response is 200. To remove the unused script after the routes are gone:

```sh
npx --yes wrangler@4.169.1 delete ermolov-ga4-geo --config infrastructure/cloudflare/ga4-geo/wrangler.jsonc --force
```

After step 3 the origin HTML has no gtag, so removing the routes stops GA. Putting the snippet back into the template without the Worker would load GA for every visitor, including the blocked set, and is not the rollback.

## Search

The canonical sitemap is `https://ermolov.dev/sitemap.xml`. When changing metadata or routing, run the production Hugo build and `scripts/check_site.py`, then inspect the published robots, sitemap, canonical and response headers. Keep the site name consistent across the visible brand, Open Graph and structured data.

## Sitemap lastmod

`enableGitInfo = true` makes each page's `lastmod` (sitemap, `dateModified`) the author date of the last commit touching its content file. Front-matter `lastmod` is ignored for tracked files, so don't add one. The build needs a `.git` directory: without it Hugo fails (`not a git repository`) and nothing deploys. With a shallow clone it succeeds silently but every page gets the same date. CI uses `fetch-depth: 0`. After a deploy, check that `https://ermolov.dev/sitemap.xml` shows different dates per page (a failed DigitalOcean build leaves the old site up). Legal pages show their front-matter `date` as "Last updated", not the git date.

