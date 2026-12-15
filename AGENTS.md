# Agent Loop Skill

The only installable skill is [skills/agent-loop/](skills/agent-loop/). The installer copies the directory containing `SKILL.md`. Keep the repository root free of skill entrypoints, and keep examples, tests, CI, maintenance files and release history outside that directory. Paths for skill files below are relative to `skills/agent-loop/`.

## Repository Purpose

- Maintain the reusable `agent-loop` skill.
- This is a skill source repository, not a target project using `agent-loop`.
- Do not create target-project `.agent-loop/requirements/` or feature docs here unless editing examples.
- Codex owns the outcome. Keep human decisions explicit and prefer real evidence over workflow bookkeeping.

## Repository Perspective

You are maintaining the Agent Loop skill source repository. You are not, by default, a user Agent running Agent Loop inside a target project. When the human says "we are developing Agent Loop," keep the maintainer perspective unless they explicitly ask you to simulate or test the downstream user-Agent experience.

Before deciding where a rule belongs, classify its audience and use the matching surface:

| Audience / purpose | Owning surface |
|---|---|
| Agent developing, reviewing, validating, releasing, or maintaining this repository | `AGENTS.md` and `docs/maintenance/` |
| User Agent loading and running the distributed Agent Loop skill | `SKILL.md` and `references/` |
| Guidance copied into a target project's root `AGENTS.md` | `templates/root-AGENTS.md` |
| Artifacts created inside a target project's `.agent-loop/` workspace | `templates/`, artifact rules, and examples |
| Human learning what Agent Loop does or how to trigger it | `README.md` and `skills/agent-loop/Usage.md` |
| Human asking what changed in a version | `CHANGELOG.md` |
| Historical proposals and completed validation evidence | `docs/proposal/` and `docs/reports/`; these are not runtime authority |

Do not place repository-maintainer workflow in user-facing `references/`. Do not treat `templates/root-AGENTS.md` as instructions for developing this repository; it is generated guidance for downstream target projects. Do not create target-project `.agent-loop/` artifacts in this source repository except when intentionally maintaining fixtures under `examples/`.

When testing downstream behavior, state the temporary perspective explicitly, keep test fixtures isolated, and return to the repository-maintainer perspective before deciding source ownership or editing maintenance guidance.

## Source Of Truth

- `SKILL.md`: concise skill entrypoint loaded by CLI agents.
- `references/`: detailed operational rules loaded by the skill.
- `templates/`: document templates written into target projects.
- Repository `README.md`: human-facing overview and install notes.
- `Usage.md`: human-facing operation guide.
- Repository `CHANGELOG.md`: version history.
- Repository `examples/`: example project states and feature artifacts.
- `agents/openai.yaml`: OpenAI/Codex skill metadata.

## Maintenance Rules

- Prefer `rg` for search and normal shell commands for inspection.
- Use `apply_patch` for manual edits.
- Do not use a global shell wrapper unless this repository explicitly asks for one.
- Keep `SKILL.md` concise; move detailed behavior into `references/`.
- Do not add unsupported frontmatter fields to `SKILL.md`; keep the YAML frontmatter limited to stable loader fields unless the loader requirement changes.
- Keep references and templates consistent with `SKILL.md`, `README.md`, and `Usage.md`.
- When changing delivery, authority, recovery, memory, migration or delegation, update the skill, short runtime and design, both root guidance variants, the relevant shortcuts, examples and scenarios together. Check active reference paths, run the root guidance tests and exercise a real user outcome.
- Keep task judgment in Codex. Python may read records for presentation, protect files or install opt-in shortcuts. Do not reintroduce a workflow controller disguised as a validator. Historical readers never make new work wait.
- Update `CHANGELOG.md` for meaningful behavior, gate, artifact, template, or example changes.
- Do not bump the skill version unless the human explicitly approves the version upgrade.
- If a meaningful skill change is committed without a human-approved version bump, record it under the current unreleased or in-progress changelog section instead of changing version numbers.
- If the human explicitly approves a version bump, update every version-bearing file in the same change so the repository never carries mixed skill versions.
- For this repository, when working on an `alpha-v<x.y.z>` branch, treat `<x.y.z>` as the intended skill version; ignore the `alpha` prefix for version records and changelog headings after the human approves implementation for that version.
- Commit messages for this skill repository should use type + version scope, prefer Chinese, and include a concrete multi-line body for meaningful changes.
- Stable release branches use the exact version name, for example `v1.0.1`, not `release/1.0.1`.
- Only formal stable Git tags use `stable-v<x.y.z>`, for example `stable-v1.5.1`. Human-facing version labels and changelog headings remain `x.y.z` or `vX.Y.Z`, and stable release branches remain `vX.Y.Z`.
- `main` is the default public installation channel and must resolve to the exact commit of the latest formal stable release; alpha branches never become the default installation source.
- Standing maintainer decision of 2026-12-15 for `Shadow-linux/agent-loop`: after local acceptance of each approved stable release, verify the published `vX.Y.Z` commit and immediately fast-forward and push `main` to that exact commit. Skip repeat approval and version-branch CI. Verify the remote refs and default download. Keep PR checks and run push CI on `main` only. Report CI separately and investigate actual failures. Preserve divergent history and resolve it with the maintainer. See [release checks](docs/maintenance/full-validation-method.md#发布与默认安装渠道).
- Keep private mirror names and addresses in local Git configuration or private operational documentation, never in public tracked files. When the human explicitly authorizes a multi-remote push, inspect the configured remotes locally and confirm the exact branch or tag on every requested remote.
- Do not create or push git tags unless the human explicitly asks for a tag.
- A human can approve independent decisions in one explicit instruction, including by accepting an itemized plan. Bind each approved action to its exact target, version, refs, remote, prerequisites and reviewed input or explicitly bounded final validated fixes. Account for `main` separately under the standing decision above. Creating and pushing a tag each require explicit approval. Neither a bare release request nor local validation grants unlisted actions. Do not prompt again for a covered action. If scope, destination or risk changes, hold just the affected action for a decision. Never force a release or overwrite an occupied ref.

## Version Sync Checklist

When the human explicitly approves a skill version bump, update these files together:

- `SKILL.md`: `Version: <x.y.z>`
- `plugin.json`: `"version": "<x.y.z>"`
- `README.md`: `Current version`
- `Usage.md`: human-facing version label
- `CHANGELOG.md`: new version heading and dated release section
- `templates/root-AGENTS.md` and `templates/managed-root-AGENTS.md`: every managed block's full `block-version:<x.y.z>-<YYYYMMDD>` value; no file-level version block or visible synced-version prose is required

Also check the managed project guide, examples and installer. Keep historical version mentions where they identify their actual inputs.

Rules:

- Do not bump versions in only human-facing docs while leaving templates or metadata behind.
- Do not change the version number in commit examples unless the example is meant to reflect the current skill version.
- After a version bump, run a repository search for the old version string to catch leftover references before commit.

## Commit Message Rules

Use this format for meaningful `agent-loop` repository commits:

```text
<type>(v<version>): <Chinese summary>

- <concrete behavior/template/reference/scenario/doc change>
- <concrete behavior/template/reference/scenario/doc change>
- <concrete behavior/template/reference/scenario/doc change>
```

Allowed types:

```text
feat, fix, docs, refactor, test, chore
```

Rules:

- Prefer Chinese for the summary and body unless the project context requires English.
- Include the current skill version scope, for example `docs(v1.3.0): 调整 Project Entry Scan 文档结构`.
- Do not use one-line-only commit messages for meaningful behavior, gate, artifact, template, reference, validation, or example changes.
- Use 3-7 bullet lines in the commit body, focused on concrete changes and user/agent-facing behavior.
- Use `docs` for proposals, README, Usage, and explanatory docs.
- Use `feat` for new skill capabilities or artifact behavior.
- Use `fix` for rule loopholes, broken routing, incorrect gates, or misleading templates.
- Use `test` for validation scenarios or pressure tests.
- Use `chore` for metadata, formatting, version alignment, or maintenance-only work.
- Keep the version number unchanged unless the human explicitly approves a version bump.

## Hard Red Lines

- Do not make Delivery Contracts default artifacts.
- Do not allow tasks to become `done` without verification, evidence, review, and drift rules in the skill.
- Do not remove human gates for Delivery Contract file creation/acceptance/breaking changes, submit, pause, close, commit, PR, merge, release, or publish.
- Do not add unsupported `SKILL.md` frontmatter fields unless loader support is confirmed.

## Verification

After edits, run at least:

- `ruby -e 'require "yaml"; YAML.load_file("skills/agent-loop/SKILL.md")'`
- a Markdown fence balance check
- `git diff --check`

## Full Skill Validation

When the human asks for a full validation, logic test, pressure test, scoring report, or pre-release acceptance of `agent-loop`, read and follow `docs/maintenance/full-validation-method.md`.

Also run that method for coordinated changes to the autonomy model, project startup, task or memory conventions, delegation, human decisions or release boundaries. A focused edit may use affected checks only when it does not alter those surfaces.

For an authorized implementation, validation or delivery goal, own the necessary safe local validation, including the full suite and six-domain audit when triggered. Inspect commands and effects, run focused checks first and record the commands, repository/branch/HEAD, tracked and untracked input boundary, environment, cost, targets and claims. When implementation or repair is authorized, diagnose failures, add regression coverage, fix within scope and revalidate the latest inputs without asking again. Changes in relevant input, HEAD, command, environment or target invalidate affected evidence. An interruption supplies no passing evidence. Reassess effects before any retry and do not repeat a failure blindly.

Respect read-only, test-only, declined and one-run instructions. Stop only the affected step for missing authority over substantial additional cost, credentials, external writes, production, dependencies, migrations, destructive effects or scope changes. Ask once with the exact outstanding decision and continue independent safe work. A required coverage gap blocks the corresponding claim. A Git packaging request alone never triggers tests. Disclose predictable Push-triggered CI and do not duplicate that suite locally for Git. A manual rerun needs its own authorization unless already explicitly bounded by the human.

Full validation is a semantic audit plus executable regression testing. Use a real counterexample before repair. Keep executable tests for product behavior and file safety. Use direct exercises for agent judgment. Recheck the affected result after repair, then the complete supported scope at release. Save the Chinese report under `docs/reports/`.

Do not put repository-maintenance validation rules in `references/`, `templates/root-AGENTS.md`, or target-project `.agent-loop/` artifacts. Those surfaces are for the Agent Loop user workflow; this `AGENTS.md` and `docs/maintenance/` govern development of the skill repository itself.

## Single-Feature Validation

When the human asks for a single-feature scoring report, focused logic test, feature pressure test, or feature-only acceptance, read and follow `docs/maintenance/feature-validation-method.md`.

Use the five-domain 100-point model and feature-scoped regression boundary from that method. A single-feature report does not replace mandatory full validation when the change also triggers the Full Skill Validation rules above.
