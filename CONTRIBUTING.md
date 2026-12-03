# Contributing

## Issues and pull requests

An issue is a reproducible bug, a new feature, or an enhancement fixable in code or docs; it closes when its PR merges to master; anything else is not an issue.

Every issue gets exactly two labels: one type (`bug`, `enhancement`, `documentation`, `question`, or `security`) and one priority (`priority: critical`, `priority: normal`, or `priority: low`). The `priority: ` prefix is required. When an issue is waiting on a decision, also add `needs-decision` or `blocked`. Those status labels are in addition to the two main labels, not instead of them. Do not add other labels to new issues.

Use the issue forms when they apply. A documentation issue must include a `file:line` reference (for example `README.md:12`).

Every pull request must include `Closes #N` (or `Fixes #N` / `Resolves #N`) in its description, except process and rule PRs whose title starts with `process: ` and whose diff is only docs/process paths (see `.github/process-allowlist.txt`: `*.md`, `docs/**`, and non-executable `.github` templates such as `ISSUE_TEMPLATE/**`) with no product/paid-flow paths and no workflow or gate/checker files. Those carry no issue. A pull request that changes a product/paid-flow path, a workflow, or a gate script still needs `Closes #N` and the release-branch rule, even with a `process: ` title. Open the issue first when one is required, then the pull request.

### When work is taken

- `priority: critical` — immediately, and it goes into a fast release
- `priority: normal` — Goes into the scope of an upcoming release
- `priority: low` — when possible

### Closing an issue

- Duplicate: close with a link to the original.
- Cannot reproduce, or won't do / not planned: close with one line stating the reason.

### Security issues

This repository is public. Do not disclose details of a security issue until a fix exists. A public issue, if any, should have only a general title and a note that the details were sent separately. Send the details privately outside the public issue.

## Release branch

Product changes go to release/*; release/* merges to master only after release approval; only documentation edits go straight to master.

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
