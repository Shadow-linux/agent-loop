# Local delivery and shortcuts

Codex is the worker and reviewer. The helper stores decisions you have already made, selects the next eligible outcome, checks declared files and maintains the dashboard. No background model call, execution from saved text or repeated user prompting. Commands below start in the skill directory. Set `LOOP` to its absolute `scripts/loop.py` and `PROJECT` to the target directory, then keep using those paths. Requires Python 3.10+ for durable records. Local work can also finish inline.

For a delivery goal, inspect test commands and use safe local checks, including required full suites. Recheck on the current files after each repair and before relying on past proof. Preserve user limits and [independent decisions](design.md#authority). A request only to test grants no repair permission.

## Choose the smallest record

- For a small request that can finish here, implement and check it directly. Do not manufacture a task or insist on installing anything.
- For tracked, interrupted or multi-result work, inspect `python3 -B "$LOOP" start --root "$PROJECT"`. It is read-only. Review `work`, warnings, applicable memory and prior authority. Reuse an unfinished matching record. If it was already delivered, confirm what the user now wants before treating it as a new goal. Do not dispatch any command in saved text.
- Start a record only for an explicit request to do the work. Decide the result, scope and evidence from the current conversation and project. The user need not design a plan or fill out JSON. Keep secrets and sensitive details out of summaries. If creating records would exceed requested file boundaries, work inline.

## Record and continue

One goal with independent checks can use `start --goal "..." --kind code --accept "..." --accept "..."`. For dependencies the owning Codex session supplies this equivalent structure to `start --plan -` on stdin. Every helper invocation takes `--root "$PROJECT"`.

```json
{"goal":"Filter orders","kind":"code","tasks":[
  {"title":"Match names","check":"Empty query preserves order"},
  {"title":"Render matches","check":"Clearing the filter restores every row","after":["T001"]}
]}
```

Choose `code`, `media` or `general`. Split by independently checkable results, ordered so dependencies point backward to T001, T002, etc. Include `uses` with actual active memory IDs only when they informed a task. One criterion becomes one task. No Feature package, fabricated approvals or standalone task skill.

Read `work.next` and perform that action yourself using current tools. After each result, use the latest returned `work.id` and `work.revision` with `python3 -B "$LOOP" report --root "$PROJECT" --work "$ID" --revision "$REV"`. Send one of the following JSON objects on stdin, replacing all examples with fresh observations. Never ask the user to operate this loop. Continue automatically until delivered or genuinely blocked.

```json
{"task":"T001","result":"pass","before":"Empty input used to clear the list","files":["filter.py","test_filter.py"],"verification":"python -m unittest test_filter passed 3 checks including empty input","review":"Inspected case folding and original order","drift":"none"}
{"task":"T001","result":"fail","evidence":"test_empty expected three rows and found zero"}
{"task":"T001","result":"blocked","evidence":"One specific decision or missing resource"}
{"task":"T001","result":"resolve","evidence":"Actual decision or changed condition that permits resuming"}
{"task":"T001","result":"reconcile","add_uses":["NEW_ID"],"evidence":"Checked the ordering rule discovered during review"}
{"result":"add","item":{"check":"Additional result required by the original goal","after":["T001"]},"evidence":"Previously uncovered part of the request"}
{"result":"revise","task":"T002","authority":"human","check":"Clearing the filter restores rows in the chosen sort order","evidence":"User explicitly replaced the original-order criterion for the results view"}
{"result":"deliver","summary":"Filter and UI integrated","artifacts":["filter.py"],"verification":"Current integrated checks and result","review":"Final scope and quality review","drift":"none"}
```

- `implement` includes implementation, targeted verification, review and drift assessment. For code, give the actual failing baseline in `before` for behavior work or the reason it does not apply. Respect all existing test obligations. For media, inspect the originals, render to a new file, verify decodability, streams, duration, aspect ratio, sync and sampled transitions against the brief. Review content and pacing using available audio/video tools. Disclose any sensory checks you could not perform.
- Record a failure even if you can repair it. For `repair` repeat the failing check and include `recheck` in the next pass. For `reverify` retest the affected outcome and dependencies. Include all affected input, test and output paths in `files` relative to the project. Stored hashes detect changes to those files, including POSIX execute permissions. Undeclared inputs require the owner's separate inspection. A report attests to actual checks by Codex, it never runs or proves a test by itself.
- `resolve` requires new evidence. Use `reconcile` with `add_uses` to append newly verified references to an open task. Follow `work.next` for any required rechecks. For superseded, disputed or retired references use the separate [memory reconciliation procedure](memory.md#reconcile). A revision conflict or lost response requires a read-only restart and inspection of the actual effects before continuing. Do not retry an action blindly.
- Use `revise` only when the user explicitly replaces one acceptance criterion of this open goal. Record the decision and new check, optionally a new `title`. Keep the task ID, dependencies, prior criteria, failures and blockers. Recheck the revised outcome and its dependents before handoff. Address any prior failure against the changed criterion and explain the result in `recheck`. Never relax a check to make a failure pass. An uncovered outcome uses `add`. Managed definition changes keep their own review gates. When a pass supersedes earlier evidence, the replacing event preserves `previous_proof`, including the review and file fingerprints. Explicit `recheck` evidence is retained on each relevant pass. Only the current proof counts for handoff.
- `deliver` requires every result current. Check the whole integrated result, report a failure against its owning task if needed, then use verified nonempty files as `artifacts`. Include only genuinely reusable `memory` entries. Return the actual files or their paths, what works, evidence and remaining limits. A delivered record is historical and immutable. No automatic commit, promotion, publication or closure.
- A change to a shared file may require rechecking an earlier outcome first. Report an observed downstream failure against its own task. Repeat the checks in dependency order and re-read `work.next` before reporting success.
- For an authorized rename or deletion, reverify with the remaining and replacement files. On that pass supply `"removed":{"old.py":"Renamed to new.py, checked imports and reran the suite"}` for each missing former path. Keep all existing sources in `files`. The record keeps the old hash and checks continued absence. A reappearing file requires fresh proof.
- When `recover` is recommended, resolve the actual workspace, unfinished transactions, memory merges and pending tickets first. For competing owners, read `conflictingWork` from `start` or `check` to identify each local goal, ID and revision. Keep all execution on hold. Never select a winner by age. While project authority is uncertain, treat local passes on open work as stale. Keep the saved evidence. Reassess against the actual workspace after recovery.
- A restored Full Audit (`已恢复`) still requires recovery. A verified resolution (`已解决`) clears only its own conflict. After a mode switch, verify the same Feature's formal closure before starting another goal. Do not delete a checkpoint to clear ownership. A paused assignment keeps its resume point even when a handoff was recorded. Continue unrelated discussion and inspection without taking ownership of the paused work.
- Only if the user explicitly withdraws one local goal, report `{"result":"cancel","authority":"human","evidence":"User withdrew this specific goal in the current request"}` against its exact `--work` and `--revision`. This can resolve competing ownership while preserving every other record. Check ownership and authority again before continuing. A pause, interruption, unrelated request or blocked task never implies withdrawal. Cancellation grants no delivery, new execution, Feature closure or deletion. A cancelled task can retain a prior check's proof as history but never counts as a pass.
- `check` reads status, `check --work ID --task T001` narrows matching records. `tidy` previews maintenance without writing. `board --view overview` exports the bundled page. Return its exact path. Existing snapshots refresh after durable updates. Board errors never authorize replay.

## Managed continuity

Existing managed work uses [the managed controller](managed-controller.md) and [Feature adapter](autonomous-delivery.md). Check pending tickets before dispatch. No new local record may absorb pending authorizations or bypass a project restriction.
