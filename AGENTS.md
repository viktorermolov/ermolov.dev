# Agent entrypoint

Read the canonical [development standards](https://github.com/viktorermolov/dev-standards/blob/master/STANDARDS.md) at the start of work, then [CLAUDE.md](CLAUDE.md) for local technical context and owner approval gates. The filename is retained for compatibility; the guidance is platform-neutral. Exceptions require the owner’s explicit agreement with scope and reason recorded in the repository.

Product changes go to release/*; release/* merges to master only after release approval; only documentation edits go straight to master.

A `process: ` title skips the issue-link requirement and the release-branch paid-flow gate only when every changed file matches `.github/process-allowlist.txt` (`*.md`, `docs/**`, and non-executable `.github` templates) and none is a product/paid-flow path, workflow, or gate/checker file. Mixed, product, workflow, or gate diffs still need `Closes #N` and `release/*`.

Paid-flow paths (also listed in `.github/paid-flow-paths.txt`) are product changes for this rule:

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
- `.github/workflows/issue-link.yml`
- `.github/scripts/check-release-branch.sh`
- `.github/scripts/check-process-only.sh`
- `.github/scripts/process-path-lib.sh`
- `.github/scripts/materialize-gate.sh`
- `.github/scripts/test-process-only.sh`
- `.github/paid-flow-paths.txt`
- `.github/process-allowlist.txt`
