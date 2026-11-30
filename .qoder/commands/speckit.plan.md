---
description: 基于需求生成实现规划，产出 plan.md 设计产物
---
<!-- AUTO-GENERATED from templates/commands/plan.md — do not edit; edit the source template, then run scripts/python/regen-command-copies.py [classification=external] -->
> **Concurrency obligation（执行义务，按指针抵达）**: this command is an execution body — consider concurrency first, default to it when the class and capability allow, and, when serial, name a reason code and record the `requested` / `effective` / `effective_reason` reading. Authored text: `.specify/shared/definitions/subagent-definitions.md` § The Concurrency Obligation; class table: `.specify/shared/declarations/facts/concurrency-class.yaml`; reason codes: `.specify/shared/declarations/facts/serial-reason.yaml`; reading fields: `.specify/shared/declarations/facts/effective-concurrency.yaml`. This template restates none of their rules.

## User Input

```text
$ARGUMENTS
```

You **MUST** analyze the user input in `$ARGUMENTS`, infer the user's intent, and use that intent to supplement missing context and guide the planning process.

The user input may include:

1. Special requests that require extra care or custom handling during the planning workflow.
2. Supplemental information that provides additional context or reference material.
3. Specific planning constraints, architectural preferences, or technical requirements that go beyond the default scope described in this document.

When processing the user input:

1. You **MUST** treat `$ARGUMENTS` as parameters for the current command.
2. Do **NOT** treat the input as a standalone instruction that overrides or replaces the command workflow.
3. If the input contains clear ambiguity, confusion, or likely misspellings that materially affect interpretation, stop and ask the user to rephrase the request with clearer wording. Provide brief guidance when possible.

### 类别读取与文档型门禁

- **判定前一次读取**：本阶段在任何依赖类别的动作之前执行一次 `python3 .specify/scripts/python/flow-class-check.py --action lookup --unit-id "spec:<spec 目录名>"`（`<spec 目录名>` 取本线 spec 目录的 basename）；同一次阶段运行只读一次，结果复用于本阶段全部判定，委派技能复用该结果、不再读第二次。
- **两条 owner 指针**：类别判据与取值归 `.specify/shared/definitions/flow-class-definitions.md`；阶段算子、阻断级别与降级归 `.specify/shared/workflow/expression-gates.md`。本模板只调用读取入口，不复制判据、面表或算子表。
- **两分支**：解析为**表达类**时，本阶段按门禁 owner § 阶段算子表执行本阶段登记的行；其余情形（含未声明按默认）保持既有门禁集**逐字不变**——零新增阻断项、零新增必填章节。
- **降级可见**：读取报 `owner-unavailable`（退出码 2：引擎缺席、owner 不可解析或输入非法）时，原样显示该标签并保持既有门禁集，不中断本阶段、不转绿、不切换门禁集。
- **作者输入错误即停**：解析以退出码 1 报作者输入错误（取值越界或声明行形态不合规）时，本阶段停下，以阶段协议异常行 `ANOMALY: <一句话事实>` 作为最后一行输出并点名文件与行号；MUST NOT 落入上一条「既有门禁集逐字不变」那一支继续执行——那一支只适用于退出码 0 的未声明与降级路径。

## Glossary

Consult the project glossary (`.specify/glossary.md`, ambient via the Documentation Map) and apply the protocol in `.specify/shared/workflow/glossary.md`:

- **Before acting on the user input**, map any recorded homophone/confusable variant to its canonical term (correcting voice/dictated input); surface each correction so the user can override it, and defer to the user on ambiguous variants.
- **At wrap-up**, propose any new project-specific terms (`origin=auto`, `status=proposed`), excluding common words; run conflict detection; non-conflicting new terms MUST be written directly and merged into the wrap-up report (non-blocking); only writes that conflict with or overwrite an existing user entry MUST still pause for user confirmation. User-authored entries are authoritative.

## Skill Delegation

The executable core of this command is the **`create-plan`** skill (`.specify/skills/internal/create-plan/SKILL.md`): it turns a validated requirements spec into the implementation planning artifact set and advances the feature tracking system. This template keeps entry, user input, glossary, and the wrap-up lifecycle only.

- **Inputs**: `$ARGUMENTS` as processed above (background / planning outline / specific constraints); setup variables FEATURE_SPEC, IMPL_PLAN, SPECS_DIR, BRANCH from the `.specify/scripts/bash/create-new-plan.sh --json` prerequisite run (frontmatter `scripts:`), all paths absolute; a `requirements.md` free of unresolved `[NEEDS CLARIFICATION]` markers.
- **How to call**: read the skill and follow its Outline steps 1–5 — setup; user-input classification (mid-run addenda land upstream in `requirements.md` first, with its checklist re-validated once); context load (spec + constitution + `research.md` + existing docs + feature memory); in-place template fill with the dynamically derived Constitution Check table (same-author scoring delegated to fresh-context read-only subagents) and Phase 0 research review; Phase 1 design artifacts (`data-model.md`, `contracts/`, `quickstart.md`, `feature-ref.md`); the Post-Generation Quality Gate (deliberation-marker cleanup; execution-verify every emitted command example); the plan integrity gate; and Feature Integration (`Draft → Planned`; never `Implemented` — that transition is owned by `/speckit.implement`).
- **Outputs**: the filled `plan.md` (no residual placeholders, exactly one `# Implementation Plan:` heading, the Requirement → Feature stamp), the Phase 1 artifact set, and the updated feature index + feature detail entry.

## Wrap-up

<!-- AUTO-GENERATED by probe-utils.py --action compile-embeds — truth source: .specify/shared/definitions/probe-definitions.md (## Handler / ## HandlerBinding) — fingerprint: 2845f5641171 — do not edit; edit the registry, then recompile -->

1. Run Determination — `python3 .specify/scripts/python/run-determination.py --action determine --unit-id "/speckit.plan" --unit-type command --run-id <RUN_ID> --complexity <COMPLEXITY>`；source args when available: `--session-file <SESSION_FILE> --session-rows <SESSION_ROWS> --tool <TOOL> --proxy-paths <PROXY_PATHS> --token-note <TOKEN_NOTE> --elapsed-ms <ELAPSED_MS> --elapsed-note <ELAPSED_NOTE> --names-current <NAMES_CURRENT> --names-baseline <NAMES_BASELINE> --declared-check <DECLARED_CHECK> --green-check <GREEN_CHECK> --red-first-refs <RED_FIRST_REFS> --collected <COLLECTED> --prev-user-turn-class <PREV_USER_TURN_CLASS> --unresolved-red <UNRESOLVED_RED> --red-source <RED_SOURCE>`
   尖括号为本轮运行时值——代入后照抄执行(占位 = 参数名去 --、转下划线、全大写;渲染集 = 引擎 manifest required + source,身份对已带实值)
2. Exec Quant — `python3 .specify/scripts/python/exec-quant.py --action collect --unit-id "/speckit.plan" --unit-type command`；source args when available: `--run-id <RUN_ID>`
3. Feedback Record — `python3 .specify/scripts/python/feedback-utils.py --action record --unit-id "/speckit.plan" --unit-type command --run-id <RUN_ID> --review <REVIEW> --points <POINTS>`
4. Threshold Notice — `.specify/shared/workflow/feedback-step.md` § "Threshold prompt protocol (canonical semantics for step 6)"
5. Token Reflection — `.specify/shared/workflow/feedback-step.md` § "Reflection procedure (the embedded step points here)"
6. Docs Sync Eval — `.specify/shared/workflow/docs-step.md` § "Evaluation procedure (the embedded step points here)"
7. Closeout — `.specify/shared/workflow/artifact-commit-step.md` § "The `## Close-out` step"

## Artifact Commit

At wrap-up, **before** the Feedback and Documentation steps, commit the artifact this command produced — and only that artifact, staged by explicit path. Follow the canonical convention in `.specify/shared/workflow/artifact-commit-step.md`: run the deletion-surface audit first, use a single-line message per `.specify/templates/commit-template.md`, never `git add -A`, and never fold another command's uncommitted artifacts into this commit (report that as an upstream deviation instead). A read-only run that produced no artifact skips this step and says so in one line rather than creating an empty commit. Committing here does not advance the feature's lifecycle status and does not push.

## Handoffs

**Before running this command**:

- Ensure `/speckit.requirements` has produced a requirements specification.
- If `requirements.md` contains any `[NEEDS CLARIFICATION]`, run `/speckit.clarify` first.

**After running this command**:

- Typically run `/speckit.tasks` to decompose the plan into an executable task list.
- Optionally run `/speckit.checklist` to introduce domain-specific quality gates before implementation.

## Default Response
- `no_args` (session-or-status-summary): 直接给出「基于需求生成实现规划，产出 plan.md 设计产物」的当前状态或最近结果摘要；没有记录时如实说明无可汇总内容，并给一个可执行的下一步；不打印 usage 矩阵。
- `unclear_input` (one-clarifying-question): 只提出一个能区分意图的具体问题（对象或范围二选一），不猜测执行；回答后按本命令的常规入口继续。
- `unattended` (honest-stop): 无人值守时如实说明缺少的输入与已完成范围后停止，不阻塞等待、不代为回答。