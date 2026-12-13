# Project memory

Use only information that will change a future decision. Retrieve the relevant scope on entry and before reliance, confirm against current sources, and update after verification or an explicit correction. Do not ask whether to remember every task. Respect privacy and project file boundaries.

| What happened | Where it belongs |
|---|---|
| Current goal, dependencies, attempts, transient failures, evidence and outputs | The work record. A restart reads open work before acting. |
| Repeatable finding about a command, convention or test | A file-backed `fact` or `lesson` with the exact scope, proof and source files. |
| Explicit product rule, stable preference or shared decision | A `rule`, `preference` or `decision` with `authority: human` and a concrete decision reference. Keep accepted ADRs authoritative. |
| A hypothesis worth checking later | `observation`, always pending. Do not use it as a rule. |
| Raw chats, personal data, secrets, credentials, transient logs, guesses about preferences or old approvals | Leave them out. Never copy raw content into the dashboard. |

Use `check --memory QUERY` to find current and historical entries and their evidence. The ordinary summary returns up to 20 recent entries. A task may cite only applicable active IDs in `uses`. Inspect actual sources first. A saved record never grants authority or triggers an external action.

`legacyKnowledge` searches original documents and all readable imported snapshots. Identical records appear once, preferring the original. Distinct historical versions keep their `snapshot` paths. All legacy hits stay in `review`. Check warnings for skipped indexes. `check --history` returns one intact snapshot matching the present sources, or the newest readable snapshot marked stale when none match. New imports preserve the projected decision rationale. A prior snapshot without it cannot recover lost text. Consult the original source revision for missing details.

## Write only the delta

The owning session may submit an array of new entries as `memory` in a delivery report. With explicit project memory intent or authorized maintenance, send one object on stdin to `python3 -B "$LOOP" remember --root "$PROJECT"`. This is an internal helper. Do not introduce another user-facing shortcut.

```json
{"key":"filter.empty","scope":"orders","kind":"fact","text":"An empty query preserves order","evidence":"test_empty asserts the original ordering","files":["filter.py","test_filter.py"]}
```

Use a stable `scope` and `key`. Bind facts and lessons to real project-relative files. At handoff the verified artifacts are the default sources. Use `authority` set to `human` only for an actual human statement with a traceable source in `evidence`. Local implementation choices are not durable preferences.

## Reconcile

- When an open task first relies on additional verified knowledge, report `{"result":"reconcile","task":"T001","add_uses":["NEW_ID"],"evidence":"why the source applies"}` before relying on the earlier proof. List only new active IDs. This appends to the task's dependencies and keeps acknowledged retirements. Resolve stale references first with the separate `uses` form below. A passed task and its dependents need fresh proof. A failure or blocker still requires repair or resolution.
- Identical entries do not add another copy. A changed or missing proof file or a competing version marks the topic for review. Check code and test evidence yourself. For a product conflict consult its owner if the source cannot decide.
- Recheck the original claim before refreshing. To update, send a new sourced entry for the same topic with `replaces` containing all current version IDs. An observation cannot replace confirmed knowledge. A human-owned topic needs human evidence. To retire a rule, add `retire: true` with its decision basis. Prior records stay traceable.
- An open task using a superseded or disputed memory stops relying on it. After verifying the correct source, report `{"result":"reconcile","task":"T001","uses":["CURRENT_ID"],"evidence":"basis for the updated reference"}`. Reverify affected work. If the outcome itself would change, resolve scope first.
- For an explicitly retired topic, include `retired` with its current retirement ID in the reconciliation report. Keep any remaining active IDs in `uses` and supply the basis for removing the old dependency. Missing or conflicting records do not count as retirement.
- Check the memory graph for source → memory → actual uses. A historical task describes what was known at delivery. Never rewrite its evidence to match a later decision.
- Follow explicit replacement edges across branches even when creation times disagree. If branches independently replace the same parent, compare all current versions and supply every current ID when resolving. Reject cycles, missing parents, scope changes or loss of human authority.
- Keep acknowledged retirement IDs until handoff. A changed retirement source or reinstated rule requires another reconciliation and fresh proof. Record test failures even when the same edit invalidated the memory source. Repair and rerun the failed case after reconciliation.
