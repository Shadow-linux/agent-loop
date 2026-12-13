#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
template="$root/templates/managed-root-AGENTS.md"
expected_revision="2.0.0-20261213"

assert_contains() {
  local file=$1
  local text=$2
  if ! grep -Fq -- "$text" "$root/$file"; then
    printf 'FAIL: %s missing required text: %s\n' "$file" "$text" >&2
    exit 1
  fi
}

managed_count=$(grep -c '^<!-- agent-loop:managed-start' "$template" || true)
if [ "$managed_count" -ne 13 ]; then
  printf 'FAIL: expected 13 managed blocks, found %s\n' "$managed_count" >&2
  exit 1
fi

if ! awk -v base="$expected_revision" '
    /^<!-- agent-loop:managed-start/ {
      expected = base
      if ($(NF-1) != "block-version:" expected) exit 1
    }
  ' "$template"; then
  printf 'FAIL: unexpected per-section root AGENTS content revision\n' >&2
  exit 1
fi

assert_contains "templates/managed-root-AGENTS.md" "## Workflow Gateway Map"
assert_contains "templates/managed-root-AGENTS.md" '| Accepted upstream meaning is ready for implementation or current Feature work continues | Feature Construction / Runtime Continuation | `references/managed-runtime.md`, `references/stage-guides.md` |'
assert_contains "references/managed-runtime.md" "## Stage Order"

assert_contains "references/managed-project-guidance.md" 'Use `block-version:<agent-loop-version>-<YYYYMMDD>[.<same-day-revision>]`'
assert_contains "AGENTS.md" "canonical stage order, routing axes or precedence, root Stage Map signals/references, gate/stop rules, or controller fallback"
assert_contains "AGENTS.md" "update the matching runtime/design source, root Stage Map, project guidance, validation scenarios, and regression tests in the same change"

cd "$root"
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_root_agents_lossless_slimming
printf 'PASS: root Gateway projection and runtime leaf-stage coverage are complete\n'
