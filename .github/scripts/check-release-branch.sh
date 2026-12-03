#!/usr/bin/env bash
# Fail when a PR into master changes paid-flow paths from a non-release/* head.
# Intended inputs (env or argv): BASE_SHA, HEAD_SHA, HEAD_REF, PR_TITLE.
# PAID_FLOW_PATHS_FILE / PROCESS_ALLOWLIST_FILE may point at files from the base tree.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
PATHS_FILE="${PAID_FLOW_PATHS_FILE:-$ROOT/.github/paid-flow-paths.txt}"
PROCESS_ALLOWLIST_FILE="${PROCESS_ALLOWLIST_FILE:-$ROOT/.github/process-allowlist.txt}"
# shellcheck source=/dev/null
source "${PROCESS_PATH_LIB:-$SCRIPT_DIR/process-path-lib.sh}"

if [[ $# -ge 3 ]]; then
  BASE_SHA="$1"
  HEAD_SHA="$2"
  HEAD_REF="$3"
else
  BASE_SHA="${BASE_SHA:-}"
  HEAD_SHA="${HEAD_SHA:-}"
  HEAD_REF="${HEAD_REF:-}"
fi
PR_TITLE="${PR_TITLE:-}"

if [[ -z "$BASE_SHA" || -z "$HEAD_SHA" || -z "$HEAD_REF" ]]; then
  echo "usage: BASE_SHA HEAD_SHA HEAD_REF required (argv or env)" >&2
  exit 2
fi

PAID_FLOW_PATHS_FILE="$PATHS_FILE"
load_paid_flow_paths
load_process_allowlist

# release/<version> heads are allowed to change paid-flow paths.
if [[ "$HEAD_REF" == release/* ]]; then
  echo "Head ref starts with release/; paid-flow gate skipped."
  exit 0
fi

mapfile -t CHANGED < <(
  git diff --name-only --no-renames "${BASE_SHA}...${HEAD_SHA}"
)

if [[ ${#CHANGED[@]} -eq 0 ]]; then
  echo "No changed files between ${BASE_SHA} and ${HEAD_SHA}."
  exit 0
fi

# Scoped process: exemption — only when every changed file is docs/process and
# none is a paid-flow/product path.
if [[ "$PR_TITLE" == process:\ * ]] && is_process_only_change CHANGED; then
  echo "process: title with docs/process-only changes; release-branch gate skipped."
  exit 0
fi

# Gate files did not exist on master before this check landed; allow their first
# addition so the introducing PR can merge. After that, base has them and edits
# require release/* (unless a scoped process: exemption applies above).
is_new_gate_introduction() {
  local file="$1"
  case "$file" in
    .github/workflows/release-branch.yml|\
    .github/workflows/issue-link.yml|\
    .github/scripts/check-release-branch.sh|\
    .github/scripts/check-process-only.sh|\
    .github/scripts/process-path-lib.sh|\
    .github/scripts/materialize-gate.sh|\
    .github/scripts/test-process-only.sh|\
    .github/paid-flow-paths.txt|\
    .github/process-allowlist.txt)
      if git cat-file -e "${BASE_SHA}:${file}" 2>/dev/null; then
        return 1
      fi
      return 0
      ;;
    *)
      return 1
      ;;
  esac
}

OFFENDING=()
for file in "${CHANGED[@]}"; do
  if is_paid_flow_path "$file"; then
    if is_new_gate_introduction "$file"; then
      echo "Allowing first introduction of gate file: $file"
      continue
    fi
    OFFENDING+=("$file")
  fi
done

if [[ ${#OFFENDING[@]} -eq 0 ]]; then
  echo "No paid-flow paths changed; release-branch gate passed."
  exit 0
fi

echo "Paid-flow paths may only change on release/<version> branches." >&2
echo "Head ref does not start with release/, and these paid-flow files changed:" >&2
printf '  %s\n' "${OFFENDING[@]}" >&2
echo "Move this work onto a release/<version> branch, or drop the paid-flow edits." >&2
exit 1
