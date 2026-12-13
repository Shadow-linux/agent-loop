# Codex project guidance

Apply this file for project adoption, instruction repair and migration. A fresh local request can finish without adoption. This project's own rules and explicitly governed workflows keep their authority.

## Discovery

Both guidance profiles preserve [project skill selection](project-skills.md#discovery-guard-and-fallback-precedence). Check `skills/INDEX.md` in the established memory root before using a generic method, even without a skill name. Verify a matching active entry and its manifest, then apply the Execution Gate. Resolve `project-skill-drift` before affected work. Ordinary work without an index needs no installation.

Codex assembles project instructions on session startup. Check the effective root file, any nested instructions to the working directory, configured fallback filenames and the project document budget (default 32 KiB). A same-directory `AGENTS.override.md` may hide `AGENTS.md`. Installing skills alone does not write project instructions. Check effective visibility in a fresh session after an approved update.

For an ordinary non-Git folder, open the folder containing the intended project instructions. Verify which instructions Codex actually received before relying on inheritance from a parent folder.

Use `python3 -B scripts/loop.py check --root PROJECT` for read-only root hints. `guidance.status` describes the introduction. `guidance.profile` identifies the apparent `local` or `managed` template from the bootstrap source. `reviewSections` lists missing, extra, differently sourced or versioned blocks, and edits to skill-owned rules or gates even at the same revision. A difference can be a valid project customization. Check before proposing a change. Neither confirms skill activation. If both `.agent-loop/` and legacy `agent-loop/` exist, fail closed and route to Recovery.

## Adopt or refresh

This section covers Codex project instructions. An explicit request to build or update `onboarding-db` uses [the managed controller](managed-controller.md) and [the knowledge base procedure](onboarding-knowledge-base.md), including separate review of the Spec and Tasks Full Execution. A request to inspect the existing index stays read-only. Check remote entry, unresolved memory merges and both kinds of open work before writing. Treat an explicit withdrawal as history only. Keep the recovery rule visible. A restored audit (`已恢复`) still blocks work. A verified resolution (`已解决`) clears only its conflict. Preserve the distinction between Pause, handoff and authorized Close.

When refreshing the startup rules, compare block contents even at the same revision. Retain stronger local restrictions. Explain that required safe local full suites and rechecks belong to authorized work. Preserve individual decisions for external effects, migration, Git and release. Never start these operations by installing a shortcut or refreshing guidance.

- Use `templates/root-AGENTS.md` for normal Codex delivery. Keep the role, responsibilities, four optional shortcuts and everyday use in plain language near the top. Localize project-owned prose when appropriate. Retain stable identifiers and paths. Do not put changing progress, transcripts or raw inputs in the startup file.
- Read existing effective instructions. Keep existing controls, custom text, local paths and human decisions. Never overwrite an ordinary file, an override, a conflicting marker or a customized block. Show affected files, differences and consequences. Apply only reviewed, authorized changes. `CLAUDE.md` is optional. New local work requires no Git setup, directory migration or `project.md`.
- Check with `python3 -B scripts/check-root-agents-blocks.py --template templates/root-AGENTS.md --target PROJECT/AGENTS.md`. Preserve the full per-section revision from the installed template. An older or incomplete file is a review signal, not permission to edit. A root with an old managed workflow may still bind the session until reviewed and refreshed. Do not mix two controllers in one file.
- Explicitly governed projects that elect to keep the full managed profile use `templates/managed-root-AGENTS.md` and `references/managed-project-guidance.md`. An active old Feature alone does not require replacing a new project's guidance with that profile.

## Recovery

### Migrate existing records

Use `python3 -B scripts/loop.py migrate --root PROJECT` to preview the recognized files, counts, destination and digest. Preserve original Markdown and inspect any review items with `tidy`. The default `history` part adds a versioned snapshot in `history/`. It preserves historical IDs and paths with links to their owners. It does not start a task, certify an old pass or turn past decisions into active knowledge. Query the snapshot with `check --history`. Search unverified imports in `legacyKnowledge` with `check --memory QUERY`. A stale snapshot needs comparison with its original sources before reuse. The dashboard reads those originals once.

Use `migrate --part guidance` separately to preview a new introduction or a known unmodified managed span. Inspect the exact diff and any project-specific constraints before proposing a change. Existing overrides, mixed markers and customized blocks need individual review. If the project deliberately uses the managed profile, keep its controller. A replaced file has a local backup. Preview `migrate --part restore` only when the current file matches its approved replacement. New file creation has no prior version to restore.

For each requested migration operation, obtain approval of that exact proposal before passing `--apply DIGEST` with the same part and root. The digest identifies the reviewed inputs. It is not authority. Recheck the resulting files, status and dashboard. A changed source calls for a new preview. Never batch-rewrite other projects or discard earlier records.

### Recover interrupted work

Check actual files, history, pending actions and applicable owner rules. Keep original evidence. Never infer approvals, silently merge roots or recreate a completed task from a checkbox. Use the managed recovery reference for interrupted managed work. Migrate only from an unambiguous source after review.

Check `conflictingWork` when more than one owner is reported. Resolve outstanding actions and unfinished transactions first. Only an explicit withdrawal can cancel the selected local ID at its current revision. If the user replaces an acceptance check on a single open goal, follow [work recovery](work.md) for `revise`, preserving evidence and rechecking dependent tasks. A previous local pass on open work cannot verify a remote target. Use [Feature recovery](autonomous-delivery.md) to reconcile a pending action before settling competing ownership.
