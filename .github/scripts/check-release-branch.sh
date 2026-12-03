#!/usr/bin/env bash
# Fail when a PR into master changes paid-flow paths from a non-release/* head.
# Intended inputs (env or argv): BASE_SHA, HEAD_SHA, HEAD_REF.
# PAID_FLOW_PATHS_FILE may point at a path list materialized from the base tree.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PATHS_FILE="${PAID_FLOW_PATHS_FILE:-$ROOT/.github/paid-flow-paths.txt}"

if [[ $# -ge 3 ]]; then
  BASE_SHA="$1"
  HEAD_SHA="$2"
  HEAD_REF="$3"
else
  BASE_SHA="${BASE_SHA:-}"
  HEAD_SHA="${HEAD_SHA:-}"
  HEAD_REF="${HEAD_REF:-}"
fi

if [[ -z "$BASE_SHA" || -z "$HEAD_SHA" || -z "$HEAD_REF" ]]; then
  echo "usage: BASE_SHA HEAD_SHA HEAD_REF required (argv or env)" >&2
  exit 2
fi

if [[ ! -f "$PATHS_FILE" ]]; then
  echo "Paid-flow path list not found: $PATHS_FILE" >&2
  exit 2
fi

mapfile -t PAID_PATHS < <(
  sed -e 's/#.*//' -e 's/[[:space:]]*$//' -e 's/^[[:space:]]*//' "$PATHS_FILE" \
    | grep -v '^$' || true
)

if [[ ${#PAID_PATHS[@]} -eq 0 ]]; then
  echo "Paid-flow path list is empty: $PATHS_FILE" >&2
  exit 2
fi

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

is_paid_flow_path() {
  local file="$1"
  local paid
  for paid in "${PAID_PATHS[@]}"; do
    if [[ "$file" == "$paid" || "$file" == "$paid"/* ]]; then
      return 0
    fi
  done
  return 1
}

# Gate files did not exist on master before this check landed; allow their first
# addition so the introducing PR can merge. After that, base has them and edits
# require release/*.
is_new_gate_introduction() {
  local file="$1"
  case "$file" in
    .github/workflows/release-branch.yml|.github/scripts/check-release-branch.sh|.github/paid-flow-paths.txt)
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
