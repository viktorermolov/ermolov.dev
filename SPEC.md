# Site specification

Current shipped state of [ermolov.dev](https://ermolov.dev/). This document describes what exists in the repository, not planned work.

## Overview

Static product site built with Hugo. English only (`locale = "en-US"`, `language = "en"` in `config.toml`). Taxonomies and term pages are disabled. The homepage outputs HTML only; the Articles section also outputs RSS at `/articles/index.xml`. Public site metadata (brand, author, contact links, analytics tokens) lives in `config.toml`.

## Content model

### Products (`type: project`)

One markdown file per product under `content/`, listed on the homepage sorted by `weight`. Current products:

| Product | Path | Notes |
| --- | --- | --- |
| Clipstay | `/clipstay/` | Chrome extension; `schemaType: SoftwareApplication`; status `live` |
| Pagestay | `/pagestay/` | Chrome extension; `schemaType: SoftwareApplication`; status `live` |
| Workspace MCP | `/workspace-mcp/` | Open-source MCP server; `layout: source`; `schemaType: WebPage` |
| UK Companies House | `/companies-house/` | Apify actor; `schemaType: WebPage`; status `live` |

Product status values are `pending-review`, `live`, or `archived`. Products that are not `live` show a status chip: `archived` shows "Archived", and `pending-review` (and any other non-live status) shows a coming-soon chip with no store link. Icons live under `static/img/<slug>/`; screenshot masters for responsive `srcset` live under `assets/img/<slug>/`.

### Product companion pages

Legal-layout pages with fixed URLs:

- `/clipstay/privacy/`, `/clipstay/refunds/`, `/clipstay/alternatives/`
- `/pagestay/privacy/`, `/pagestay/refunds/`, `/pagestay/alternatives/`
- `/privacy/` (site privacy policy)
- `/terms/` (terms of sale for Clipstay Pro and Pagestay Pro)

`/clipstay/privacy/` is a stable address used by the Chrome Web Store listing.

### Articles

Published under `content/articles/`. List page `/articles/`, single pages `/articles/<slug>/`, RSS feed `/articles/index.xml`. Old `/notes/<slug>/` paths remain as aliases that refresh to the matching article. The edge also returns a 301 for them (`ermolov_notes_to_articles`). Three retired service-era note paths redirect to the homepage (Hugo aliases on `content/_index.md` plus Cloudflare rules). The homepage Articles section and header/footer Articles links appear when at least one published article exists.

### Other generated pages

- Homepage `/`
- Shared `404` document
- `robots.txt` and `sitemap.xml` (git lastmod via `enableGitInfo`)

## Templates and assets

Active layouts under `layouts/`:

- `_default/baseof.html` — document shell
- `_default/legal.html` — legal / companion pages (`schemaType: WebPage`)
- `index.html` — homepage (hero, products, latest articles when present, contact)
- `project/single.html` — Chrome Web Store–style product pages
- `project/source.html` — source / non-store product pages (Workspace MCP)
- `articles/list.html`, `articles/single.html`
- `404.html`, `robots.txt`, `alias.html`
- Partials for head (SEO, JSON-LD, theme init, Cloudflare Web Analytics beacon), header, footer, project rows, responsive shots

Custom CSS is `assets/css/main.css` (Hugo Pipes). Client JS is `assets/js/app.js` (theme toggle and optional copy-address). Fonts are self-hosted under `static/fonts/` (Bricolage Grotesque, Newsreader). Light/dark theming uses CSS custom properties on `:root[data-theme]`; default theme is light; accent palette is blue.

The Hugo templates do not emit Google Analytics. `infrastructure/cloudflare/ga4-geo` injects the official GA4 snippet by geography and strips it for `Sec-GPC: 1` or an unknown country.

## Build and deploy

- Hugo version pinned in `.hugo-version` (currently `0.166.0`, extended).
- Local production build: `hugo --environment production --destination <dir>`. `public/` is gitignored and never committed.
- **Hosting and deploy path:** an approved merge to GitHub `master` triggers DigitalOcean App Platform automatically. DigitalOcean builds the static site with Hugo and serves it as the origin; visitor traffic to `ermolov.dev` goes through Cloudflare. No Raspberry Pi, Hermes, or other agent is part of the deployment path.
- GitHub Actions workflow `.github/workflows/check.yml` (job id `site`) validates the build on pull requests and pushes to `master`; it does not deploy the site or change Cloudflare. Check DigitalOcean App Platform for the deployed source commit; a green CI run or a successful request to the public site does not prove which commit is live.

## Edge infrastructure (repository definitions)

Under `infrastructure/cloudflare/`:

- `canonical-redirects.json` — apex/www canonical redirects, retired notes paths, renamed notes articles, trailing-slash rules
- `security-headers.json` — static security response headers
- `email-obfuscation.json` — Cloudflare email obfuscation setting and `mailto:` exceptions
- `ga4-geo/` — Workers Free geo gate for the GA4 snippet (`wrangler.jsonc`, routes, Node tests)

`docs/OPERATIONS.md` records live Cloudflare resource identifiers and operational checks. CI validates the repository JSON and Worker tests; it does not deploy edge changes.
