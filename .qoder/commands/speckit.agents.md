---
description: 单代理操作统一入口：按意图路由创建、优化或运行代理
---
<!-- AUTO-GENERATED from templates/commands/agents.md — do not edit; edit the source template, then run scripts/python/regen-command-copies.py [classification=external] -->
> **Concurrency obligation（执行义务，按指针抵达）**: this command is an execution body — consider concurrency first, default to it when the class and capability allow, and, when serial, name a reason code and record the `requested` / `effective` / `effective_reason` reading. Authored text: `.specify/shared/definitions/subagent-definitions.md` § The Concurrency Obligation; class table: `.specify/shared/declarations/facts/concurrency-class.yaml`; reason codes: `.specify/shared/declarations/facts/serial-reason.yaml`; reading fields: `.specify/shared/declarations/facts/effective-concurrency.yaml`. This template restates none of their rules.

> Compatibility: Follow VS Code Copilot custom agent format for `.agent.md` files.

## User Input

```text
$ARGUMENTS
```

Process `$ARGUMENTS` per the [User Input Protocol](.specify/shared/workflow/user-input-protocol.md). If empty, execute the **Default Behavior (No Arguments)** owned by the run-agent skill (below). If non-empty but intent is ambiguous or unsupported, report the three capabilities (create / refine / run) and request the missing intent (do NOT guess silently).

An explicit `run` with no agent name reports `missing agent name`, the three capabilities (create / refine / run) and the usage line, and dispatches nothing: it MUST NOT infer an agent from conversation context and MUST NOT fall into the no-argument listing behaviour.

## Delegation

`/speckit.agents` is the single entry point for every **single-agent** operation. It recognizes intent from `$ARGUMENTS` and conversation/repo context, routes to the owning skill, and delegates — it does not render any operation inline. An **explicit leading verb** (`run` / `create` / `refine`) wins over context inference. A multi-agent or team intent (parallel / serial / iteration / continuous — "organize/run several agents") MUST NOT be served by this command. Team operations (organize / run multiple agents) are out of scope here → `/speckit.team`.

Load skills by their runtime path (internal skills are path-referenced by the workflow):

| Intent | Skill to load | Inputs | Outputs |
|---|---|---|---|
| **run** an agent, or empty arguments | `.specify/skills/internal/run-agent/SKILL.md` | `run <agent-name> [task]`, or empty (no-argument listing behavior); agent resolved by `name` — `.specify/agents/instances/<name>.agent.md` falling back to `.specify/agents/templates/<name>.agent.md` (instance wins on collision), plus `.specify/agents/execution/configs/<name>.yaml` when present | A live, independent Agent Execution dispatched as a subagent (execution mode per `.specify/shared/definitions/subagent-definitions.md`) with the fast-fail injection clause verified at dispatch, result relayed back to the user; or the no-argument listing + contextual suggestions + capability summary (non-destructive) |
| **create** a new agent | `.specify/skills/internal/create-agent/SKILL.md` | The `AgentAuthoringRequest` (layer/kind: `role` / `supervisor` / `custom` / `project-custom`; ask ONE elicitation question if the mode is genuinely ambiguous; layer resolved if unambiguous); existence check across `.specify/agents/{templates,instances}/<name>.agent.md` — absent → create; an existing definition is never silently overwritten (reuse-first / refine instead, per the skill) | The authored definition written to the layer's canonical store (`.specify/agents/{templates,instances}/`); trigger teaching — reach the host registration surface via `specify render-agents --ai <tool>` (init is the first-install entry, not the re-render path) |
| **refine** an existing agent | `.specify/skills/internal/improve-agent/SKILL.md` | The target artifact (`.specify/agents/templates/<name>.agent.md`, `.specify/agents/instances/<name>.agent.md`, or `.specify/agents/execution/configs/<name>.yaml` — layer mandatory and explicit) + evidence of what to improve | Targeted, evidence-based edits applied to the definition, taking effect on subsequent `run` invocations |

Ambiguous or unsupported intent → reports the three capabilities (create / refine / run) and requests the missing intent without executing any mode; for teams direct to `/speckit.team`.

**Settlement pointer**: every dispatched execution settles per `.specify/shared/definitions/superagent-definitions.md` § Termination — the run-agent skill carries the carrier obligations, and this template carries no settlement table of its own.

The authoring baseline (frontmatter vocabulary, valid file locations, validation rules, Role × Stage × Type conceptual model) is owned by these skills and `.specify/shared/definitions/agent-definitions.md` — it is not restated in this template.

## Handoffs

**Before**: Optional `/speckit.skills` if an agent depends on a new skill. Optional `/speckit.tools` for tool records.

**After**: Run `/speckit.instructions` to sync discoverability.

## Default Response
- `no_args` (session-or-status-summary): 直接给出「单代理操作统一入口：按意图路由创建、优化或运行代理」的当前状态或最近结果摘要；没有记录时如实说明无可汇总内容，并给一个可执行的下一步；不打印 usage 矩阵。
- `unclear_input` (one-clarifying-question): 只提出一个能区分意图的具体问题（对象或范围二选一），不猜测执行；回答后按本命令的常规入口继续。
- `unattended` (honest-stop): 无人值守时如实说明缺少的输入与已完成范围后停止，不阻塞等待、不代为回答。