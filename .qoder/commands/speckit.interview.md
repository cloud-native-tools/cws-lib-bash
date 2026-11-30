---
description: 对目标产物执行多轮收敛访谈（定向访谈与漫游访谈）
---
<!-- AUTO-GENERATED from templates/commands/interview.md — do not edit; edit the source template, then run scripts/python/regen-command-copies.py [classification=external] -->
> **Concurrency obligation（执行义务，按指针抵达）**: this command is an execution body — consider concurrency first, default to it when the class and capability allow, and, when serial, name a reason code and record the `requested` / `effective` / `effective_reason` reading. Authored text: `.specify/shared/definitions/subagent-definitions.md` § The Concurrency Obligation; class table: `.specify/shared/declarations/facts/concurrency-class.yaml`; reason codes: `.specify/shared/declarations/facts/serial-reason.yaml`; reading fields: `.specify/shared/declarations/facts/effective-concurrency.yaml`. This template restates none of their rules.

## User Input

```text
$ARGUMENTS
```

Process `$ARGUMENTS` per the [User Input Protocol](.specify/shared/workflow/user-input-protocol.md). Treat as command parameters, not standalone instructions.

## Positioning

`/speckit.interview` is the standalone, general-purpose entry for **interview mode**. The mode itself — design tree, frontier, rounds, question format, fact-vs-decision split, write-through, ledger, exit gate, anti-patterns — is defined once in `.specify/shared/patterns/interview-pattern.md`. **Read that document and follow it; never restate or re-derive its rules here.** This command owns only the *invocation*: resolving the run mode, the target artifact, and the ledger, then running the loop to the exit gate.

Use it when the information needed lives in the user's head and the decisions branch. It is **not** a clarification pass with a question cap (`/speckit.clarify`), not a design generator (`/speckit.plan`), and not an artifact-space converger (`/speckit.docs`, `/speckit.feature`).

**Against `/speckit.clarify` specifically** — both ask the user questions, and the difference is the answer space. Clarify *澄清*: the space is already bounded by the artifact and its taxonomy, so it asks **closed** questions (options table + a **Recommended** pick) and the user ratifies. This command *采访*: the space is unknown and discovering it is the point, so it asks **open** questions and the user originates. Presenting options here would presuppose the very thing being elicited.

## Glossary

Consult `.specify/glossary.md` and apply `.specify/shared/workflow/glossary.md`: map recorded homophone/confusable variants to canonical terms before acting, surfacing each correction. Vocabulary discipline matters more here than in most commands, and it runs **both ways**:

- **Inbound** — an interview records the user's own words into a durable artifact, so a misheard proper noun propagates into every downstream decision.
- **Outbound** — questions must use the glossary's **canonical** term for a concept. Which terms may stand unexplained, how each is glossed at first use, and what context a question must carry for a reader who opens it alone days later are defined once in `.specify/shared/guidelines/user-facing-comprehension.md`; its condition sets MUST NOT be restated here.

At wrap-up propose new project-specific terms (`origin=auto`, `status=proposed`) with user confirmation.

## Skill Delegation

The executable core of this command is the **`run-interview`** skill (`.specify/skills/internal/run-interview/SKILL.md`). The interview mode itself stays defined once in `.specify/shared/patterns/interview-pattern.md` — the referenced design authority (read it, follow it, never restate or re-derive it); the skill owns the *invocation*: run-mode resolution, target and ledger resolution, and driving the loop to the exit gate. This template keeps entry, positioning, glossary, and the wrap-up lifecycle only.

- **Inputs**: `$ARGUMENTS` as processed above (`[special|informal] [topic or target artifact] [resume]`); context JSON from the `.specify/scripts/bash/check-prerequisites.sh --json --paths-only` prerequisite run (frontmatter `scripts:`); the interview-pattern document as design authority.
- **How to call**: read the skill and follow its workflow steps 1–8 — resolve run mode (Special 专题 / Informal 漫谈, precedence order, never switch silently), resolve the single concrete target (mandatory in Special), writability probe (fail fast), ledger resume (header conventions never renegotiated), summary-first context load, loop I0–I6 driven by `.specify/scripts/python/interview-utils.py` (whole frontier per round as open questions — no option menus, no recommended answers; write-through every round; engine-driven retraction propagation), closing at the exit gate owned by the skill.
- **Outputs**: the converged target artifact plus the decision ledger (`interview-log.md` in a feature context, otherwise `.specify/session/interview-<topic-slug>.md`), and the skill's report surface (rounds run, retractions, conflicts surfaced, mode switches, suggested next command).
- **Behavior rules** are owned by the skill: never fabricate an answer, never ask for a discoverable fact, retraction always available and propagating, conflicts surfaced never silently resolved.

> **Fast Fail 实例指针**:本文件中"即停 / 即中止 / 不得静默降级"一类规则是快速失败纪律的既有**实例**;其判据与两份清单的唯一真源是 `.specify/shared/guidelines/fast-fail.md`(本文件引用它,MUST NOT 复述它)。

## Wrap-up

<!-- AUTO-GENERATED by probe-utils.py --action compile-embeds — truth source: .specify/shared/definitions/probe-definitions.md (## Handler / ## HandlerBinding) — fingerprint: 2845f5641171 — do not edit; edit the registry, then recompile -->

1. Run Determination — `python3 .specify/scripts/python/run-determination.py --action determine --unit-id "/speckit.interview" --unit-type command --run-id <RUN_ID> --complexity <COMPLEXITY>`；source args when available: `--session-file <SESSION_FILE> --session-rows <SESSION_ROWS> --tool <TOOL> --proxy-paths <PROXY_PATHS> --token-note <TOKEN_NOTE> --elapsed-ms <ELAPSED_MS> --elapsed-note <ELAPSED_NOTE> --names-current <NAMES_CURRENT> --names-baseline <NAMES_BASELINE> --declared-check <DECLARED_CHECK> --green-check <GREEN_CHECK> --red-first-refs <RED_FIRST_REFS> --collected <COLLECTED> --prev-user-turn-class <PREV_USER_TURN_CLASS> --unresolved-red <UNRESOLVED_RED> --red-source <RED_SOURCE>`
   尖括号为本轮运行时值——代入后照抄执行(占位 = 参数名去 --、转下划线、全大写;渲染集 = 引擎 manifest required + source,身份对已带实值)
2. Exec Quant — `python3 .specify/scripts/python/exec-quant.py --action collect --unit-id "/speckit.interview" --unit-type command`；source args when available: `--run-id <RUN_ID>`
3. Feedback Record — `python3 .specify/scripts/python/feedback-utils.py --action record --unit-id "/speckit.interview" --unit-type command --run-id <RUN_ID> --review <REVIEW> --points <POINTS>`
4. Threshold Notice — `.specify/shared/workflow/feedback-step.md` § "Threshold prompt protocol (canonical semantics for step 6)"
5. Token Reflection — `.specify/shared/workflow/feedback-step.md` § "Reflection procedure (the embedded step points here)"
6. Docs Sync Eval — `.specify/shared/workflow/docs-step.md` § "Evaluation procedure (the embedded step points here)"
7. Closeout — `.specify/shared/workflow/artifact-commit-step.md` § "The `## Close-out` step"

## Handoffs

**Before**: none — an interview may run at any time, on any artifact. In a feature context it is most useful when `/speckit.clarify` hits its question cap with the decision space still branching.

**After**: determined by what converged — a converged `requirements.md` → `/speckit.plan`; a converged `plan.md` → `/speckit.tasks`; a converged `tasks.md` → `/speckit.implement`; a converged goal → `/speckit.goal` or `/speckit.team`; anything else → the command that owns the target artifact. An Informal interview that surfaced a target worth pinning down hands off to a **Special** interview on it.

## Default Response
- `no_args` (session-or-status-summary): 直接给出「对目标产物执行多轮收敛访谈（定向访谈与漫游访谈）」的当前状态或最近结果摘要；没有记录时如实说明无可汇总内容，并给一个可执行的下一步；不打印 usage 矩阵。
- `unclear_input` (one-clarifying-question): 只提出一个能区分意图的具体问题（对象或范围二选一），不猜测执行；回答后按本命令的常规入口继续。
- `unattended` (honest-stop): 无人值守时如实说明缺少的输入与已完成范围后停止，不阻塞等待、不代为回答。