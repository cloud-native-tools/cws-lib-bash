---
name: manage-features
description: Maintain and refresh the project feature registry — the feature index (`.specify/features.md`) plus the per-feature detail files (`.specify/features/<ID>.md`) — by reconciling it against repo reality under the reconcile model (tolerance band, archive-not-delete, never regress status). Generates/refreshes current features (functional + non-functional), discovers future features via gap analysis, allocates sequential three-digit IDs, instantiates detail files from the template, keeps the index table and the README "Feature List" in sync, and validates. Use this when the user mentions ["feature registry", "features.md", "feature index", "feature list", "feature details", "维护特性", "特性注册表", "特性索引", "特性清单", "更新特性", "特性详情", "reconcile features", "future features", "gap analysis", "DFX", "功能特性"].
classification: internal
skill_id: "<SKILL:.specify/skills/internal/manage-features/SKILL.md>"
---

# manage-features

> **Concurrency obligation（执行义务，按指针抵达）**: this skill is an execution body — before the first real action, run the one-shot assessment (class → carrier → partition), default to concurrent execution for two or more independent units, and when serial name a reason code and record the `requested` / `effective` / `effective_reason` reading. Authored text: `.specify/shared/definitions/subagent-definitions.md` § The Concurrency Obligation; class table: `.specify/shared/declarations/facts/concurrency-class.yaml`; reason codes: `.specify/shared/declarations/facts/serial-reason.yaml`; reading fields: `.specify/shared/declarations/facts/effective-concurrency.yaml`. This body restates none of their rules.


## Goal

Keep the project's **feature registry** converged with what the repo actually delivers:
a durable registry (index + per-feature detail files) that reflects current features,
records credible future gaps, and stays format-clean across repeated invocations. This
skill owns the executable core of `/speckit.feature` — the reconcile model application
and Actions 0–9 — while the command template keeps entry, user-input handling and
lifecycle only.

Canonical extraction source: `.specify/templates/commands/feature.md` § Outline (registry
surfaces + feature classification), § Reconcile model, § Actions, and § Formatting
Requirements. Content moved here verbatim in substance.

## Input Contract

- **Registry surfaces** (the durable artifact space this skill owns):
  1. **Feature detail files**: `.specify/features/<ID>.md` — instantiated from
     `.specify/templates/feature-details-template.md`.
  2. **Feature index**: `.specify/features.md` — one table row per feature.
- **Feature classification**: **functional** (user-facing) vs **non-functional** (quality
  attributes), and **current** (existing) vs **future** (gap-identified, status `Draft`).
- **Repo context must be readable** (README/docs/build config): desired state is computed
  from what the repo actually delivers, so a run without repo context cannot diff.
- **Scope resolution** (one engine, three inputs — see the table in Reconcile Model):
  no args → full-registry reconcile; concrete context (commit/PR/branch) → fan-out
  mining; a feature description → single-target convergence.

## Reconcile Model

The registry is a durable artifact space and this skill is its reconcile engine. The
pattern itself — full loop R0–R6, tiered confirmation, scope zones, anti-patterns — is
owned by `.specify/shared/patterns/reconcile-pattern.md`; read it before designing
changes to this engine. This section records only the registry-specific application.

**Desired state** = what the repo actually delivers (current features) + credible gaps
(future features) + registry format rules; **current state** = the existing index +
detail files. Each run observes, diffs through a tolerance band, and converges:

| Input | Scope | Behavior |
|-------|-------|----------|
| No args | **Full-registry reconcile** | Diff every registry row against repo reality; empty registry → bootstrap from scratch |
| Concrete context (commit/PR/branch) | **Fan-out mining** | Extract feature-relevant facts from the context, triage each to its owning feature row (or a new one) |
| Description | **Single-target convergence** | Locate the matching feature and converge only it |

Three binding rules of the application:

- **Tolerance band**: rows whose Name/Description/Status still match repo reality are
  left untouched — do not rewrite descriptions for cosmetic wording, do not touch
  `Last Updated` on unchanged rows. Unchanged rows stay byte-identical.
- **Archive-not-delete**: never remove a feature row or detail file because the
  capability disappeared from the code — keep the row and mark its status/description
  accordingly (history is part of the registry's value). Writing an archive pointer onto
  a row additionally passes the admission gate (see § Boundaries) — pointer only, never
  a local decision.
- **Never regress status**: registry convergence must not move a feature's status
  backward (e.g. Implemented → Draft) without explicit user confirmation. Narrow
  exceptions exist, taken by pointer: `Implemented → Blocked` and
  `Sealed → Ready for Review` are legal only as audit corrections that cite the evidence
  making the earlier claim false — the exceptions' criteria and their legal shape are owned by
  `.specify/templates/feature-details-template.md` § Canonical Status State Machine
  ("Never regress — two narrow audit corrections"), and this rule copies none of them.
  > Gate probe: gate-feature-status-regression — after the user decision, record firing
  > evidence per `.specify/shared/guidelines/confirmation-gates.md` §门控观察协议
  > (non-blocking).

## Workflow (Actions 0–9)

0. **Determine PROJECT_TYPE and DELIVERY_MODEL** (MUST do first):
   - Infer from repo structure, README/docs, build config.
   - DELIVERY_MODEL: `runtime code` | `document/prompt artifacts` | `hybrid`.
   - This constrains which DFX categories and future features are relevant.

1. **Determine scope**: No args → full-registry reconcile. Concrete context → fan-out
   mining. Description → single-target convergence (table above).

2. **Generate/refresh current features** (functional + non-functional):
   - Functional: tailor to PROJECT_TYPE (CLI: commands/IO/config; Library:
     APIs/extension; Framework: abstractions/scaffolding;
     Microservice: domain/interfaces/workflows).
   - Non-functional: derive from repo's current state.

3. **Discover future features** via gap analysis:
   - Prioritize project-intrinsic features first (what improves core value delivery).
   - For document artifacts: content quality, cross-consumer compatibility, lifecycle,
     authoring experience.
   - For runtime code: apply the DFX Catalog from
     `.specify/shared/constants/dfx-catalog.md` (category applicability, typical
     evidence, and the 8–12-per-run cap live there — do not restate them here).
   - Avoid over-design: don't propose runtime DFX for document-only projects.
   - Future features: status `Draft`, max 8–12 per run.

4. **Apply updates** per scope, honoring the tolerance band (unchanged rows stay
   byte-identical) and the never-regress-status rule.

5. **Allocate IDs**: Sequential three-digit FEATURE_ID from scanning
   `.specify/features/*.md`.

6. **Instantiate/update detail files**: From `.specify/templates/feature-details-template.md`,
   replace all placeholders, remove unused ones (placeholder glossary and replacement
   rules are owned by that template). Dates ISO format.

7. **Update `.specify/features.md`**: Table with
   `ID | Name | Description | Status | Feature Details | Last Updated`. Auto-derive
   FEATURE_COUNT from table row count — recompute on every write, never hand-maintain
   (the auto-derive contract is owned by `.specify/templates/feature-index-template.md`).

8. **Sync README**: Generate/replace the "Feature List" section split into Functional
   and Non-functional.

9. **Validate & report residuals**: No leftover placeholders, unique sequential IDs,
   valid dates, correct markdown tables. Close with a brief residual report: rows
   converged / rows tolerated (unchanged) / new rows added / items needing user
   decision. If nothing changed, say so plainly.

## Formatting Requirements

- Feature names: 2–5 words
- Index table: single header row, all columns, aligned pipes
- Status vocabulary: `Draft` | `Planned` | `Implemented` | `Blocked` | `Ready for Review` | `Sealed` | `Completed`
- Feature detail links: `.specify/features/[FEATURE_ID].md`
- Do NOT modify templates; only instantiate copies

## Boundaries

- **Status advancement** is not this skill's job beyond recording what repo reality
  already shows: the canonical transition table (Draft → Planned owner `/speckit.plan`,
  Planned → Implemented owner `/speckit.implement`, etc.) lives in
  `.specify/templates/feature-details-template.md` § Canonical Status State Machine.
  This skill records statuses per that machine and never regresses them (rule above);
  the extension-slice rule there also forbids `Implemented → Planned` on extension work.
- **Requirements authoring** is not this skill — that is `/speckit.requirements`. The
  registry tracks feature metadata; requirement specs live under `.specify/specs/`.
- **Templates are read-only inputs** (`.specify/templates/feature-details-template.md`,
  `.specify/templates/feature-index-template.md`): instantiate copies, never edit the
  template files themselves.
- **Archive-pointer admission is queried, never decided here**: writing an archive
  pointer onto a feature row (the `Relocated` form — the row is retained while its
  capability is absorbed elsewhere, e.g. "merged into <NNN>") is an archive action.
  Before writing the row, query the single admission owner:
  `python3 .specify/scripts/python/seal-utils.py --action archive-gate --spec-dir .specify/specs/<target> --json`.
  Exit `0` → the pointer may be written. Exit `1` (refused) or Exit `2`
  (input/environment error) → refuse by name: surface the engine's verdict and `reason`
  and the `/speckit.seal` pointer, and leave the row unchanged. Registry reconcile stays
  with this skill; the admission criterion is never re-implemented here.

## Programmatic Contract
- `invocation`: 以显式路径加载 `.specify/skills/internal/manage-features/SKILL.md` 并遵照正文执行（不经人类聊天入口）
- `inputs`: 见本技能 `## Input Contract`
- `outputs`: 本技能正文声明的产出（报告 / 制品 / 写集），不产生声明之外的输出
- `failure`: fail-closed：无法解析输入、制品无效或路径越界时停在本层并返回可行动错误；可执行体的退出码语义不变
- `human_entry`: `/speckit.feature`

## Wrap-up

<!-- AUTO-GENERATED by probe-utils.py --action compile-embeds — truth source: .specify/shared/definitions/probe-definitions.md (## Handler / ## HandlerBinding) — fingerprint: 2845f5641171 — do not edit; edit the registry, then recompile -->

**Runtime-mode gate.** If `${SKILL_WORKDIR}/.specify/` does not exist, this skill is running in standalone mode (a non–Spec Kit deployment, e.g. a global agent skills directory) — skip this entire Wrap-up step: no engine call, no feedback entry.

1. Run Determination — `python3 .specify/scripts/python/run-determination.py --action determine --unit-id "skill:manage-features" --unit-type skill --run-id <RUN_ID> --complexity <COMPLEXITY>`；source args when available: `--session-file <SESSION_FILE> --session-rows <SESSION_ROWS> --tool <TOOL> --proxy-paths <PROXY_PATHS> --token-note <TOKEN_NOTE> --elapsed-ms <ELAPSED_MS> --elapsed-note <ELAPSED_NOTE> --names-current <NAMES_CURRENT> --names-baseline <NAMES_BASELINE> --declared-check <DECLARED_CHECK> --green-check <GREEN_CHECK> --red-first-refs <RED_FIRST_REFS> --collected <COLLECTED> --prev-user-turn-class <PREV_USER_TURN_CLASS> --unresolved-red <UNRESOLVED_RED> --red-source <RED_SOURCE>`
   尖括号为本轮运行时值——代入后照抄执行(占位 = 参数名去 --、转下划线、全大写;渲染集 = 引擎 manifest required + source,身份对已带实值)
2. Exec Quant — `python3 .specify/scripts/python/exec-quant.py --action collect --unit-id "skill:manage-features" --unit-type skill`；source args when available: `--run-id <RUN_ID>`
3. Feedback Record — `python3 .specify/scripts/python/feedback-utils.py --action record --unit-id "skill:manage-features" --unit-type skill --run-id <RUN_ID> --review <REVIEW> --points <POINTS>`
4. Threshold Notice — `.specify/shared/workflow/feedback-step.md` § "Threshold prompt protocol (canonical semantics for step 6)"
5. Token Reflection — `.specify/shared/workflow/feedback-step.md` § "Reflection procedure (the embedded step points here)"
6. Closeout — `.specify/shared/workflow/artifact-commit-step.md` § "The `## Close-out` step"
