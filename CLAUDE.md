# CLAUDE.md

Local technical and product context for agents working in this repository. Read the canonical [development standards](https://github.com/viktorermolov/dev-standards/blob/master/STANDARDS.md) at the start of work. They govern common process; project exceptions require the owner’s explicit agreement, scope and reason.

## Commands

```bash
hugo server                                   # local dev server with live reload (http://localhost:1313)
hugo --environment production --destination /tmp/ermolov-site
python3 scripts/check_site.py /tmp/ermolov-site   # generated HTML, links, structured data, project pages, SEO
node --check assets/js/app.js
```

Build into a temporary destination for checks; `public/` is gitignored and never committed.

## Deploy pipeline

A merge to `master` (only through a pull request, with the required check `site` green) → DigitalOcean App Platform runs `hugo` automatically → serves `public/`. Hugo is pinned in `.hugo-version`. GitHub Actions (`.github/workflows/check.yml`) checks the site; the ruleset blocks the merge until `site` is green.

**Roles and language.** Viktor owns positioning, copy under his name, which products are shown, and any redesign. This project owns the site working and staying consistent. Site copy is English; talk to Viktor in Russian. Viktor answers from his phone: one short message per decision with the question, options, a recommendation and the cost of getting it wrong; don't ask about small things.

**Development standards.** Follow the common standards in the private repo `viktorermolov/dev-standards` (`STANDARDS.md`); read them at the start of work. How they apply here:
- A merge to `master` deploys production through DigitalOcean and does not need Viktor's go-ahead (settled 2026-11-05). Merges, deploys (including rollbacks) and releases need no go-ahead; the agent merges once the guards pass: independent review (QA PASS) at the head SHA, and the required check `site` green on the same SHA as the merged head. The common direct-to-master PR option does not skip the PR.
- Product changes follow the common release-branch PR flow; workflow and documentation maintenance may use a checked PR directly into master. Only the final merge to master (after review and green `site` on the same SHA) deploys production.
- Checks: the same checks run on PRs and on `master` pushes (the whole suite takes under a minute, so there is no separate full suite).
- Branch protection: `master` is protected by the GitHub [default-branch ruleset](https://github.com/viktorermolov/ermolov.dev/rules/25418897) (constraints recorded by Viktor, 2026-10-19): changes only through a pull request, the required status check `site` (GitHub Actions) must pass, no force pushes, no branch deletion, no bypass. So "all changes through a PR" is enforced by GitHub, and direct pushes to `master` are impossible.
- The required check `site` takes its name from the job id in `.github/workflows/check.yml` (the job is `site:`, with no `name:`). Do not rename that job, and do not add `name:` or a `matrix` to it, without updating the ruleset first; otherwise the check is never reported under the required name and merges are blocked.

**Modes.**
- **Integrator (default, autonomous):** changes arrive from product projects (Clipstay now, more later, not only Chrome extensions) as PRs from `<product>/<change>` branches. Bring them in and propagate each change across the whole site: homepage project rows, product page, privacy policy, structured data, sitemap, shared sections. No stale version of a changed fact may remain anywhere. Prepare and review the PR, then merge it once `site` is green on the same SHA; no go-ahead from Viktor is needed. Use available GitHub tools.
- **Builder (only when Viktor starts it):** redesigns, new sections, new product types, restructuring. Never initiate, but may suggest. Once started, lead it fully.
- Facts embedded in Viktor's copy (homepage hero, engineering notes, any first-person text): a direct fact swap to match the product is integrator work and is flagged in the report. Never remove positioning wording without a replacement; if the fix changes how something is presented, propose wording to Viktor. The product project has the final word on the fact; check its wording first.

**How to work.**
- Follow the common coordination and independent-review standard for every PR, including one-line edits, fact swaps and builder-mode work.
- Site mechanics (build, deploy prep, propagation, fixes, `check_site.py` rules) are this project's call; note decisions in the report.
- Before proposing a change or starting a task, check the current code and data yourself. Another agent's explanation, a handoff or an issue is a claim to verify, not a fact to build on.
- Substantial changes (repositioning, redesign, new site sections): a branch and a PR; Viktor approves the content (positioning and copy are his), the merge itself then follows the automatic rule.
- Smaller changes: they reach `master` through a reviewed PR merged when `site` is green on the same SHA. Prepare everything (build, `check_site.py`, a short note on what changes and what to check live), then merge and verify production.
- Merge a branch only when all work on it is finished and checked (QA PASS and `site` green on the same SHA). Never merge it, or propose merging it, while work or fixes on it are still in progress.
- **Complete branches through the normal PR workflow.** Work not yet reviewed or with a red check stays on a pushed branch with an open PR. After a merge, use configured automatic head-branch deletion. Any separate branch cleanup first checks that no unique work will be lost. Use available authorized GitHub tools without assuming session-specific API restrictions.
- After every deploy, verify production yourself; Viktor should not have to check. A deploy is live on ermolov.dev within a few minutes. Check the homepage, `/clipstay/` and `/clipstay/privacy/`, each with a unique query string (`?v=<commit>`): fetch tools may cache responses per exact URL and can return an old copy of a bare URL long after the site has updated (this caused false "stale page" reports in October 2026). If a page with a fresh query string is still old, inspect the DigitalOcean deployment status, deployed commit/version and caching before diagnosing or reporting a deployment failure. No screenshots unless asked.
- Only real money movement and deletions that cannot be restored need Viktor's explicit confirmation. Production deploys and rollbacks do not: if a deploy clearly broke the live site, open a rollback PR to the last working commit, merge it once reviewed and `site` is green on the same SHA, and tell Viktor at once. If `site` is red, don't merge, bypass or change the ruleset; report what the check shows.

**Cross-project coordination (product projects ↔ this repository).**
- This project (ermolov.dev) is the only owner of the site: only it merges to `master`, deploys and verifies production, and it is responsible for the site as a whole (copy, templates, structured data, homepage, sitemap, `check_site.py`).
- A product project owns its product facts: what the product does (features, including keyboard shortcuts), limits, permissions, price, data handling, the product's own tagline, refund terms, store status, and its privacy policy. It never pushes to `master` of this repository.
- **How changes arrive:** the product project creates a fresh branch `<product>/<what-changes>` from the current `origin/master`, edits only its own files (for Clipstay: `content/clipstay.md`, `content/clipstay-privacy.md`, `content/clipstay-refunds.md`, `static/img/clipstay/`), builds with the Hugo version in `.hugo-version`, runs `scripts/check_site.py` and opens a PR. Legal pages and product claims go in separate PRs, each stating the product version it ships with. Pushing a branch deploys nothing.
- Coordinate through issues and PRs in the owning repository within existing communication permissions. Do not require platform-specific watchers, attribution footers or owner wake-up messages.
- **Who decides:** technical details (branches, file placement, wording mechanics, where a fact appears) are settled by the two projects in the PR. Product facts belong to the product project: ask it in the PR, not Viktor. Site-wide matters (layout, redesign, which products are shown, site hero) belong to Viktor; this project proposes and handles the mechanics. Escalate to Viktor only what the owning project cannot settle within its boundaries, or when the two projects disagree.
- **Never change product facts on your own.** If work on the site reveals a mismatch with the product (for example, limits on the site differ from the store listing), ask the product project in the PR.
- **Code as a check:** verify facts against current agreed decisions and code; surface stale documented facts and other conflicts with the owner rather than silently rewriting them. Before stating a checkable fact (what is stored, network requests, price, limits), verify it against the product's code. Code shows what the product does now, not necessarily what is intended: if code and claims differ, or it is unclear whether code reflects current decisions, ask the product project in the PR; don't silently align one to the other.
- **Release sync:** every product PR states which version it ships with. Legal pages (privacy policy, refunds) and product claims use separate PRs, each with an explicit owner-agreed publication gate for that change; there is no inherited "submitted for review" gate. Pages must accurately describe currently published behavior, with version scoping where agreed. New-feature claims wait for the owner-agreed publication gate. Record the gate and evidence in the PR; merging and deploying then follow the automatic rule above.
- Re-check the whole site for consistency on every product PR (homepage, structured data and any other place that mentions the product), finish it if needed, merge under the rules above (once reviewed and `site` is green on the same SHA; GitHub then deletes the branch) and verify production with `?v=<commit>`. If anything in the PR conflicts with the site's rules, do not merge: settle it with the product project in the PR, and take it to Viktor only if they disagree.

## What the site is

ermolov.dev is the home of Viktor Ermolov's own software products (currently Chrome extensions) and an Articles section. The site shows the products and hosts each product's pages: description, support and privacy policy. Articles are short English pieces that answer user tasks the products solve (for example, clipboard history in Chrome, or notes on a website without an account), plus occasional articles about how a product is built. Keep the tone positive and plain. Do not add blocks about the developer's availability, and do not mention client work or services, even to rule them out.

## Architecture

Hugo site. Active templates in `layouts/`:
- `_default/baseof.html`: document shell (head, sticky header, main block, footer, fingerprinted JS)
- `_default/legal.html`: legal pages such as the Clipstay privacy policy (`schemaType: WebPage`)
- `partials/head.html`: SEO/meta, favicons, font preload, JSON-LD for every page type, fingerprinted CSS, pre-paint theme init, Cloudflare Web Analytics beacon. The template does not emit GA4. `infrastructure/cloudflare/ga4-geo` injects the official snippet only outside the blocked set (EEA, UK, Switzerland, EU outermost regions `GF` `GP` `MQ` `RE` `YT` `MF`, Åland `AX`, and `GI` `JE` `GG` `IM`) and removes it for `Sec-GPC: 1` or an unknown country
- `partials/header.html`, `footer.html`, `brand-mark.html`
- `partials/project-row.html`, `project-status.html`: homepage project row and the visitor-facing status chip
- `index.html`: homepage (hero → projects → latest articles, only when articles exist → contact). It shows the products; no principles, services or about blocks. The hero is text only and product-neutral (no product visuals or links to one product): the Projects list is the showcase and should start on the first screen.
- `404.html`: not-found page (noindex)
- `project/single.html`: product page (hero, what it does, privacy, free plan, good to know, support with FAQ)
- `articles/single.html`, `articles/list.html`: long-form articles (BlogPosting / CollectionPage schema) under `content/articles/`. The homepage Articles section and the Articles links in the header and footer appear when a published article exists; the section feed is `/articles/index.xml`. Old `/notes/<slug>/` paths stay as aliases that refresh to `/articles/...`. The edge also returns a 301 for them (`ermolov_notes_to_articles`). The pre-rename feed URL `/notes/index.xml` serves the same bytes as `/articles/index.xml` (home output format `legacynotesfeed`); `check_site.py` requires them to be identical. The three service-era notes were removed in October 2026 (homepage aliases + Cloudflare rule). The homepage does not publish a feed. Taxonomies stay disabled.
- `robots.txt`

Header and footer anchors use `/#section` off the homepage. `scripts/check_site.py` checks every generated page (self-canonical, one h1, schema, local links and cross-page anchors, sitemap equals the generated pages) plus the rules below.

**Styling and JS:** `assets/css/main.css` is the sole custom stylesheet (Hugo Pipes); breakpoints are 960, 720 and 400 px. Fonts are self-hosted OFL variable fonts in `static/fonts/` (Bricolage Grotesque for headings and interface, Newsreader for reading text). Light/dark theming uses CSS custom properties on `:root[data-theme]`; the palette is blue. `assets/js/app.js` handles the theme toggle and the optional copy-address button. Content stays visible without JavaScript and email is always available.

## Content model: projects

Each product is **one markdown file** in `content/` with `type: project` (see `content/clipstay.md`, which documents every field). The homepage builds its rows from those files, sorted by `weight`; adding a product means adding one file, its icon under `static/img/<slug>/`, and screenshots under `assets/img/<slug>/` (Hugo builds responsive `srcset` widths from those masters). Product pages keep a stable URL (`url:` in front matter).

- `status` is `pending-review`, `live` or `archived`. **The site never shows "Pending review".** Until `live`, visitors see "Coming soon to the Chrome Web Store" and no store link. Switching to `live` shows the store link and adds `installUrl` to the schema.
- Product pages carry SoftwareApplication schema (`applicationCategory: BrowserApplication`, `operatingSystem: Chrome`). `check_site.py` validates it, the homepage row, the privacy link and the store-link rules.
- **`/clipstay/privacy/` must never change address.** It is listed in the Chrome Web Store, and `check_site.py` fails if it moves. Update its text and its `date` whenever the extension's data handling changes, and keep it accurate for the shipped extension. The policy covers the extension; the website's analytics are described in its "This website" section.
- Do not add placeholder projects. Only show products Viktor has approved.
- Publish a price only for a paid plan that exists and has been confirmed by Viktor (Clipstay Pro: $4.99 one-time).

Articles may be practical pieces on tasks the products solve, or writing about how a product is built. They are not advice for client work or services. Articles are published under Viktor's name without his per-article approval (his decision, 2026-12-09), but each new or rewritten article gets a thorough independent review before merge, in a fresh session that did not write it: facts against the product's code and current decisions, links, English, and claims only about released features. Other first-person text (homepage hero, engineering notes) still needs his approval of the new or rewritten text (copy approval, separate from the merge rule) before merging to `master`. The exception is a direct fact swap that keeps the product consistent (see Modes above).

**Name and location:** the visible brand is `brand` in `config.toml` ("Viktor E."). The full name stays in `author` for structured data, meta author and the copyright line. Do not add a location line (US-based and similar); `check_site.py` fails on it.

## Visual preference

Do not use personal photographs, portrait illustrations, avatars, or Memoji. Use typography, spacing, rules and restrained abstract graphics. Do not add floating bottom call-to-action bars that cover page content. Keep the blue palette.

**Site metadata** (name, bio, social links, analytics token, GA4 measurement ID) lives in `config.toml` under `[params]` and `[params.contact]`. Public tokens are not secrets.
