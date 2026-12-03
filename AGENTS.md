# Agent entrypoint

Read the canonical [development standards](https://github.com/viktorermolov/dev-standards/blob/master/STANDARDS.md) at the start of work, then [CLAUDE.md](CLAUDE.md) for local technical context and owner approval gates. The filename is retained for compatibility; the guidance is platform-neutral. Exceptions require the owner’s explicit agreement with scope and reason recorded in the repository.

Paid-flow changes (Stripe links, checkout, pricing, licensing) go only into `release/<version>`; the branch merges to master and is released only after Viktor's decision; other site changes follow the normal gate.

Paid-flow paths (also listed in `.github/paid-flow-paths.txt`):

- `content/terms.md`
- `content/clipstay.md`
- `content/pagestay.md`
- `content/clipstay-refunds.md`
- `content/pagestay-refunds.md`
- `content/clipstay-privacy.md`
- `content/pagestay-privacy.md`
- `content/pagestay-alternatives.md`
- `content/clipstay-alternatives.md`
- `content/companies-house.md`
- `layouts/project/single.html`
- `layouts/partials/project-store.html`
- `layouts/partials/article-product.html`
- `layouts/partials/project-row.html`
- `layouts/_default/legal.html`
- `content/articles/why-no-account-no-analytics.md`
- `content/articles/clipboard-history-chrome.md`
- `content/articles/copied-text-and-page-notes-chrome.md`
- `content/articles/browser-notes-backup.md`
- `content/articles/clipboard-managers-manifest-v2.md`
- `content/articles/chrome-side-panel-notes.md`
- `content/articles/notes-on-a-website-chrome.md`
- `content/articles/pins-shortcuts-chrome.md`
- `.github/workflows/release-branch.yml`
- `.github/scripts/check-release-branch.sh`
- `.github/paid-flow-paths.txt`
