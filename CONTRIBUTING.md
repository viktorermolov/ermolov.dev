# Contributing

## Issues and pull requests

An issue is a reproducible bug, a new feature, or an enhancement fixable in code or docs; it closes when its PR merges to master; anything else is not an issue.

Every issue gets exactly two labels: one type (`bug`, `enhancement`, `documentation`, `question`, or `security`) and one priority (`priority: critical`, `priority: normal`, or `priority: low`). The `priority: ` prefix is required. When an issue is waiting on a decision from Арина or Viktor, also add `needs-decision` or `blocked`. Those status labels are in addition to the two main labels, not instead of them. Do not add other labels to new issues.

Use the issue forms when they apply. A documentation issue must include a `file:line` reference (for example `README.md:12`).

Every pull request must include `Fixes #N` in its description. A pull request without an issue is not accepted. Open the issue first, then the pull request.

### When work is taken

- `priority: critical` — immediately, and it goes into a fast release
- `priority: normal` — Goes into the scope of an upcoming release
- `priority: low` — when possible

### Closing an issue

- Duplicate: close with a link to the original.
- Cannot reproduce, or won't do / not planned: close with one line stating the reason.

### Security issues

This repository is public. Do not disclose details of a security issue until a fix exists. A public issue, if any, should have only a general title and a note that the details were sent separately. Send the details privately to Арина or Viktor, outside the public issue.
