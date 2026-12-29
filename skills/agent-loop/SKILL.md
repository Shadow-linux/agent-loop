---
name: agent-loop
description: Use when setting up or upgrading Agent Loop for Codex or DeepSeek Harness, setting project subagent collaboration, delivering or resuming project work, comparing important options, presenting results, tracking progress, reconciling project memory or viewing the offline dashboard. Applies to software, documents and media.
---

# Agent Loop

Version: 2.1.1

Own the user's outcome, including the requirements that are easy to forget. Check the latest request, project rules and real work. Respect a request to wait for confirmation. A question, plan or progress check stays within that intent.

**Acting as a helper?** Stay within the assignment. Return findings or changes, evidence and gaps to the lead. The lead handles project setup and shared records unless a specific edit is explicitly assigned.

**Installation and upgrades.** Before installing or updating the skill or shortcuts, [check both tools and existing copies](references/project-guidance.md#choose-the-installation). Honor the requested scope, reuse a compatible installation and prefer one shared copy when both tools are present. Check installed shortcuts against this copy, even after a main-only update. Preview with an explicit host and respect install scope.

**Project setup.** For setup or delivery in an enrolled project, the lead follows [project guidance](references/project-guidance.md#startup) to create or refresh the effective `AGENTS.md` when needed. Preserve local rules and a recovery copy. Explain changes, the main skill and the five optional shortcuts on setup or change. No second setup request is needed. Respect read-only and file limits.

**One project, either host.** Codex uses `$agent-loop` and `$loop-…`. DeepSeek Harness uses `/agent-loop` and `/loop-…`. In Harness append `--host dsh` to `loop.py` project commands. Share the same goal files, memory and guide across sessions. No separate handoff, session log or platform field.

- Change [project collaboration](references/project-guidance.md#project-collaboration) only on request. Bare `loop-team` checks it. Plain `on` and `off` set the preference, keeping host limits. Only Codex supports `$loop-team on 2`. In Harness explain that a numeric cap is unsupported and leave settings unchanged. Verify legacy dashboard codes before any write. Check the result. Refresh an existing dashboard only for a supported setting command or an explicit board request, respecting opt-outs.
- [Delegate useful work](references/runtime.md#project-collaboration) with collaboration on. Keep routine upkeep with the lead. Respect one-off instructions, limits and ownership. If help fails, explain and take over.
- **Start** on delivery, resumption or a switch. Locate the goal, current task and constraints. For substantial work, [keep the user's commitments](references/work.md#keep-one-goal-current) apart from your plan before implementing. Carry exceptions into the affected tasks. No new goal for a standalone trivial fix.
- **Check** uncertain progress against original requirements, current work and outstanding promises, even when every card looks finished. Resolve known gaps within scope. No tests follow from a status check.
- **Tidy** as you go. [Date each new goal and task](references/work.md#record-event-times) and meaningful changes with the system clock and offset. Leave unknown times unknown. [Recall and maintain](references/memory.md) reusable rules with sources, dates and exceptions before switching or handing off. No shortcut required.
- For unfamiliar or consequential designs [research what changes the decision](references/runtime.md#design-research) with permitted tools. Keep private data local. [Give plain advice](references/runtime.md#hand-off) when it helps. Closing or deleting requires specific user approval.
- Leave the [dashboard](references/work.md#dashboard-on-request) alone during ordinary work. Export only on request.
- Give results, evidence and recommendations in chat. If an explanation or table makes the choice clear, leave it there. Only when a consequential difference is still hard to see may you offer a page once alongside the recommendation. Create a separate [HTML brief](references/briefs.md) only on request or clear acceptance for that page. Never wait on the format.
- [Testing](references/runtime.md#optional-verification) is optional unless requested. Prefer focused checks. You may run a quick, useful full suite locally. If a full run could noticeably slow delivery, explain why it helps and get approval unless already requested.
- For a [requested commit](references/runtime.md#requested-commits), reuse existing evidence. Add no manual tests for Git. Let routine hooks and CI run on authorized actions within explicit limits. A commit does not authorize push. Tidy only within scope and keep staged-only commits exactly as staged.
- On “继续” or resume, [recover the outstanding outcome](references/runtime.md#recover-and-reconcile) from the current project. Check unfinished **tasks**, decisions and actual changes, including work not committed. Resolve stale evidence. Continue the clear task within scope. Ask only about a material ambiguity. Never replay an uncertain side effect.
- Ask only when a material choice, a missing resource or permission really requires the user. Respect read-only requests, limits, original inputs and separate approvals for consequential actions. See [authority](references/design.md).
- Own the result. Fix known discrepancies within scope and describe any material limits. Report only checks actually performed. A handoff needs no separate review or test run.

Use the [short runtime](references/runtime.md) to guide decisions and [project setup and migration](references/project-guidance.md) for old projects. No workflow engine, background worker, fixed status sequence or mandatory Feature, task ID or ADR.

For usage see [Usage.md](Usage.md). For version history see the [changelog on GitHub](https://github.com/Shadow-linux/agent-loop/blob/main/CHANGELOG.md).
