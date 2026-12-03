#!/usr/bin/env bash
# Copy gate scripts and lists from BASE_SHA into DEST_DIR. If a path is missing
# on the base tree, fall back to the workspace copy and print that it did.
# Env: BASE_SHA DEST_DIR; optional WORKSPACE_ROOT (defaults to repo root).
set -euo pipefail

BASE_SHA="${BASE_SHA:?BASE_SHA is required}"
DEST_DIR="${DEST_DIR:?DEST_DIR is required}"
# Prefer an explicit workspace, then the Actions workspace, then the git root.
# Do not derive the root from this script's location: the script may have been
# copied into a temp dir after materializing from base.
ROOT="${WORKSPACE_ROOT:-${GITHUB_WORKSPACE:-$(git rev-parse --show-toplevel)}}"

mkdir -p "$DEST_DIR/scripts"

materialize() {
  local repo_path="$1"
  local dest="$2"
  if git cat-file -e "${BASE_SHA}:${repo_path}" 2>/dev/null; then
    git show "${BASE_SHA}:${repo_path}" >"$dest"
    echo "Using ${repo_path} from base ${BASE_SHA}"
  else
    cp "$ROOT/$repo_path" "$dest"
    echo "Base lacks ${repo_path}; bootstrapping from the pull request copy"
  fi
}

materialize ".github/process-allowlist.txt" "$DEST_DIR/process-allowlist.txt"
materialize ".github/paid-flow-paths.txt" "$DEST_DIR/paid-flow-paths.txt"
materialize ".github/scripts/process-path-lib.sh" "$DEST_DIR/scripts/process-path-lib.sh"
materialize ".github/scripts/check-process-only.sh" "$DEST_DIR/scripts/check-process-only.sh"
materialize ".github/scripts/check-release-branch.sh" "$DEST_DIR/scripts/check-release-branch.sh"
materialize ".github/scripts/test-process-only.sh" "$DEST_DIR/scripts/test-process-only.sh"
chmod +x "$DEST_DIR/scripts/"*.sh
