#!/usr/bin/env bash
# Exit 0 when a process: title PR changes only docs/process paths (not paid-flow).
# Exit 1 when the process: exemption does not apply.
# Env: BASE_SHA HEAD_SHA PR_TITLE; PROCESS_ALLOWLIST_FILE; PAID_FLOW_PATHS_FILE.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${PROCESS_PATH_LIB:-$SCRIPT_DIR/process-path-lib.sh}"

BASE_SHA="${BASE_SHA:-}"
HEAD_SHA="${HEAD_SHA:-}"
PR_TITLE="${PR_TITLE:-}"

if [[ -z "$BASE_SHA" || -z "$HEAD_SHA" ]]; then
  echo "BASE_SHA and HEAD_SHA are required" >&2
  exit 2
fi

if [[ ! "$PR_TITLE" == process:\ * ]]; then
  echo "Title does not start with process:; process-only exemption does not apply."
  exit 1
fi

load_process_allowlist
load_paid_flow_paths

mapfile -t CHANGED < <(
  git diff --name-only --no-renames "${BASE_SHA}...${HEAD_SHA}"
)

if is_process_only_change CHANGED; then
  echo "process: title with docs/process-only changes; exemption applies."
  exit 0
fi

echo "process: title is set, but the diff is not docs/process-only (or includes paid-flow paths)." >&2
echo "Changed files:" >&2
printf '  %s\n' "${CHANGED[@]}" >&2
exit 1
