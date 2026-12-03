#!/usr/bin/env bash
# Unit tests for scoped process: exemption matching.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
# shellcheck source=/dev/null
source "$SCRIPT_DIR/process-path-lib.sh"

PROCESS_ALLOWLIST_FILE="${PROCESS_ALLOWLIST_FILE:-$ROOT/.github/process-allowlist.txt}"
PAID_FLOW_PATHS_FILE="${PAID_FLOW_PATHS_FILE:-$ROOT/.github/paid-flow-paths.txt}"
load_process_allowlist
load_paid_flow_paths

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

assert_process_only() {
  local label="$1"
  shift
  local -a files=("$@")
  if ! is_process_only_change files; then
    fail "$label: expected process-only, got deny. files: ${files[*]}"
  fi
  echo "ok: $label"
}

assert_not_process_only() {
  local label="$1"
  shift
  local -a files=("$@")
  if is_process_only_change files; then
    fail "$label: expected deny, got process-only. files: ${files[*]}"
  fi
  echo "ok: $label"
}

assert_process_only "docs markdown only" README.md docs/guide.md CONTRIBUTING.md AGENTS.md
assert_process_only "issue template only" .github/ISSUE_TEMPLATE/bug.yml .github/PULL_REQUEST_TEMPLATE.md
assert_process_only "dependabot config only" .github/dependabot.yml
assert_process_only "workflow-only process PR" .github/workflows/check.yml .github/workflows/issue-link.yml
assert_process_only "gate scripts and lists" \
  .github/scripts/process-path-lib.sh \
  .github/scripts/check-release-branch.sh \
  .github/process-allowlist.txt \
  .github/paid-flow-paths.txt
assert_process_only "mixed docs + workflow" README.md .github/workflows/release-branch.yml

assert_not_process_only "paid-flow product path" content/clipstay.md
assert_not_process_only "process PR with a product file" README.md content/clipstay.md
assert_not_process_only "workflow + product paid-flow" .github/workflows/check.yml content/terms.md
assert_not_process_only "runtime source file" assets/js/app.js
assert_not_process_only "mixed docs + runtime" docs/guide.md scripts/check_site.py
assert_not_process_only "layout product path" layouts/project/single.html

echo "All process-only tests passed."
