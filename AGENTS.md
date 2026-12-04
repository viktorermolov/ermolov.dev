# Agent rules

Rules for cloud agents working in this repository. Setup, issue labels and contribution basics for people are in [CONTRIBUTING.md](CONTRIBUTING.md). Everything in this repository (commits, issues, pull requests, page content, docs) is written in English.

## Pull requests and issues

- Every change goes through a pull request from a branch. Never push to `master` directly and never force-push.
- Open the issue first. Every pull request body must contain `Closes #N`, where `#N` is an existing issue in this repository (not a pull request). The `issue-link` check fails otherwise. Only Dependabot pull requests that carry the `no-issue` label skip it.
- Every new issue has exactly one type label and one priority label (see CONTRIBUTING.md). A documentation issue includes a `file:line` reference.
- Describe what changes and how you tested it. Use the pull request template.
- Never weaken, skip or delete a check to make a pull request pass. Do not edit anything under `.github/workflows/` unless the issue explicitly asks for it.
- Never edit the title or body of a closed or merged pull request: the edit re-runs checks.
- Never commit secrets, tokens or personal data. Keep private notes, internal discussion and strategy out of the repository, issues and pull requests.

## Merge gate

- A pull request merges only with QA PASS at the head SHA plus green CI (the required `site` check). A new commit voids the PASS, and a green CI run alone is not a PASS.
- `master` must stay green, and a merge to `master` deploys the site through the hosting platform.
- Site changes (layouts, assets, templates, configuration, product or legal pages, infrastructure) also need release approval before they merge to `master`, in addition to the merge gate.
- Articles (files under `content/articles/`) and documentation-only pull requests merge on the merge gate alone.

## Build and checks

- Hugo is pinned in `.hugo-version`; use that version locally. Do not change it unless the issue asks for it.
- The `site` check builds the site in production mode and runs the scripts in `scripts/` (page, email-obfuscation, security-header and canonical-redirect checks), a syntax check of `assets/js/app.js` and the tests of the Worker under `infrastructure/cloudflare/ga4-geo`. Run the same steps locally before opening the pull request.
