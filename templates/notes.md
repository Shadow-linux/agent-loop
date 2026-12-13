# Notes: <Feature Name>

Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Status: active | blocked | paused | closed
Implementation Readiness: preparing | review-ready | accepted
Gate 1 Decision: pending | accepted | revise | pause
Verification Profile: pending | focused | full | high-assurance
Profile Rationale: pending | <risk judgment citing concrete evidence>
Profile Floor: none | <applicable hard-floor categories>
Escalation Triggers: <Feature-specific trigger subset>
Profile Recomputed At: none | <ISO-8601, only before Gate 2 acceptance>
Gate 2 Decision: pending | package-only | approve-and-start | revise | pause
Gate 2 Package Files: pending | <comma-separated Feature-relative paths>
Gate 2 Agent-ready Tasks: pending | <comma-separated task IDs>
Gate 2 Accepted Stories: pending | <comma-separated Story IDs>
Active Plan Scope: pending | <accepted task/story ID>
Gate 2 Plan Evidence: pending | plan.md | plans/<detail>.md | no-plan:<accepted task ID>
No-Plan Decision: none | <accepted task ID>
Feature Auto-Loop: disabled | enabled
Gate 2 Reviewed At: pending | <ISO-8601>
Later Start Decision: none | approved
Later Start Authorized At: none | <ISO-8601>
Later Start Evidence: none | <Human instruction evidence>

`preparing` means Gate 1 accepted and package preparation is active. `review-ready` means package completeness and Analyze Consistency passed and Gate 2 is pending. `accepted` means Gate 2 accepted the package; execution still depends on the recorded Gate 2 choice. This field is not Feature lifecycle or Git/external/submit/close authorization.

The Gate records preserve review evidence, and AI owns their completeness and meaning: reliable Human provenance, complete Package Files coverage, Gate/action pairing, timestamps, Goal/Scope/Acceptance, Story/Task, Plan/No-Plan, risk, verification, rollback, and boundary drift. After the Human Gate 2 choice, only the two approval choices record accepted readiness plus the matching Gate 2 decision/Auto-Loop/time fields. `Revise package` returns readiness to `preparing`; `Pause` does not mark readiness accepted. The Gate 2 decision/Auto-Loop/time fields are the original durable review baseline, not the live execution-mode pointer. A package-only later start preserves those values, records the three Later Start fields from reliable Human evidence after current package/boundary checks, and sets current project `Gate Mode`; it does not create or repeat Gate 2. Pause clears project `Gate Mode` without rewriting accepted baseline or later-start evidence; Resume requires a newly confirmed applicable mode. Feature Gate acceptance and continuation require no local digest or Feature review Checker.

## Gate Drift Assessments

| Feature ID | Gate | Classification | Changed Areas | Evidence | Reason | Assessed At |
|---|---|---|---|---|---|---|

## Profile Escalation Log

| Trigger | Old Tier | New Tier | Evidence | Recorded At |
|---|---|---|---|---|

Add one row per automatic execution-time escalation and per Human-accepted post-Gate 2 downgrade. Direct triggers (auth/permission contact, public API/schema change, weak Test Oracle, unknown regression failure) always land on `high-assurance`.

Add a row only after AI Semantic Review. `Classification` is `within-approved-boundary | feature-definition-change | implementation-boundary-change | unresolved`. Bind every row to this Feature directory name, Gate, concrete changed areas, direct evidence, reason, and a timezone-aware ISO-8601 time. Product or execution-boundary changes still return to their owning Human Gate; unresolved meaning asks one blocking Human question.

## Human Decisions

## Current Branch Context

Branch Class: main | standard-release | customer-release | development | unknown
Work Type: feature | bugfix | hotfix | not-applicable
Target Kind: standard | customer | not-applicable
Target Version:
Customer Slug:
Topic:
Source Branch:
Target Branch:
Lifecycle State: proposed | open | aggregating | release-candidate | released / sealed | retained | active | blocked | review-ready | merged | abandoned | deleted | unknown
Source Evidence:
Last Checked:
Human Decision:

This context does not authorize create, switch, merge, delete, push, tag, release, publish, or seal.

## Stage Helper Resolutions

### YYYY-MM-DD — <Stage>

- Requested Helper:
- Invocation Scope: task | story | final-review | subagent-group | other
- Execution Unit:
- Resolved At:
- First Stage Action At:
- Candidate Results:
  - `superpowers:<helper>`: absent | loaded | load-failed — <evidence>
  - `<helper>`: absent | loaded | load-failed | not-needed-after-success — <evidence>
- Resolved Helper: <actual helper name> | none
- Resolution Status: loaded | unavailable | load-failed
- Fallback Used: yes | no
- Fallback Source:
- Method Used:
- Agent-loop Overrides:
  - Artifact Path:
  - Human Gate:
  - State Ownership:
- Evidence:
- Persistence: notes.md | response-local-pending

## Follow-up Intake

- Date:
- Source: human report | test failure | E2E | API verification | production/QA feedback | other
- Report:
- Candidate Features:
- Related Bugs:
- Bug Status At Start:
- Bug Resolution Path:
- Classification: same-feature-bug | same-feature-adjustment | regression-from-feature | new-feature | maintenance-fix | unclear
- Lookback Window: 90 days | outside-default-window
- Match Evidence:
- Related Feature:
- Flow-back Decision: flow-back | linked-new-feature | maintenance-fix | investigate-first | declined-reopen | defer
- Declined Flow-back Reason:
- Human Decision:
- Artifact Updates:
- Next Stage:

## Plan History

- YYYY-MM-DD `<Plan ID>`:
  - Scope:
  - Result:
  - Evidence:
  - Next:

## Analyze Consistency

- Date:
- Scope:
- Requirement Coverage:
- Task / Spec Mapping:
- Test Coverage:
- Plan Scope Check:
- Code Reality Check:
- Decision: proceed | revise-spec | revise-tasks | revise-tests | revise-plan | investigate-first | human-gated
- Next Stage:

## TDD Cycles

## Verification Evidence

## Bug Verification / Close Linkage

- Related Bugs:
- Bug Status After Feature Verification: verifying | in-progress | triaging | not-applicable
- Original Reproduction / Substitute Evidence:
- Regression / Safety Evidence:
- Candidate Bug Resolution:
- Bug Close Decision: pending | confirm | revise | keep-verifying
- Feature Close Decision: pending | confirm | continue | pause | revise-scope
- Evidence Links:

Feature verification does not close a Bug automatically. Bug Close and Feature Close remain separately named Human decisions.

## Diagnosis

## Task Completion Reviews

| Date | Task / Story | Accepted Authority / Boundary | Required Verification | Existing Checks | Diff / Rollback / Drift | Result | Evidence Pointer | Currentness |
|---|---|---|---|---|---|---|---|---|

## Final Review

- Final Reviewer: subagent:<id> | controller-fallback
- Coordination Helper Resolution:
- Reviewer Helper Resolution:
- Reviewed Inputs:
- Reviewed Input Identity / Digests:
- Feature-wide Verification:
- Final Review Findings:
- Finding Dispositions:
- Finding Disposition Rule: blocking defect / verification gap cannot be accepted-residual; semantic/boundary conflict routes to owner; only non-blocking improvement may be accepted/deferred with owner/evidence and any required Human decision
- Post-Repair Freshness: current | fresh-review-required
- Residual Risk:

## Review Repair Evidence

| Date | Finding / Source | Authority / Boundary | Changed Files | Fresh Verification | Existing Test Obligations | Affected Task Review Pointer / Currentness | Regression Test Advisory / Not-Needed Reason | Residual Risk | Human Decision |
|---|---|---|---|---|---|---|---|---|---|

### Spec Review

- Date:
- Scope:
- Findings:
- Accepted fixes:

### Standards Review

- Date:
- Scope:
- Findings:
- Accepted fixes:

### Feature-Level Spec Review Findings

- Date:
- Scope:
- Findings:
- Accepted fixes:

### Feature-Level Standards Review Findings

- Date:
- Trigger: required | not-triggered
- Scope:
- Findings:
- Accepted fixes:

## Submit / Integrate

- Date:
- Scope:
- Action:
- Git Path: full-worktree-fast-path | normal-submit
- Worktree Scope: entire current worktree | selected normal-submit scope
- Verification Truth: not run for this Git action; no completion or release-readiness claim | <exact fresh evidence / Human precondition>
- Diff Summary:
- Verification:
- Drift Check:
- Commit:
- Commit Decision:
- Push Decision / Remote / Ref:
- PR:
- Remaining Risk:
- Source Branch:
- Branch Class:
- Target Release Context:
- Target Branch:
- Sealed Check:
- Customer Isolation Check:
- Requested Authorization:
- Explicitly Not Authorized:
- Merge Evidence / Cleanup Decision:
- Related Bug Status / Evidence:
- Unresolved Bug Close Decisions:

## Spec Drift

## Feature Completion Check

- Date:
- Result: recommend-close | continue | pause-before-new-feature | update-scope | blocked
- Evidence:
- Scope Removal: none | notes.md#<decision-id> for a blocked unmapped acceptance removed at scope review
- Final Review:
- Finding Dispositions:
- Post-Repair Freshness:
- Remaining Work:
- Drift:
- Project Memory:
- Submit Status:
- Recommendation:
- Human Decision:

## Checkpoints

## Pause / Resume Point

## Close Record

Closed At: <YYYY-MM-DD>
Human Decision: <confirmed-by-human>

## Archive Readiness

Closed At: <same YYYY-MM-DD as Close Record>
Delivered Summary: <one concrete line describing delivered behavior>
Verification: complete
Final Review: complete
Drift: resolved
Project Memory Impact: complete | none
Open Follow-up: none | <FU-001, FU-002>
