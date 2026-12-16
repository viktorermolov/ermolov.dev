# Agent rules

Rules for working in this repository. Everything in this repository (commits, issues, pull requests, page content, docs) is written in English.

## Issues

An issue is a reproducible bug, a new feature, or an enhancement fixable in code or docs; it closes when its pull request merges to `master`; anything else is not an issue.

Every issue gets exactly two labels: one type (`bug`, `enhancement`, `documentation`, `question`, or `security`) and one priority (`priority: critical`, `priority: normal`, or `priority: low`). The `priority: ` prefix is required. When an issue is waiting on an owner decision, also add `needs-decision` or `blocked`. Those status labels are in addition to the two main labels, not instead of them. Do not add other labels to new issues.

Use the issue forms when they apply. A documentation issue must include a `file:line` reference (for example `README.md:12`).

Priority when work is taken:

- `priority: critical` — immediately, and it goes into a fast release
- `priority: normal` — goes into the scope of an upcoming release
- `priority: low` — when possible

Closing an issue:

- Duplicate: close with a link to the original.
- Cannot reproduce, or won't do / not planned: close with one line stating the reason.

### Security issues

This repository is public. Do not disclose details of a security issue until a fix exists. A public issue, if any, should have only a general title and a note that the details were sent separately. Send the details privately to the owner, outside the public issue.

## Pull requests and branches

- Open the issue first, then the pull request. Every change goes through a pull request from a branch. Never push to `master` directly and never force-push.
- Before proposing a change or starting a task, check the current code and data yourself. Another agent's explanation, a handoff or an issue is a claim to verify, not a fact to build on.
- Every pull request body must contain `Closes #N`, where `#N` is an existing issue in this repository (not a pull request). The `issue-link` check fails otherwise. Only Dependabot pull requests that carry the `no-issue` label skip it.
- Describe what changes and how you tested it. Use the pull request template.
- Never weaken, skip or delete a check to make a pull request pass. Do not edit anything under `.github/workflows/` unless the issue explicitly asks for it.
- Never edit the title or body of a closed or merged pull request: the edit re-runs checks.
- Never commit secrets, tokens or personal data. Keep private notes, internal discussion and strategy out of the repository, issues and pull requests.
- Branches must not pile up. After a pull request lands in `master`, its head branch is deleted. The repository setting **Automatically delete head branches** (`delete_branch_on_merge`) is on.

## Merge gate

- A pull request merges only with QA PASS at the head SHA plus green CI (the required `site` check). A new commit voids the PASS, and a green CI run alone is not a PASS.
- `master` must stay green, and a merge to `master` deploys the site through the hosting platform.
- Merge a branch only when all work on it is finished and has passed this gate. Never merge it, or propose merging it, while work or fixes on it are still in progress.
- Report work as done only after checking the merged result itself, including production after the deploy, not on CI status or another agent's report.
- Every pull request merges on the merge gate alone; no merge or release approval from Viktor is needed. Separately, articles and other copy or positioning under Viktor's name need his approval of the text before merge (see CLAUDE.md).

## Build and checks

- Hugo is pinned in `.hugo-version`; use that version locally. Do not change it unless the issue asks for it.
- The `site` check builds the site in production mode and runs the scripts in `scripts/` (page, email-obfuscation, security-header and canonical-redirect checks), a syntax check of `assets/js/app.js` and the tests of the Worker under `infrastructure/cloudflare/ga4-geo`. Run the same steps locally before opening the pull request. See [TESTING.md](TESTING.md).
