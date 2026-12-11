# Testing

How to build and check the site locally, and what CI runs on pull requests and on `master`.

## Prerequisites

- Hugo extended at the version in `.hugo-version` (currently `0.166.0`)
- Node.js 22+ (syntax check of `assets/js/app.js` and Worker tests)
- Python 3.11+ (check scripts under `scripts/`)

There is no root `package.json`. The only npm project is `infrastructure/cloudflare/ga4-geo` (devDependency: `miniflare` for Worker tests).

## Local build and checks

Build into a temporary destination; do not commit `public/`.

```sh
hugo server
hugo --environment production --destination /tmp/ermolov-site
python3 scripts/check_site.py /tmp/ermolov-site
python3 scripts/check_email_obfuscation.py /tmp/ermolov-site
python3 scripts/check_security_headers.py
python3 scripts/check_canonical_redirects.py
node --check assets/js/app.js
```

Worker tests (same steps as CI):

```sh
cd infrastructure/cloudflare/ga4-geo
npm ci
cd ../../..
node --test infrastructure/cloudflare/ga4-geo/test/decision.test.js infrastructure/cloudflare/ga4-geo/test/runtime.test.js
node --check infrastructure/cloudflare/ga4-geo/src/index.js
node --check infrastructure/cloudflare/ga4-geo/src/decision.js
```

### What each script covers

| Command | Scope |
| --- | --- |
| `scripts/check_site.py <dest>` | Generated HTML: self-canonical, headings, structured data, local links and anchors, sitemap coverage, product pages, SEO rules, article aliases, the pre-rename `/notes/index.xml` feed copy; `assets/css/main.css` keeps 44 px tap targets for header, footer and standalone text links |
| `scripts/check_email_obfuscation.py <dest>` | Repository email-obfuscation definition and `mailto:` exceptions in the built pages |
| `scripts/check_security_headers.py` | Repository security-header ruleset definition (optional `--live-ruleset` compares an exported live ruleset; not used in CI) |
| `scripts/check_canonical_redirects.py` | Repository canonical-redirect ruleset definition (order and writable fields; the `ermolov_notes_to_articles` path list equals the `/notes/` article aliases) |
| `node --check assets/js/app.js` | Syntax check of the site JS |
| Worker `node --test` / `node --check` | GA4 geo Worker decision and runtime tests, plus syntax checks |

`scripts/check_live_email.py` fetches public HTML after a deploy. It is not part of CI.

## Continuous integration

### `site` (`.github/workflows/check.yml`)

Runs on pull requests and on pushes to `master`. Job id is `site` (required check name). Steps:

1. Check out with full git history (`fetch-depth: 0`; sitemap lastmod uses git)
2. Install the pinned Hugo extended binary with checksum verification
3. `hugo --environment production --destination "$RUNNER_TEMP/site"`
4. `python3 scripts/check_site.py "$RUNNER_TEMP/site"`
5. `python3 scripts/check_email_obfuscation.py "$RUNNER_TEMP/site"`
6. `python3 scripts/check_security_headers.py`
7. `python3 scripts/check_canonical_redirects.py`
8. `node --check assets/js/app.js`
9. `npm ci` in `infrastructure/cloudflare/ga4-geo`
10. Worker tests and syntax checks listed above

### `issue-link` (`.github/workflows/issue-link.yml`)

Runs on pull request events while the pull request is open. Requires the body to mention an existing issue in this repository via `Closes #N`, `Fixes #N`, or `Resolves #N` (including past-tense forms). Dependabot pull requests with the `no-issue` label skip the check.

## Before opening a pull request

Run the same production build and the `site` job steps locally. Documentation-only changes still go through these checks when CI runs; they do not change generated pages unless content or templates change.
