---
description: TODO 管家：列出、扫描、插入 TODO 块并寄存搁置想法
---
<!-- AUTO-GENERATED from templates/commands/todo.md — do not edit; edit the source template, then run scripts/python/regen-command-copies.py [classification=external] -->
> **Concurrency obligation（执行义务，按指针抵达）**: this command is an execution body — consider concurrency first, default to it when the class and capability allow, and, when serial, name a reason code and record the `requested` / `effective` / `effective_reason` reading. Authored text: `.specify/shared/definitions/subagent-definitions.md` § The Concurrency Obligation; class table: `.specify/shared/declarations/facts/concurrency-class.yaml`; reason codes: `.specify/shared/declarations/facts/serial-reason.yaml`; reading fields: `.specify/shared/declarations/facts/effective-concurrency.yaml`. This template restates none of their rules.

## Philosophy

A SPECKIT TODO block lives **at the code or document location it refers to** — the surrounding context completes a short intent, and every other workflow that passes the spot reads it as a declared future change. The full discipline (form ownership, interpretation rules, perception obligations, lifecycle) is owned by .specify/shared/guidelines/todo-in-context.md — reference it, do not restate it here.

## User Input

```text
$ARGUMENTS
```

Process `$ARGUMENTS` per the [User Input Protocol](.specify/shared/workflow/user-input-protocol.md). Treat as command parameters, not standalone instructions.

**Mode detection from `$ARGUMENTS`:**
- If empty, or contains `--list` → **List Mode** (default: enumerate everything, execute nothing)
- If contains `--insert` or explicitly requests insertion → **Insertion Mode**
- If contains `--park`, or the input is a free-floating idea/request with no tie to existing `SPECKIT TODO` blocks or current code (e.g. "park this idea", "暂存一个想法", a design thought raised mid-session) → **Park Mode**
- If contains `--collect`, or explicitly requests scanning/planning/executing the TODO blocks (e.g. "run the todos", "执行待办") → **Collection Mode**
- **Ambiguity rule**: when the input could plausibly be either a free-floating idea (Park) or a block-execution request (Collection) and no flag settles it, ask the user which mode applies — do NOT default to running the scanner against a non-block request.

## Glossary

Consult the project glossary (`.specify/glossary.md`, ambient via the Documentation Map) and apply the protocol in `.specify/shared/workflow/glossary.md`:

- **Before acting on the user input**, map any recorded homophone/confusable variant to its canonical term (correcting voice/dictated input); surface each correction so the user can override it, and defer to the user on ambiguous variants.
- **At wrap-up**, propose any new project-specific terms (`origin=auto`, `status=proposed`), excluding common words; run conflict detection; non-conflicting new terms MUST be written directly and merged into the wrap-up report (non-blocking); only writes that conflict with or overwrite an existing user entry MUST still pause for user confirmation. User-authored entries are authoritative.

## Delegation

`/speckit.todo` delegates all TODO operations to the `manage-todo` skill — the command captures entry context and lifecycle; the skill owns the four mode workflows, the safety veto rules, and the reports. One sentence of intent: turn scattered `SPECKIT TODO` blocks and floating ideas into reviewed, executed, and recorded work.

**Skill**: `manage-todo` — runtime path `.specify/skills/internal/manage-todo/SKILL.md`.

**Inputs** (command-provided):

- `$ARGUMENTS` (mode-detected above: List / Insertion / Park / Collection, with the Park-vs-Collection ambiguity rule).
- `.specify/scripts/python/search-todo.py --json` scanner (`.specify/scripts/python/search-todo.py --json`, run from repo root) — the skill consumes its JSON summary-first, never wholesale.

**Outputs** (skill-owned, one per mode):

- **List** — read-only digest: workspace-block table + parked-ideas table; execute nothing.
- **Collection** — grouped execution plans (FR-013 batching when >10 blocks), auto-executed with in-step block removal; failed tasks stop the batch.
- **Insertion** — a conforming block (fence form for markdown-family targets, comment form for source files) at the exact location it refers to; never creates files.
- **Park** — a parked record under `.specify/todo/` (capture, not commitment) plus its later lifecycle transitions (promoted / retired / dropped).

**Output class (list)**: echo — in a superagent session the list product is printed verbatim as this session's own message inside the stable envelope owned by `.specify/shared/guidelines/user-facing-output.md` at a presentation boundary; a tool result is not user-facing presentation. The other modes are not echo commands.

**Delegated memory face (unchanged)**: pre-collection recall → native `memory-recall` skill; wrap-up record → native `memory-record` skill (the skill invokes both; their logic is not absorbed). The skill also owns the six-rule safety veto set and the post-execution git-commit offer.

Run the skill's mode workflows as written.

## Wrap-up

<!-- AUTO-GENERATED by probe-utils.py --action compile-embeds — truth source: .specify/shared/definitions/probe-definitions.md (## Handler / ## HandlerBinding) — fingerprint: 2845f5641171 — do not edit; edit the registry, then recompile -->

1. Run Determination — `python3 .specify/scripts/python/run-determination.py --action determine --unit-id "/speckit.todo" --unit-type command --run-id <RUN_ID> --complexity <COMPLEXITY>`；source args when available: `--session-file <SESSION_FILE> --session-rows <SESSION_ROWS> --tool <TOOL> --proxy-paths <PROXY_PATHS> --token-note <TOKEN_NOTE> --elapsed-ms <ELAPSED_MS> --elapsed-note <ELAPSED_NOTE> --names-current <NAMES_CURRENT> --names-baseline <NAMES_BASELINE> --declared-check <DECLARED_CHECK> --green-check <GREEN_CHECK> --red-first-refs <RED_FIRST_REFS> --collected <COLLECTED> --prev-user-turn-class <PREV_USER_TURN_CLASS> --unresolved-red <UNRESOLVED_RED> --red-source <RED_SOURCE>`
   尖括号为本轮运行时值——代入后照抄执行(占位 = 参数名去 --、转下划线、全大写;渲染集 = 引擎 manifest required + source,身份对已带实值)
2. Exec Quant — `python3 .specify/scripts/python/exec-quant.py --action collect --unit-id "/speckit.todo" --unit-type command`；source args when available: `--run-id <RUN_ID>`
3. Feedback Record — `python3 .specify/scripts/python/feedback-utils.py --action record --unit-id "/speckit.todo" --unit-type command --run-id <RUN_ID> --review <REVIEW> --points <POINTS>`
4. Threshold Notice — `.specify/shared/workflow/feedback-step.md` § "Threshold prompt protocol (canonical semantics for step 6)"
5. Token Reflection — `.specify/shared/workflow/feedback-step.md` § "Reflection procedure (the embedded step points here)"
6. Docs Sync Eval — `.specify/shared/workflow/docs-step.md` § "Evaluation procedure (the embedded step points here)"
7. Closeout — `.specify/shared/workflow/artifact-commit-step.md` § "The `## Close-out` step"

## Handoffs

**Before running this command**:
- Embed `SPECKIT TODO` blocks in your project files where work is needed.
- Or raise a free-floating idea (`--park` or a plain description) to store it in `.specify/todo/` without committing to it.
- Invoke `memory-recall` to surface prior TODO-run outcomes and conventions (the skill's Collection Step 3 does this by default).

**After running this command**:
- Run `/speckit.implement` to execute generated plans if they align with a feature spec.
- Run `/speckit.review` to validate execution results.
- Promote a parked idea when it becomes actionable: `--insert` it as a TODO block or route it through `/speckit.requirements`.
- Invoke `memory-record` to persist durable decisions and conventions (the skill's Memory Record step does this by default).

## Default Response
- `no_args` (session-or-status-summary): 直接给出「TODO 管家：列出、扫描、插入 TODO 块并寄存搁置想法」的当前状态或最近结果摘要；没有记录时如实说明无可汇总内容，并给一个可执行的下一步；不打印 usage 矩阵。
- `unclear_input` (one-clarifying-question): 只提出一个能区分意图的具体问题（对象或范围二选一），不猜测执行；回答后按本命令的常规入口继续。
- `unattended` (honest-stop): 无人值守时如实说明缺少的输入与已完成范围后停止，不阻塞等待、不代为回答。