---
description: 技能管理编排入口：委托创建或优化对应技能
---
<!-- AUTO-GENERATED from templates/commands/skills.md — do not edit; edit the source template, then run scripts/python/regen-command-copies.py [classification=external] -->
> **Concurrency obligation（执行义务，按指针抵达）**: this command is an execution body — consider concurrency first, default to it when the class and capability allow, and, when serial, name a reason code and record the `requested` / `effective` / `effective_reason` reading. Authored text: `.specify/shared/definitions/subagent-definitions.md` § The Concurrency Obligation; class table: `.specify/shared/declarations/facts/concurrency-class.yaml`; reason codes: `.specify/shared/declarations/facts/serial-reason.yaml`; reading fields: `.specify/shared/declarations/facts/effective-concurrency.yaml`. This template restates none of their rules.

> `/speckit.skills` is the orchestration entrypoint for Skill management. It delegates to `create-skills` (new) or `improve-skills` (existing, with a mandatory spec-compliance modernization pass first); it never authors or edits a Skill inline.

## User Input

```text
$ARGUMENTS
```

Process `$ARGUMENTS` per the [User Input Protocol](.specify/shared/workflow/user-input-protocol.md). Extract target Skill name (concise command-like identifier: letters, digits, hyphens, underscores).

## Delegation

### Routing

1. **Parse the target Skill** — use the name the user gave; if empty, infer from the conversation or ask one targeted question.
2. **Check existence** — canonical source `.specify/skills/<name>/SKILL.md`.
3. **Route** on the result:

| Condition | Skill | Runtime path |
|-----------|-------|--------------|
| NOT exists | `create-skills` | `.specify/skills/create-skills/SKILL.md` |
| EXISTS(常规改优/两阶段合规) | `improve-skills` | `.specify/skills/improve-skills/SKILL.md` |
| merge 意图(把一个技能合并进另一个) | `merge-skills` | `.specify/skills/merge-skills/SKILL.md` |
| 教练意图(先给预期、再看真实执行、最后给微调) | `coaching-skills` | `.specify/skills/coaching-skills/SKILL.md`；调用形态 `coaching-skills <trainee-name\|trainee-path> <work>` |
| run 意图(运行技能,含未被宿主注册者) | `run-skills` | `.specify/skills/internal/run-skills/SKILL.md` |

### Run intent addressing guard

run 意图即「人类按名/路径寻址一个技能」,其调度是 fail-closed 的机读面闸门:

- **通道声明**: run 意图的调用通道是 `human-chat` —— 由调用方声明,不从措辞推断。命令/脚本按显式路径调用机读技能属 `programmatic` 通道,走该技能的 `## Programmatic Contract`,不经过本闸门。
- **路由前查询**: 按上表路由之前 MUST 先执行一次 `python3 .specify/scripts/python/surface-interface-check.py --action lookup --unit-id "skill:<name>" --format json`(`<name>` 为解析出的技能名)。
- **判定在 lookup 结果域上全函数**(四支,无第五支):
  1. `found-external` → 按上表路由,执行外部技能;
  2. `found-internal` + `human-chat` → **fail-closed**:点名该技能声明的 `human_entry`(`/speckit.<stem>`);声明为 `none` 时以字面量 `none` 如实说明「该机读面无对应人读入口」;MUST NOT 执行该技能的任何部分;
  3. `not-found` / `unclassified` → 停下并点名原因(`not-found` / `unclassified`),给一个可执行的下一步(创建或先声明分类);
  4. 引擎错误(退出码 2 或清单不可读)→ 停下并点名原因(`owner-unavailable` / 引擎错误),MUST NOT 降级为猜测执行。
- **零半程动作**: fail-closed 分支 MUST NOT 派发执行体、MUST NOT 写入文件、MUST NOT 取得并发占位、MUST NOT 以等价动作替代。

### `create-skills` — new Skill

- **Input**: the parsed Skill name + capability description (or empty — the skill then distills from conversation history).
- **What it owns**: the full creation workflow — runtime-mode detection, scaffolding (start from `.specify/templates/skills-template.md`), frontmatter and `${SKILL_HOME}`/`${SKILL_WORKDIR}` path conventions, identity finalization (`skill_id`), validation, pressure test, and the built-in agent propagation (Skill Enablement) with its guard/analyze/match/apply invariants.
- **Output**: a new `.specify/skills/<name>/SKILL.md` (+ optional `.specify/scripts/`, `references/`, `assets/`) and the skill's completion report (paths, `skill_id`, propagated agents, validation results).

### `improve-skills` — existing Skill (two-phase pass)

- **Phase A — spec-compliance modernization (mandatory before any optimization)**: run the compliance pass against the rules `improve-skills` owns — canonical path, directory structure, frontmatter, path conventions, legacy idiom migration (`./X` → `${SKILL_HOME}/X`, `${SKILL_ROOT}/X` → `${SKILL_HOME}/X`), discoverability, hygiene. The rules are the skill's truth source; apply them there, do not restate them here.
- **Phase B — user-requested refinement**: standard `improve-skills` workflow.
- **Input**: target Skill identity (name / `skill_id` / canonical path) + optimization direction.
- **Output**: the updated Skill package with `improve-skills`' final-check verdicts (shape gate, red-line gate, contract suite).

For detailed path conventions (`${SKILL_HOME}` / `${SKILL_WORKDIR}` semantics, computation idioms, nested invocations), see `.specify/skills/create-skills/SKILL.md`. For agent-specific operational guidance, see `.specify/shared/workflow/agent-configuration.md`.

### `run-skills` — run a Skill (including unregistered ones)

- **Input**: `run-skills <名称|路径>` — a skill name or canonical path; resolution, trust boundary, best-effort registration hint, and runtime-mode gating are the skill's own procedure (self-contained body).
- **Output**: the target skill executed per its own `SKILL.md`, its outputs relayed back; a non-blocking hint when the target may be slash-invocable directly.

## Wrap-up

<!-- AUTO-GENERATED by probe-utils.py --action compile-embeds — truth source: .specify/shared/definitions/probe-definitions.md (## Handler / ## HandlerBinding) — fingerprint: 2845f5641171 — do not edit; edit the registry, then recompile -->

1. Run Determination — `python3 .specify/scripts/python/run-determination.py --action determine --unit-id "/speckit.skills" --unit-type command --run-id <RUN_ID> --complexity <COMPLEXITY>`；source args when available: `--session-file <SESSION_FILE> --session-rows <SESSION_ROWS> --tool <TOOL> --proxy-paths <PROXY_PATHS> --token-note <TOKEN_NOTE> --elapsed-ms <ELAPSED_MS> --elapsed-note <ELAPSED_NOTE> --names-current <NAMES_CURRENT> --names-baseline <NAMES_BASELINE> --declared-check <DECLARED_CHECK> --green-check <GREEN_CHECK> --red-first-refs <RED_FIRST_REFS> --collected <COLLECTED> --prev-user-turn-class <PREV_USER_TURN_CLASS> --unresolved-red <UNRESOLVED_RED> --red-source <RED_SOURCE>`
   尖括号为本轮运行时值——代入后照抄执行(占位 = 参数名去 --、转下划线、全大写;渲染集 = 引擎 manifest required + source,身份对已带实值)
2. Exec Quant — `python3 .specify/scripts/python/exec-quant.py --action collect --unit-id "/speckit.skills" --unit-type command`；source args when available: `--run-id <RUN_ID>`
3. Feedback Record — `python3 .specify/scripts/python/feedback-utils.py --action record --unit-id "/speckit.skills" --unit-type command --run-id <RUN_ID> --review <REVIEW> --points <POINTS>`
4. Threshold Notice — `.specify/shared/workflow/feedback-step.md` § "Threshold prompt protocol (canonical semantics for step 6)"
5. Token Reflection — `.specify/shared/workflow/feedback-step.md` § "Reflection procedure (the embedded step points here)"
6. Docs Sync Eval — `.specify/shared/workflow/docs-step.md` § "Evaluation procedure (the embedded step points here)"
7. Closeout — `.specify/shared/workflow/artifact-commit-step.md` § "The `## Close-out` step"

## Handoffs

**After**: Run `/speckit.instructions` to update discovery metadata.

## Default Response
- `no_args` (session-or-status-summary): 直接给出「技能管理编排入口：委托创建或优化对应技能」的当前状态或最近结果摘要；没有记录时如实说明无可汇总内容，并给一个可执行的下一步；不打印 usage 矩阵。
- `unclear_input` (one-clarifying-question): 只提出一个能区分意图的具体问题（对象或范围二选一），不猜测执行；回答后按本命令的常规入口继续。
- `unattended` (honest-stop): 无人值守时如实说明缺少的输入与已完成范围后停止，不阻塞等待、不代为回答。