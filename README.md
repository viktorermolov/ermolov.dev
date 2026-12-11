# ermolov.dev

The website of Viktor Ermolov, an independent developer who builds and maintains small software products: Chrome extensions, an MCP server for AI agents and an Apify actor. It shows the products and hosts their pages (description, support, privacy policy). Hugo builds a static site; GitHub `master` deploys through DigitalOcean App Platform.

## Develop and check

Use Hugo **0.166.0** (`.hugo-version`), Node.js 22+ and Python 3.11+.

```sh
hugo server
hugo --environment production --destination /tmp/ermolov-site
python3 scripts/check_site.py /tmp/ermolov-site
node --check assets/js/app.js
```

## Structure

- `content/`: product pages (one markdown file per product, `type: project`), the Clipstay and Pagestay privacy, refund and alternatives pages, and the site-wide privacy policy and Terms of Sale. Articles go in `content/articles/` and are published; the homepage Articles section appears when at least one published article exists. That section's RSS feed is `/articles/index.xml`. Old `/notes/<slug>/` paths stay as aliases that refresh to the matching article. The edge also returns a 301 for them (`ermolov_notes_to_articles`).
- `layouts/`, `assets/`, `static/`: Hugo templates, CSS, browser JS, fonts, images.
- `config.toml`: public site information, Cloudflare analytics token and GA4 measurement ID (not credentials).
- `scripts/check_site.py`: checks the generated site (links, SEO, structured data, project pages), including that old `/notes/` aliases still redirect.
- `docs/`: operations notes (Cloudflare edge rules and the GA4 geo Worker) and dated release records. `infrastructure/cloudflare/ga4-geo/`: the GA4 geo Worker and its tests. Full check list: [TESTING.md](TESTING.md).

## Add a product

1. Copy `content/clipstay.md` to `content/<slug>.md` and edit the front matter.
2. Put the icon in `static/img/<slug>/` and product screenshots in `assets/img/<slug>/` (Hugo builds `srcset` widths from those masters).
3. Keep `status: pending-review` until the product is published; the site shows "Coming soon" until it is `live`.
4. Build and run `scripts/check_site.py`.

A product with no Chrome Web Store listing and no GitHub repository sets `store`, `storeURL` and `ctaLabel` instead of `github` and `articleURL`. `storeURL` is the public listing, including its UTM parameters; the templates use that URL as written.

Fonts: Bricolage Grotesque and Newsreader (SIL Open Font License; licenses in `static/fonts/`).
