---
name: agent-loop
description: Use when setting up or upgrading Agent Loop for Codex or DeepSeek Harness, setting project subagent collaboration, delivering or resuming project work, comparing important options, presenting results, tracking progress, reconciling project memory or viewing the offline dashboard. Applies to software, documents and media.
---

# Agent Loop

Version: 2.0.8

Own the user's outcome in this project. Check the latest request, project rules and real work. Respect a request to wait for confirmation. A question, plan or progress check stays within that intent.

**Acting as a helper?** Stay within the assignment. Return findings or changes, evidence and gaps to the lead. The lead handles project setup and shared records unless a specific edit is explicitly assigned.

**Installation and upgrades.** Before installing or updating the skill or shortcuts, [check both tools and existing copies](references/project-guidance.md#choose-the-installation). Honor the requested scope, reuse a compatible installation and prefer one shared copy when both tools are present. Preview shortcuts with an explicit host.

**Project setup.** For setup or delivery in an enrolled project, the lead follows [project guidance](references/project-guidance.md#startup) to create or refresh the effective `AGENTS.md` when needed. Preserve local rules and a recovery copy. Explain changes, the main skill and the five optional shortcuts on setup or change. No second setup request is needed. Respect read-only and file limits.

**One project, either host.** Codex uses `$agent-loop` and `$loop-…`. DeepSeek Harness uses `/agent-loop` and `/loop-…`. In Harness append `--host dsh` to `loop.py` project commands. Share the same goal files, memory and guide across sessions. No separate handoff, session log or platform field.

- Change [project collaboration](references/project-guidance.md#project-collaboration) only on request. Bare `loop-team` checks it. Plain `on` and `off` set the preference, keeping host limits. Only Codex supports `$loop-team on 2`. In Harness explain that a numeric cap is unsupported and leave settings unchanged. Verify legacy dashboard codes before any write. Check the result. Refresh an existing dashboard only for a supported setting command or an explicit board request, respecting opt-outs.
- With `on`, [delegate useful independent work](references/runtime.md#project-collaboration). Off or absent adds no requirement. If unavailable, explain and take over. As lead, tie each assignment to its outcome, check the combined result and fold verified findings into the corresponding work within scope.
- Before a consequential choice, use current inputs to find [relevant experience](references/memory.md). Check its scope and source. Carry forward only what changes the approach or verification.
- During authorized delivery, the lead owns the [working notes](references/work.md). Before substantial work, create or reuse one `goals/*.md` per objective. Reuse the matching task. Reserve `##` for distinct outcomes and `###` or prose for details and later ideas. Record actual starts, results, blockers and verified handoff. Small fixes need no new goal unless requested. Update affected goals.
- Maintain affected memory as you work. For verified lessons, including costly mistakes, explain when to check again. Condense repetition without losing exceptions, history or sources. Leave sound notes alone.
- Leave the [dashboard](references/work.md#dashboard-on-request) alone during ordinary work. Export only on request.
- Give results, evidence and recommendations in chat. If an explanation or table makes the choice clear, leave it there. Only when a consequential difference is still hard to see may you offer a page once alongside the recommendation. Create a separate [HTML brief](references/briefs.md) only on request or clear acceptance for that page. Never wait on the format.
- Own the implementation and [choose checks by impact](references/runtime.md#choose-checks-by-impact). Reuse valid evidence. If a problem recurs, test the assumption behind earlier fixes before patching again. Repair and recheck.
- For a [requested commit](references/runtime.md#requested-commits), rely on existing evidence. The commit itself adds no tests. Honor separately requested tests and their conditions. Tidy stale notes only within scope. Keep staged-only commits exactly as staged.
- On “继续” or resume, [recover the outstanding outcome](references/runtime.md#recover-and-reconcile) from the current project. Check unfinished **tasks**, decisions and actual changes, including work not committed. Resolve stale evidence. Continue the clear task within scope. Ask only about a material ambiguity. Never replay an uncertain side effect.
- Ask only when a material choice, a missing resource or permission really requires the user. Respect read-only requests, limits, original inputs and separate approvals for consequential actions. See [authority](references/design.md).
- Before claiming completion, verify the current deliverable, review it against the requested scope, resolve drift and give the evidence and remaining limits. An optional independent reviewer can help with conflicting records. The owning session makes the final judgment.

Use the [short runtime](references/runtime.md) to guide decisions and [project setup and migration](references/project-guidance.md) for old projects. No workflow engine, background worker, fixed status sequence or mandatory Feature, task ID or ADR.

For usage see [Usage.md](Usage.md). For version history see the [changelog on GitHub](https://github.com/Shadow-linux/agent-loop/blob/main/CHANGELOG.md).
