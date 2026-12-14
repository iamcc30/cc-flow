---
name: cc-flow
description: Turn requested software changes into an auditable Understand/Plan/Implement/Test/Review workflow. Use when implementing or modifying features, fixing bugs, refactoring or optimizing code, changing tests/configuration/schemas/dependencies/build or deployment configuration, continuing an active CC Flow task, or initializing/refreshing CC Flow across repositories, including “升级当前项目的 cc-flow”. Do not use for read-only work, standalone documents, routine Git integration, release/tagging, or routine deployment execution unless explicitly invoked or code/configuration changes are required.
---

# CC Flow

Create and operate a durable AI software-development workflow inside each repository. A configured workspace may coordinate several repositories, but each repository remains the source of truth for its own code, rules, task evidence, and approvals.

## Scope

- Invoke implicitly only when the request may change software code, behavior, tests, technical configuration, data schemas, dependencies, build or deployment configuration, or CC Flow itself.
- Continue using it for the remaining Plan, Implement, Test, Review, and Document stages of an already active CC Flow task.
- Do not create or update `.ai/tasks/`, `.ai/progress.md`, or other workflow evidence for read-only questions, explanations, repository exploration, research, reports, summaries, status checks, or standalone document generation. Read only the repository context needed to answer.
- Do not create or update CC Flow evidence for routine merge/rebase/cherry-pick operations, tagging or release execution, or routine deployment of an existing reviewed artifact through an established runbook. These operations still obey normal permission, safety, and production-authorization requirements. If conflict resolution or a failed deployment requires semantic code/configuration changes, enter or resume CC Flow before making those changes.
- Explicit invocation with `$cc-flow` always opts into the workflow. If a read-only conversation later becomes a change request, start the workflow before editing.

## Select the mode

Choose the lightest sufficient mode by impact before reading references or creating files. An explicit invocation, the number of files, the presence of a workspace, or a particular model setting does not determine the mode.

- **Light (快速):** bounded, low-risk, easy-to-verify changes such as local copy, color, icon or spacing adjustments. State the goal briefly, edit, check the affected result and actual diff, then report the result and any gap in one or two sentences. No task directory, automatic initialization, separate report or activity-only progress entry.
- **Compact (标准):** ordinary features, interaction changes and fixes. Keep goal, plan, baseline, targeted regressions and result in one task.md. Cover relevant success and failure paths.
- **Full (严格):** complex changes, coordinated changes across repositories, or high-risk changes to permissions, data integrity, security, payments or compatibility. Follow the full task reference, including human approval for high-risk plans and rollback. A payment button color can be Light; changing how a charge is made is Full.

Reassess on new evidence before wider or riskier edits. Follow stricter repository requirements. Keep an existing task's ID and evidence, escalating its format when necessary. Never create a duplicate record just to change mode.

### Continuing a task

- If a lead or Orca worker supplied a scope, baseline, authorization, acceptance criteria or evidence, verify that it applies to this checkout and reuse it. Resolve only missing or conflicting details. The dispatch supplies context, never extra authority. Keep the repository's required record once, link it from the item and return the result, remaining gaps and evidence. Leave worker placement and reasoning effort to the coordinator.
- For successive edits to the same UI, keep the task, safe workspace and usable preview. Check only the new request and the paths it affects, preserve prior accepted changes, refresh incrementally and show the result promptly. Reuse unchanged analysis. Honor requested device runs and mandatory checks. Finish standalone requests immediately; for a continuing batch, do shared checks and authorized closeout once at the end.
- Stop when the requested behavior, affected regressions, diff review and required gates are satisfied. Reuse prior passing evidence only for checks whose inputs, dependencies, environment and acceptance criteria remain valid. Recheck affected paths, including shared callers, after each relevant change. A gear icon edit needs visual, tap and accessibility checks, not an unrelated external-link journey. Expand on failures or uncertain impact. Never count a skipped check as passed.

### Incremental maintainability review

For source changes, run [the delta check](references/maintainability.md) once on the final diff of the task or continuous batch. Reuse an existing CI or review result for the same inputs. Inspect only new or worsening file size, function length, control nesting, parameter count and cyclomatic complexity. Keep unrelated historical debt for a separate inventory. Thresholds trigger review, never a mechanical split or an automatic rejection. Assess responsibility, coupling and actual regression risk. Respect stronger project gates.

### Git baseline for all modes

At first start, verify the worktree, status, branch, HEAD, upstream and intended integration target. Fetch the relevant refs and compare both with HEAD. Follow the synchronization and failure rules in [the baseline section](references/task-workflow.md#git-baseline). Reuse an equivalent verified handoff for the same active task. Record it once in the Light summary, Compact task.md or Full plan.md.

During uninterrupted iteration confirm the local identity, HEAD, tracked refs and expected diff still match. Ordinary feedback on the same task does not require another fetch. Revalidate on a new task, actual interruption, branch/HEAD/ref or target change, unexpected edits, concurrent activity, missing evidence or when current remote state matters (including integration and release). A cached check describes its recorded commit, not the live remote.

### Compact procedure

Read applicable repository rules and relevant code/tests. Reuse unchanged context, loading architecture/business/profile only when relevant. Do not preload history or stage prompts.

Reuse the matching active record. For a new Compact task in an initialized repository run `.ai/scripts/ai-task-start.sh <slug> "<title>" [owner]` once. It creates task.md at `.ai/tasks/YYYY/MM/DD/HHMMSS-<slug>/`. For a repository without the helpers, use a concise in-conversation record unless initialization was requested.

Clarify only material unknowns. Record the smallest viable plan with concrete evidence. Respect project approval rules; explicit authorization can support not_required for ordinary tasks, never high-risk work. Implement, run risk-appropriate tests, then review the actual diff. Store commands, outcomes, skipped checks and residual risk once; test_status and review_status become passed only with actual evidence. Set DONE only when acceptance and required checks pass. Validate only the active record with ai-task-check.sh, not --all. The checker validates structure, not truth or quality.

Update durable docs only when facts changed, never solely to record activity. Keep logs in artifacts, use links/short failure excerpts. Default to one agent; no extra agent merely to satisfy a stage. If complexity or risk increases, switch to Full before risky edits, preserve the ID and existing evidence, add needed full templates and use protocol v4; do not create a duplicate task.

- **Initialize or refresh a repository:** Read [references/initialize.md](references/initialize.md). “升级当前项目的 cc-flow” means merge the installed skill's current workflow into the current repository, preserving configuration, local rules and history, without extra backups. This is sufficient authorization for that refresh; do not ask the user to restate these defaults. Updating the installed skill itself is a separate request.
- **Multi-repository workspace:** use the relevant entries in `.ai/workspace.yaml` to locate affected repositories. For a local change, follow that repository's mode. For setup, uncertain ownership or coordinated changes, read [references/workspace-workflow.md](references/workspace-workflow.md).
- **Full task only:** Read [references/task-workflow.md](references/task-workflow.md). Its multi-file requirements do not apply to Light or Compact.

Read only the references needed for the current mode. Only coordinated multi-repository changes require linked Full tasks in the coordinator and affected repositories.

## Invariants

- Apply the Git baseline rules above before planning and on resumption. Never silently develop on a stale or unverified baseline.
- Ground important decisions in code, tests, call paths, measurements, or authoritative references. Start with the smallest viable change; added abstraction or dependencies need a confirmed requirement the simple option cannot meet. Future extensibility alone is insufficient.
- Keep one source per fact: Compact uses task.md only; Full separates requirements, decisions, tests, deviations and findings. Link rather than repeat; read historical tasks only on demand.
- Verify relevant documentation against current code, configuration and tests before relying on it; age alone does not prove staleness. Correct affected current facts in the same change, linking to existing authoritative docs instead of copying them. Historical task records describe their original baseline, not current behavior. Keep progress as a current snapshot, not a growing completion log.
- Keep `.ai/` for workflow resources, concise project context and Markdown task evidence. Product tests/fixtures belong in the project's existing test locations; product scripts belong outside `.ai/scripts/`, which is reserved for workflow helpers. Put logs, screenshots, builds and other generated output in existing artifact storage or temporary directories outside `.ai/`; record commands, outcomes and stable evidence links, noting temporary evidence. Do not add parallel reports or automatically move/delete historical files to clean up.
- Do not treat the skill's template as project truth. Copy it into the target repository, then derive project-specific content from evidence.
- Treat a short request such as "add resident registration" as sufficient to start Understand, not implementation. First derive the product goal, user scenario, and success criteria from repository evidence. Ask at most 1–3 concise questions only when missing information would materially change scope, user value, or acceptance; do not repeat facts already available or turn every task into a product interview.
- Treat a user-proposed UI, technology, component, or architecture as a candidate solution unless the user or project evidence makes it a mandatory constraint. Keep the user goal, proposed solution, alternatives, and recommendation distinct.
- Prefer reuse before new implementation: inspect suitable project code and patterns first, then standard-library/framework capabilities and existing dependencies, then mature third-party libraries, and write custom code only when those options are unsuitable. Do not force reuse across incompatible semantics or boundaries. Evaluate any new dependency for fit, compatibility, maintenance, security, license, operational cost, and proportionality.
- For all modes, identify the existing entry point, a representative implementation, and relevant callers before adding a feature. Follow the project's default pattern; a new entry point, abstraction, or implementation style needs a concrete requirement the existing approach cannot meet. A failed name search alone is not evidence of absence: inspect the adjacent business flow. Record this briefly in the existing plan (Light: work summary), not a new checklist or approval stage.
- When replacing an implementation, account for callers, tests, fixtures, configuration and exports; migrate and remove obsolete paths within scope. Necessary coexistence needs a reason, a known owner (or an explicit unresolved ownership issue), and a verifiable exit condition in the same plan. Review must reject unexplained duplication, bypasses of the default entry point, and replacement paths without a migration/retirement plan; regression checks must cover affected existing callers.
- Keep default entry points and reference examples in the existing architecture module table, using verified code rather than inventing a catalog. Enforce mechanically checkable project boundaries through existing lint/tests/CI where practical, on new changes first; do not introduce a generic governance framework or rewrite unrelated legacy code.
- A brief request does not authorize invented business rules, bypassed approval gates, new repositories, external issue/PR creation, pushes, releases, or production changes.
- Preserve existing UI in every mode. Before changing its presentation or interaction, verify that the user explicitly authorized the affected screen, component or flow and the kind of change. If a required UI change falls outside that authorization, describe its impact and ask before editing it. Continue independent in-scope work. Review the actual diff for direct and indirect UI changes, including effects from shared components, themes and navigation, and resolve unauthorized changes introduced by the task before marking it complete. See `.ai/conventions.md` in initialized repositories.
- Preserve existing repository instructions and unrelated user changes. The initializer refuses file conflicts by default; never use `--force` unless the user explicitly authorizes overwriting the listed protocol files.
- During context initialization, inspect only and do not modify product code.
- Do not invent goals, business rules, architecture, commands, owners, approvals, or test results. Mark unknowns and ask only for information that cannot be determined safely.
- Default to `standard + existing`. Recommend a different profile only from project evidence, never change it without confirmation, and never treat a profile change as authorization for an architecture migration.
- For standard and high-risk tasks, honor the repository's planning and approval gates before editing product code.
- Default to one agent. When subagents are available, delegate only if at least two bounded, independent workstreams materially improve speed or quality. Prefer parallel exploration, testing, and review; parallel code edits require disjoint write scopes and stable shared contracts.
- Subagents are temporary workers, not durable task records. Do not create task directories merely to mirror agents; the main agent owns approval, integration, task status, evidence, and documentation, and delegation never expands the task's permissions.
- Record exact verification commands and outcomes. Never present an unrun check as passed.
- Keep secrets, credentials, personal data, and production data out of `.ai/` task records.
- Project-specific `.ai/` files and `AGENTS.md` persist after the skill finishes and govern later work even when the skill is not invoked.

## Bundled resources

- `assets/repository-template/` is the installable repository overlay.
- `assets/workspace-template.yaml` is the starting schema for optional multi-repository coordination.
- `scripts/init-project.sh` installs the overlay without overwriting existing files by default.
- `scripts/init-workspace.sh` creates a workspace configuration draft in an initialized coordinator repository without overwriting an existing configuration.
- After installation, use the repository-local workflow scripts under `.ai/scripts/`; keeping them inside `.ai/` avoids mixing CC Flow helpers with product-owned scripts.
