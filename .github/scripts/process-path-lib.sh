#!/usr/bin/env bash
# Shared helpers for docs/process allowlist and paid-flow path matching.
# Callers set PROCESS_ALLOWLIST_FILE and optionally PAID_FLOW_PATHS_FILE, then
# invoke load_process_allowlist / load_paid_flow_paths before using the helpers.

load_process_allowlist() {
  local file="${PROCESS_ALLOWLIST_FILE:?PROCESS_ALLOWLIST_FILE is required}"
  if [[ ! -f "$file" ]]; then
    echo "Process allowlist not found: $file" >&2
    return 2
  fi
  mapfile -t PROCESS_PATTERNS < <(
    sed -e 's/#.*//' -e 's/[[:space:]]*$//' -e 's/^[[:space:]]*//' "$file" \
      | grep -v '^$' || true
  )
  if [[ ${#PROCESS_PATTERNS[@]} -eq 0 ]]; then
    echo "Process allowlist is empty: $file" >&2
    return 2
  fi
}

load_paid_flow_paths() {
  local file="${PAID_FLOW_PATHS_FILE:?PAID_FLOW_PATHS_FILE is required}"
  if [[ ! -f "$file" ]]; then
    echo "Paid-flow path list not found: $file" >&2
    return 2
  fi
  mapfile -t PAID_PATHS < <(
    sed -e 's/#.*//' -e 's/[[:space:]]*$//' -e 's/^[[:space:]]*//' "$file" \
      | grep -v '^$' || true
  )
  if [[ ${#PAID_PATHS[@]} -eq 0 ]]; then
    echo "Paid-flow path list is empty: $file" >&2
    return 2
  fi
}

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

matches_process_allowlist() {
  local file="$1"
  local pat prefix
  for pat in "${PROCESS_PATTERNS[@]}"; do
    case "$pat" in
      *\*\*)
        # e.g. docs/** or .github/**
        prefix="${pat%/}"
        prefix="${prefix%\*\*}"
        prefix="${prefix%/}"
        if [[ "$file" == "$prefix" || "$file" == "$prefix"/* ]]; then
          return 0
        fi
        ;;
      \**)
        # e.g. *.md — any path whose final component matches the glob
        if [[ "${file##*/}" == $pat ]]; then
          return 0
        fi
        ;;
      *)
        if [[ "$file" == "$pat" || "$file" == "$pat"/* ]]; then
          return 0
        fi
        ;;
    esac
  done
  return 1
}

# True when every changed path is docs/process (allowlist). Product paid-flow
# paths (content/layouts/…) never qualify, even when they match *.md. Gate files
# under .github/ may also appear on the paid-flow list; they still count as
# process paths because they match .github/**.
is_process_only_change() {
  local -n _changed=$1
  local file
  if [[ ${#_changed[@]} -eq 0 ]]; then
    return 0
  fi
  for file in "${_changed[@]}"; do
    if ! matches_process_allowlist "$file"; then
      return 1
    fi
    if is_paid_flow_path "$file" && [[ "$file" != .github/* ]]; then
      return 1
    fi
  done
  return 0
}
