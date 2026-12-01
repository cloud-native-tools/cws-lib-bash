---
name: improve-skills
description: This skill continuously improves one local Skill from a user-provided Skill description, execution history, user feedback, failure cases, and observed inefficiencies. Use this when the user mentions ["improve skills after use", "skill execution feedback", "refine SKILL.md", "skill retrospective", "skill iteration", "技能执行反馈", "基于执行问题优化skill", "持续改进Skill"]
skill_id: "<SKILL:.specify/skills/improve-skills/SKILL.md>"
classification: external
---

# improve-skills

> **Concurrency obligation（执行义务，按指针抵达）**: this skill is an execution body — before the first real action, run the one-shot assessment (class → carrier → partition), default to concurrent execution for two or more independent units, and when serial name a reason code and record the `requested` / `effective` / `effective_reason` reading. Authored text: `.specify/shared/definitions/subagent-definitions.md` § The Concurrency Obligation; class table: `.specify/shared/declarations/facts/concurrency-class.yaml`; reason codes: `.specify/shared/declarations/facts/serial-reason.yaml`; reading fields: `.specify/shared/declarations/facts/effective-concurrency.yaml`. This body restates none of their rules.

## Goal

Continuously improve one existing local Skill from a user-provided Skill description and evidence from real executions. The expected result is a focused Skill update that fixes observed problems, captures reusable lessons, and makes the next execution more reliable.

Goal anchor (Constitution Principle XIII): this skill is a Better-Harness instrument — improving a Skill strengthens the **Controlled Execution** dimension (the supported, repeatable path the Skill provides) and closes the **Learning Capture** loop; goal model in the shared harness guide (`.specify/shared/guidelines/better-harness.md`, when present).

## Core Action — Self-Optimization Grant（赋予自我优化的能力）

Every loop makes one grant decision for the target: can this Skill learn from its own repeated attempts, and does its instruction carry the **self-optimization flywheel** — 尝试 → 记录 → 优化 → 沉淀（一回生二回熟）— so each later run starts from what earlier runs learned? Granting or repairing that capability is a core deliverable of the loop, not an optional extra. It is a runtime capability, **not** the Self-Improvement model, and it controls baseline capability (what the Skill consults and deposits) without restructuring the Skill at run time; when the target cannot carry it, record the reason. Model, applicability gate, grant checklist, anti-patterns and blueprint: [`./references/self-optimization-grant.md`](./references/self-optimization-grant.md).

## Input Contract

The input is a description of the Skill to improve. It must be interpreted as follows:

- **Target identifier**: identify exactly one local Skill by `skill_id`, frontmatter `name`, canonical path, or Skill directory name. This skill declares **only the parameter and its meaning**; the accepted forms, the normalization order, the disambiguation rules and the failure table are owned by `.specify/shared/definitions/skill-reference-definitions.md` — reach them there and disclose both the raw and the normalized identifier in the run's output. A slash form names the command surface, not a routing instruction. If multiple Skills match or no local Skill can be found, ask one targeted clarification before editing.
- **Optimization direction**: extract the requested direction when present (execution failures, efficiency, input/output clarity, tool usage, validation strength). If absent, infer it only from concrete execution history and user feedback.
- **User emphasis — highest priority**: the user's optimization descriptions are the highest-priority input. They receive a dedicated application pass (Workflow step 6) and outrank this skill's built-in optimization defaults; the only bound is the normative red lines (step 6's conflict rule).
- **Batch mode** (a *set* of Skills or a whole directory): run **one** batch pass — evidence collected once, per-skill candidates frozen, mechanical sanctioned conformance edits preferred over speculative rewrites, mirrors verified once at the end; never loop the full workflow N times blindly.
- **Triage ownership (single or batch)**: a Skill absent from *this* repo is not automatically out of scope — resolve where it lives and process it there when the user owns it; a user-supplied path outside the position ladder is acceptable for this **edit-class** operation (the execution trust boundary belongs to `run-skills`), and the resolved **absolute** path is recorded. A dispatched Trainee resolves its own subject from the work text and MUST NOT hand that resolution back to the caller.
- **Intent routing guard**: if the intent is to *monitor/score an ongoing execution* rather than modify a Skill, this is the wrong entry point (editing conflicts with monitoring's zero-write red line) — route to a `continuous` team and say why.

Batch procedure, ownership resolution, and routing rationale: [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Input Contract`.

## Workflow

总体流程:**调研(步骤 2–3)→ 按规范优化(步骤 4–5)→ 按用户要求优化(步骤 6)→ 最终检查(步骤 8)**;步骤 1/7/9 是识别、落盘与报告框架。

1. **Identify the target Skill, optimization direction, and execution window**
   - Resolve the description to exactly one local Skill (`skill_id` / frontmatter `name` / canonical path / directory name). For “this Skill”, infer from the active file or recent conversation, then verify it resolves uniquely.
   - Treat the target's **resolved canonical path** as the source of truth (Spec Kit installs: `.specify/skills/<name>/SKILL.md`); a compatibility entrypoint (`.github/skills/<name>`) is never the canonical copy. **Re-read the canonical file before editing** — a user edit, formatter, or refresh script may have changed it.
   - Carry the optimization direction through evidence, analysis, edits, validation, and reporting. Define the execution window: current conversation, last run, failed command output, user correction, test failure, or recent edits.
   - When improving `improve-skills` itself, use the most recent improvement loop as the window and do not reapply a lesson already applied unless new evidence shows the previous fix was insufficient.

2. **调研实现 — research the Skill's current implementation (before any optimization action)**
   - Read the full implementation: `SKILL.md` + `references/` + `.specify/scripts/` + `assets/`; run `python3 ${SKILL_HOME}/scripts/skill-shape.py <SKILL.md>` for the objective shape verdict.
   - Assess strengths and weaknesses **from the implementation's own perspective**, beyond norm conformance: which mechanisms are load-bearing, which sections are dead weight, where the workflow leaks decisions, which prose is deterministic logic in disguise, what optimization space remains.
   - Record a research note (strengths / weaknesses / optimization space) before any edit; every later keep/change/drop decision traces back to it. Conformance-only optimization without this research is theater. Method detail: [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Step 2`.
   - **Where does the policy take its value?** Read the target's referenced environment files (the inputs it consumes, the outputs it writes, the config or target directories it names) with its body: does the body hard-code an environment path, a user directory or a default landing point, or does a needed rule live only in those outside files? A hard-coded value is a misplaced policy (§ `.specify/shared/definitions/mechanism-policy-definitions.md` § Misplacement Symptoms); reuse their judgement, do not restate it.

3. **调研证据 — measure execution effectiveness (evidence-step A/B)**
   - **When the Spec Kit evidence stack is present** (`.specify/shared/workflow/evidence-step.md` + `evidence-utils.py`; single source of truth — do not restate its rules here): execute Step A/B per it — reuse fresh findings via `--action latest --target skill:<name>`, or collect via `--action collect --target skill:<name> --lanes all` (session + feedback lanes carry the strongest signals). **Standalone deployments** have no evidence engine: skip the lane machinery and build the candidate list from the execution-window evidence instead.
   - Triage findings by `evidenceState`, then **freeze the candidate list** — later steps must not add or drop candidates. Red lines: `Unobserved` items are recorded only and MUST NOT be treated as defects; counting signals MUST NOT directly generate optimization points.
   - **`policy source missing or ambiguous`** is a candidate category raised from the survey above with the evidence-derived candidates **before the freeze**, never added after it. It MUST NOT inherit the skill's hard-coded value as the policy (§ `.specify/shared/definitions/mechanism-policy-definitions.md` § Consumption Contract, prohibition 1); the direction is that the policy come from the user or the environment at run time — a caller-supplied parameter, asked for when absent.
   - **Self-optimization grant (standing candidate)** — from the step-2 survey, decide `grant` / `repair` / `not-applicable` with the reason **before the freeze**: can the target learn from repeated attempts, and does its instruction already wire entry lookup → attempt record → distillation → consolidated state → drift rollback? A grant is a capability addition, not a defect claim. Design rules: [`./references/self-optimization-grant.md`](./references/self-optimization-grant.md).
   - Supplementary evidence from the execution window, runtime failures and silent under-extraction as first-class evidence, and the degenerate-evidence fallback: [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Step 3`. If evidence is insufficient, ask one targeted question about what failed, what was inefficient, or what should happen differently next time.

4. **Organize improvement items**
   - Give the user's stated optimization direction a dedicated analysis pass: confirm what is already satisfied, what is missing, and which edits address the request.
   - Group observations by failure mode: trigger/discovery, scope inference, missing context, wrong tool choice, unsafe step, unclear output, validation gap, resource/reference issue, **constraint non-compliance** (diagnose as a constraint-*placement* problem per [`./references/constraint-placement.md`](./references/constraint-placement.md) before rewording the rule), or **cross-skill ownership boundary**.
   - For each item, record: symptom, likely cause in the Skill instructions, desired next behavior, and the section to change. An item deferred for lack of evidence names the concrete evidence that would unlock it.
   - **Red-line conformance gate (proactive, mandatory)** — run `python3 ${SKILL_HOME}/scripts/redline-check.py <target SKILL.md>`: it collects the target's attributes (automation / sensitive-info / …), fires the red lines bound to each present attribute, and returns PASS or TRIGGERED. A TRIGGERED red line is a **MUST-fix** item — not evidence-gated, not deferrable: remediate it, or record why each flagged signal is a sanctioned, announced exception. Framework, registry, admission rigor, and the HC5 reconciliation: [`./references/red-lines.md`](./references/red-lines.md).
   - Gates before acting — misuse-vs-pitfall gate, fact-check gates (delegation capability / data tables / tier coverage), legacy path idiom detection (bare relative paths / `${SKILL_ROOT}/X` / agent-specific install paths → rewrite as `${SKILL_HOME}/...`), Feedback-section conformance: [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Step 4`.

5. **按规范优化 — correct the root causes with minimal changes**
   - Fix the instruction that caused the observed failure first (wrong arguments, nonexistent paths, invalid formats, missing prerequisite checks); for inefficiency, replace the step with a more direct method, deterministic script, or clearer decision branch. Prefer changing the failing step over adding broad new rules; convert repeated user corrections into explicit decision branches.
   - Apply transferred lessons from references, do not restate them here: DOM/live-surface hardening and ground-truth-over-label extraction → [`./references/hardening-examples.md`](./references/hardening-examples.md); constraint non-compliance → fix placement before wording per [`./references/constraint-placement.md`](./references/constraint-placement.md) (a generic "follow the constraints" reminder is a measured no-op).
   - **Keep `SKILL.md` a contract — for content you REMOVE and for content you ADD.** New detail defaults to `./references/` or `./scripts/`; existing manual content moves out per [`./references/skill-slimming-principles.md`](./references/skill-slimming-principles.md), always **delete-and-absorb**, never delete-and-drop. **Never slim a section a feature spec or contract test mandates inline** — grep the governing spec tree (`.specify/specs/**` in Spec Kit projects) and `tests/contract/**` before moving any named heading. Defer environment-level recovery (auto-install, shell switching, OS branching) to the user — surface the error and the fix command, then stop.
   - **Codify deterministic logic; reserve natural language for judgment** — extract recurring deterministic prose (path derivation, validation, decision trees, transforms) into self-describing `${SKILL_HOME}/scripts/` scripts; judgment stays prose. Criteria and script requirements: [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Step 5`.

6. **按用户要求优化 — apply user-passed requirements with priority**
   - The user's optimization descriptions get a dedicated application pass **after** the norm pass: within the frozen candidate list, user-required edits land first; when a built-in optimization default (slimming preference, structure habit, style norm) conflicts with a user requirement, **the user requirement wins**.
   - **Bound — 不破坏技能规范**: a user requirement must not violate normative obligations (this skill's Hard Constraints, the target's contract-mandated sections, evidence/red-line discipline). On such a conflict, surface it explicitly and propose the closest compliant realization — never silently drop the requirement, never silently break the norm.
   - Priority is decision order, not verification exemption: user-pass edits pass the same step-8 gates. Conflict taxonomy and worked cases: [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Step 6`.

7. **Update the Skill for the next execution**
   - **Both layers before the first edit**: read the policy items this edit depends on (which input it assumes, where the change lands), judge each one, and stop on any that is unstaked — the owner's read-judge-stop check, § Consumption Contract of `.specify/shared/definitions/mechanism-policy-definitions.md`. This runs **before** the first edit below: a stop leaves the target untouched, with no half-edited file. **Policy missing** (the user never said which input or landing point the change assumes) and **environment error** (named but unreadable) are different wordings with different follow-ups — never report one as the other.
   - Edit `SKILL.md` to make the improved behavior executable and checkable. Update frontmatter `description` only when execution feedback shows trigger/discovery mismatch; update `./references/`, `./scripts/`, or `./assets/` only when the evidence shows they will reduce future mistakes. Scripts extracted in step 5 are listed in the Resources table.
   - **Grant or repair the self-optimization flywheel** — when the standing candidate is `grant` / `repair`, install the four-stage loop per [`./references/self-optimization-grant.md`](./references/self-optimization-grant.md): subject key, entry lookup, structured attempt records, distillation, validated consolidated state, drift rollback; wire the entry and exit touchpoints into the target's main flow. Capability control only — never restructure the target's workflow or hand-edit its runtime state.
   - Distill only reusable lessons — no process logs, changelogs, or retrospectives. **Never narrate the document's own history** (`旧文档断言…已证伪` / `重要勘误` frames) — exceptions and rewrite examples: [`./references/skill-slimming-principles.md`](./references/skill-slimming-principles.md) `## No History Narration`.
   - **Rename/removal downstream-wiring checklist**: a rename/consolidation/removal is not done until every downstream pointer moves with it (obsolete-skills list, contract tests, skills-count list, feature history, dogfooded artifacts) and both mirrors are byte-equal. Five-step checklist and move-then-edit ordering: [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Step 7`.
   - **Add-and-wire new failure/lesson knowledge**: a pitfall/troubleshooting row or section added this loop is not done until the target's main flow routes a problem-time reader to it (one pointer line where problems surface — never a restatement). Unwired knowledge is unreachable knowledge. Checklist: [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Step 7`.

8. **最终检查 — validate the improvement loop**
   - Re-read the changed Skill and verify each edit maps to an observed execution issue or a user requirement.
   - **Run the shape gate on every `SKILL.md` you touched** (`python3 ${SKILL_HOME}/scripts/skill-shape.py <SKILL.md>`): exit `0` required, or the report records the Hard-Constraint-3 exception with the step-2 vs step-8 controllable-token numbers and their delta — never finish on a red gate silently.
   - **Re-run the red-line gate** (`python3 ${SKILL_HOME}/scripts/redline-check.py <SKILL.md>`): exit `0`, or record why each remaining signal is a sanctioned exception; no loop finishes with an unremediated triggered red line.
   - **Reference code is executed, not eyeballed**: run or line-trace changed snippets/scripts against a real target; files-exist/links-resolve is not validation — if you cannot run it this loop, mark it as needing runtime validation rather than reporting it verified. When metadata changed, check frontmatter, resource paths, `skill_id`/directory/`name` agreement, and accept a directory-level `.github/skills -> ../.specify/skills` symlink as a valid compatibility entrypoint.
   - **Structural edits run the affected contract tests** (`tests/contract/` of the governing feature) — heading greps are not proof. On a red suite, prove zero regression with a clean-baseline failure-set diff (prefer `git worktree` over `git stash`): [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Step 8`. **Behavior-changing edits get a pressure re-test (RED-GREEN)** per `.specify/skills/create-skills/references/pressure-testing.md`; wording-only or resource-path edits are exempt — state which case applied.
   - Skill-owned executable resources belong in `./scripts/`, never documented as `.specify/scripts/`. **Intervention ledger (evidence-step Step E)**: when the run consumed findings evidence, write `intervention.json` into the baseline evidence-run directory (targetFinding / change / baselineRunId / expectedSignal); never claim "fixed" without the next-run before/after comparison.

9. **Report the feedback-driven changes**
   - Summarize the driving evidence, list changed files and the behavior expected to improve, and note unresolved feedback that needs another real execution to validate.

## Quality Checklist

Use [the Skill quality checklist](./references/skill-quality-checklist.md) to structure execution feedback, root-cause analysis, and validation when the improvement involves more than one observed issue.

## Resource ID

- Canonical ID: `<SKILL:<resolved-path>/SKILL.md>` — Spec Kit installs record `.specify/skills/improve-skills/SKILL.md`; other roots record their own resolved path.
- Canonical Path: the same resolved path.

## Agent-Specific Configuration

### Step 1: Identify Executing Agent

Before executing this skill's workflow, identify which AI agent you are:

| Agent | Detection Signals |
|-------|-------------------|
| **Claude Code** | System prompt contains "Claude Code"; tools include `Agent`, `Edit`, `Bash`, `Read`; `.claude/` directory exists |
| **GitHub Copilot** | Running in VS Code Copilot Chat context; `.github/copilot-instructions.md` loaded; tools include `workspace edit`, `@terminal` |
| **Qoder CLI** | `.qoder/` directory exists; `AGENTS.md` instructions loaded |
| **opencode** | `.opencode/` directory exists |
| **Codex CLI** | `.codex/` directory exists |
| **Hermes Agent** | `.hermes/` directory exists |

If you cannot identify your agent, skip Step 2 and proceed with the standard workflow.

### Step 2: Load Agent-Specific Guidance

If you identified your agent in Step 1, check if a guide exists at `${SKILL_HOME}/references/<agent-slug>-guide.md` (`<agent-slug>` ∈ `claude-code`, `copilot`, `qoder`, `opencode`, `codex`, `hermes`). If it exists, read it and apply the agent-specific tool mappings, best practices, and pitfall avoidances during execution; otherwise proceed with the standard workflow.

### Step 3: Capture Execution Feedback

On a genuine agent-specific obstacle (tool call unavailable, unexpected output format, workaround needed), in a Spec Kit project write a feedback document to `.specify/feedback/improve-skills-<agent-slug>-<YYYY-MM-DDTHH-MM-SS>.md` (standalone deployments instead report the obstacle in the run report) carrying fields `**Source**: improve-skills`, `**Agent**`, `**Timestamp**` (ISO-8601), `**Outcome**` (`success-with-workaround | partial-failure | full-failure`) and sections `## Obstacle` / `## Workaround Applied` / `## Suggested Improvement`. Only generate feedback for a genuine obstacle.

## Resources

| Directory | Contents |
|-----------|----------|
| `${SKILL_HOME}/references/` | `skill-slimming-principles.md`, `loop-playbook.md`, `skill-quality-checklist.md`, `hardening-examples.md`, `constraint-placement.md`, `red-lines.md` (attribute-triggered red-line framework, registry catalogue, admission rigor), `self-optimization-grant.md` (尝试→记录→优化→沉淀 flywheel: applicability gate, grant checklist, anti-patterns, blueprint), `claude-code-guide.md`, `copilot-guide.md` |
| `${SKILL_HOME}/scripts/` | `skill-shape.py` — deterministic L1 shape gate for a `SKILL.md` (token budget, fence ratio, long fences, example sections); exit `0` pass / `10` slim-recommended; `--help` for thresholds and calibration. `redline-check.py` — deterministic attribute-triggered red-line probe (collect attributes → fire bound red lines → verdict `not-applicable`/`gap`/`review`/`compliant`); exit `0` pass / `1` triggered; `--json`, `--scan-all`, `--help` |

## Hard Constraints

Objective conditions for finishing a loop. Each is checkable, not a matter of judgement.

1. **Research before optimization.** No edit happens before the step-2 research note (strengths / weaknesses / optimization space) exists; conformance-only polish without implementation research is not an improvement loop.
2. **User requirements are never silently dropped.** Every user-passed optimization requirement is either implemented, or surfaced as a norm conflict with a closest compliant realization proposed. Priority never exempts the step-8 gates.
3. **Contract shape is gated, not estimated.** Every `SKILL.md` touched this loop must end at `skill-shape.py` exit `0`, or the step-9 loop report must carry a **recorded exception** with two parts: (a) the qualifying case — a contract-mandated inline section (naming the spec/test that mandates it) or a pre-existing over-budget baseline (the file already exited `10` at the step-2 read); and (b) the before/after `est_tokens_controllable` numbers from the step-2 and step-8 gate runs plus their delta. A case named anywhere but the loop report, or named without both numbers, is not a recorded exception — the gate stays red. Case taxonomy and delta mechanics: [`./references/loop-playbook.md`](./references/loop-playbook.md) `## Step 8`. Do not substitute an impression that the file "looks fine".
4. **New detail lands in L2/L3 by default.** Do not add worked examples, full command sequences, or multi-line snippets to `SKILL.md` — write them into `./references/` or `./scripts/` and leave a one-line pointer with an anchor in the body.
5. **Evidence before defect.** Do not label anything a defect without an observed symptom (error text, wrong output, user correction, artifact). `Unobserved` findings are recorded only; counting signals alone never becomes an optimization point.
6. **Capability verified before it is documented.** Before writing a delegation path, data table, or coverage claim, read the delegate's real surface (`--help`, contract, cached facts) and encode honest limitation branches. Do not write values or capabilities from memory.
7. **Reference code is executed, not eyeballed.** Any snippet or script added/changed must be run (or traced line-by-line against the documented API). "File exists" and "links resolve" are not validation — state explicitly when runtime validation is deferred. For detection scripts also run a **reverse case on a domain-legitimate sample** (must NOT flag required syntax) — catching bad samples alone can induce deleting required syntax.
8. **Removal preserves content.** Every slimming move is delete-and-absorb in the same edit; never delete a section and defer relocating its substance.
9. **No claim of "fixed" without before/after.** Improvement outcomes are decided by the intervention ledger's next-run comparison, not by asserting the edit works.
10. **Wrap-up commits verify the staging area.** Before any loop-end commit, `git status --short` and confirm only this loop's files are staged; unstage unrelated pre-staged entries or commit by explicit pathspec — never `git add -A`.
11. **Red lines are mandatory, not recommended.** If `redline-check.py` returns TRIGGERED for the target, the loop MUST NOT finish until every triggered red line is remediated, or each flagged signal is explicitly recorded as a sanctioned, announced exception. Adding a new red line requires passing **all** admission criteria in [`./references/red-lines.md`](./references/red-lines.md) — a general best practice MUST NOT be promoted to a red line (that devalues the real ones).

## Self-Improvement Routing

When the shared self-improvement workflow is present (`.specify/shared/workflow/self-improvement-workflow.md`; Spec Kit deployments), start every run with SI-0 from it; standalone runs skip SI routing and keep the equivalent contract semantics embedded. This skill is an Assisted Improvement executor by default; when the target Skill’s own completed run produced the initiating signal, preserve origin=`self` and use this Skill as the delegated improver. Workflow step 3 is SI-2, step 8 performs SI-6/SI-7, and a later comparable run performs SI-8. Report the current intervention as outcome pending; never call it “improved” before comparison. When improving `improve-skills` itself, keep the target and improver roles explicit and use a separate verifier execution for behavior-changing edits.

## Default Response
- `no_args` (session-or-status-summary): 以自然语言给出「This skill continuously improves one local Skill from a user-provided Skill description」的当前状态或可执行结果摘要；没有可汇总内容时如实说明；不打印 usage 矩阵。
- `unclear_input` (one-clarifying-question): 只提出一个能区分意图的具体问题（目标或范围二选一），不猜测执行；回答后按本技能声明的入口继续。
- `unattended` (honest-stop): 无人值守时如实说明缺少的输入与已完成范围后停止，不阻塞等待、不代为回答。

## Wrap-up

<!-- AUTO-GENERATED by probe-utils.py --action compile-embeds — truth source: .specify/shared/definitions/probe-definitions.md (## Handler / ## HandlerBinding) — fingerprint: 2845f5641171 — do not edit; edit the registry, then recompile -->

**Runtime-mode gate.** If `${SKILL_WORKDIR}/.specify/` does not exist, this skill is running in standalone mode (a non–Spec Kit deployment, e.g. a global agent skills directory) — skip this entire Wrap-up step: no engine call, no feedback entry.

1. Run Determination — `python3 .specify/scripts/python/run-determination.py --action determine --unit-id "skill:improve-skills" --unit-type skill --run-id <RUN_ID> --complexity <COMPLEXITY>`；source args when available: `--session-file <SESSION_FILE> --session-rows <SESSION_ROWS> --tool <TOOL> --proxy-paths <PROXY_PATHS> --token-note <TOKEN_NOTE> --elapsed-ms <ELAPSED_MS> --elapsed-note <ELAPSED_NOTE> --names-current <NAMES_CURRENT> --names-baseline <NAMES_BASELINE> --declared-check <DECLARED_CHECK> --green-check <GREEN_CHECK> --red-first-refs <RED_FIRST_REFS> --collected <COLLECTED> --prev-user-turn-class <PREV_USER_TURN_CLASS> --unresolved-red <UNRESOLVED_RED> --red-source <RED_SOURCE>`
   尖括号为本轮运行时值——代入后照抄执行(占位 = 参数名去 --、转下划线、全大写;渲染集 = 引擎 manifest required + source,身份对已带实值)
2. Exec Quant — `python3 .specify/scripts/python/exec-quant.py --action collect --unit-id "skill:improve-skills" --unit-type skill`；source args when available: `--run-id <RUN_ID>`
3. Feedback Record — `python3 .specify/scripts/python/feedback-utils.py --action record --unit-id "skill:improve-skills" --unit-type skill --run-id <RUN_ID> --review <REVIEW> --points <POINTS>`
4. Threshold Notice — `.specify/shared/workflow/feedback-step.md` § "Threshold prompt protocol (canonical semantics for step 6)"
5. Token Reflection — `.specify/shared/workflow/feedback-step.md` § "Reflection procedure (the embedded step points here)"
6. Closeout — `.specify/shared/workflow/artifact-commit-step.md` § "The `## Close-out` step"
