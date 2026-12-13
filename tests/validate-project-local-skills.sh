#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)

failures=0

fail() {
  printf 'FAIL: %s\n' "$1" >&2
  failures=$((failures + 1))
}

assert_file_exists() {
  local path=$1
  if [ ! -f "$root/$path" ]; then
    fail "missing required file: $path"
  fi
}

assert_contains() {
  local path=$1
  local text=$2
  if [ ! -f "$root/$path" ] || ! grep -Fq -- "$text" "$root/$path"; then
    fail "$path missing required text: $text"
  fi
}

assert_not_source_artifact() {
  local path=$1
  if [ -e "$root/$path" ]; then
    fail "source repository must not contain downstream artifact: $path"
  fi
}

assert_file_exists "references/project-skills.md"
assert_file_exists "templates/project-skills/INDEX.md"
assert_file_exists "templates/project-skills/SKILL.template.md"
assert_not_source_artifact "templates/project-skills/SKILL.md"
assert_contains "references/project-skills.md" "templates/project-skills/SKILL.template.md"
assert_file_exists "templates/project-skills/validation.md"

assert_contains "references/managed-controller.md" "project-skill-management"
assert_contains "references/managed-controller.md" "references/project-skills.md"
assert_contains "references/managed-controller.md" "<memory-root>/skills/"
assert_contains "references/managed-controller.md" "Execution Gate"

assert_contains "references/managed-runtime.md" "project-skill-management"
assert_contains "references/managed-runtime.md" "Project Skill Creation / Update"
assert_contains "references/managed-runtime.md" "<memory-root>/skills/INDEX.md"
assert_contains "references/managed-runtime.md" "Execution Gate"

assert_contains "references/managed-design.md" "Project Skill"
assert_contains "references/managed-design.md" "<memory-root>/skills/<skill-name>/"
assert_contains "references/managed-design.md" "bootstrap"
assert_contains "references/managed-design.md" "on-demand"

assert_contains "references/project-skills.md" "把这个流程做成技能"
assert_contains "references/project-skills.md" "Project Skill Candidate"
assert_contains "references/project-skills.md" "Gate 1: Create Project Skill"
assert_contains "references/project-skills.md" 'automatically becomes `active`'
assert_contains "references/project-skills.md" "Execution Gate"
assert_contains "references/project-skills.md" "one invocation"
assert_contains "references/project-skills.md" "Validated Content Manifest"
assert_contains "references/project-skills.md" "exact INDEX row"
assert_contains "references/project-skills.md" "invocation begins"
assert_contains "references/project-skills.md" "One combined human confirmation"
assert_contains "references/project-skills.md" "first-version exclusion"
assert_contains "references/project-skills.md" "Agent-Owned Subagent Delegation"
assert_contains "references/project-skills.md" "allowed writes, forbidden actions, expiry"
assert_contains "references/project-skills.md" "Feature Auto-Loop"
assert_contains "references/project-skills.md" "Task Auto-Run"
assert_contains "references/project-skills.md" "writing-skills"
assert_contains "references/project-skills.md" "skill-creator"
assert_contains "references/project-skills.md" "~/.agents/skills/"
assert_contains "references/project-skills.md" "proposed | active | disabled | deprecated"

assert_contains "references/skill-routing.md" "Project Skill Creation / Update"
assert_contains "references/skill-routing.md" "superpowers:writing-skills"
assert_contains "references/skill-routing.md" "skill-creator"
assert_contains "references/external-skill-adapters.md" "<memory-root>/skills/<skill-name>/"
assert_contains "references/external-skill-adapters.md" "writing-skills"
assert_contains "references/external-skill-adapters.md" "skill-creator"
assert_contains "references/external-skill-adapters.md" "Never create a second memory root"
for guide in project-skills stage-guides workflow-checklists managed-project-guidance; do
  assert_contains "references/$guide.md" "<memory-root>/skills/INDEX.md"
done
assert_contains "references/project-skills.md" 'agent-loop/skills/INDEX.md'
assert_contains "templates/project-skills/validation.md" '<memory-root>/skills/INDEX.md::<exact-skill-row>'

assert_contains "references/stage-guides.md" "## Project Skill Creation / Update"
assert_contains "references/stage-guides.md" "Execution Gate"
assert_contains "references/stage-guides.md" "accepted proactive Candidate"
assert_contains "references/workflow-checklists.md" "## Project Skill Creation / Update"
assert_contains "references/workflow-checklists.md" "one invocation"

assert_contains "templates/managed-root-AGENTS.md" '| Create or manage a reusable project workflow | Project Skill Creation / Update | `references/project-skills.md`, `references/skill-routing.md`, `references/external-skill-adapters.md` |'
assert_contains "templates/managed-root-AGENTS.md" "Execution Gate"
assert_contains "templates/managed-root-AGENTS.md" "block-version:2.0.0-20261213"
assert_contains "templates/project.md" "Project Skills"
assert_contains "templates/project.md" "<memory-root>/skills/INDEX.md"
assert_contains "templates/project-skills/validation.md" "Validated Content Manifest"
assert_contains "templates/project-skills/validation.md" "exact-skill-row"
assert_contains "templates/project-skills/validation.md" "Invocation end and retry behavior"

assert_contains "README.md" ".agent-loop/skills/"
assert_contains "README.md" "Project Skill Creation / Update, Brainstorm, Plan Gate"
assert_contains "Usage.md" "这套操作以后还会重复，帮我看看是否值得做成项目技能。"
assert_contains "CHANGELOG.md" "Project-Local Skills"
assert_contains "references/validation-scenarios.md" "Project Skill Creation / Update"
assert_contains "references/validation-scenarios.md" "Execution Gate"
assert_contains "references/validation-scenarios.md" "Legacy Project Skill Creation And Re-entry"
assert_contains "references/validation-scenarios.md" 'agent-loop/skills/release-check/'
assert_contains "references/managed-project-guidance.md" "exact INDEX row"

assert_not_source_artifact ".agent-loop/skills"

if [ "$failures" -ne 0 ]; then
  printf 'Project-local skills validation failed with %d issue(s).\n' "$failures" >&2
  exit 1
fi

printf 'PASS: project-local skills creation, activation, loading, and execution gates are complete\n'
