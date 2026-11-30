---
name: memory-recall
description: Retrieve relevant prior memory before or during a Spec Kit task, using a lightweight local file index (no vectors). Searches short-term working notes in .specify/session/ and long-term knowledge in .specify/knowledge/ by keyword, tag, source, feature, and date, then injects the most relevant entries into context. Pairs with memory-record. Triggers include "回忆", "查找记忆", "recall memory", "what do we know about", "prior decisions".
skill_id: "<SKILL:.specify/skills/internal/memory-recall/SKILL.md>"
classification: internal
---

# memory-recall

> **Concurrency obligation（执行义务，按指针抵达）**: this skill is an execution body — before the first real action, run the one-shot assessment (class → carrier → partition), default to concurrent execution for two or more independent units, and when serial name a reason code and record the `requested` / `effective` / `effective_reason` reading. Authored text: `.specify/shared/definitions/subagent-definitions.md` § The Concurrency Obligation; class table: `.specify/shared/declarations/facts/concurrency-class.yaml`; reason codes: `.specify/shared/declarations/facts/serial-reason.yaml`; reading fields: `.specify/shared/declarations/facts/effective-concurrency.yaml`. This body restates none of their rules.


## Overview
Search the project memory stores and surface the most relevant entries so the current Spec Kit task can build on past decisions, preferences, and working state. This is the *retrieval* half of the memory system; `memory-record` is the capture half. Retrieval uses a plain local JSON index and keyword/tag scoring — there is no vector store.

**Search boundary (P-1)**: retrieval reads only the two memory stores. Runtime stores (feedback, evidence, exec-quant, trigger, retention, renumber, sanitize, housekeeping, coaching, todo, tools, migrate) are records, not memory — they are never traversed, and text that exists only there is never returned.

## When to use
- At the start of a `/speckit.*` command or skill run, to load relevant context before acting.
- Mid-task, when you need prior decisions or conventions on a specific subject.
- When the user asks what is already known/decided about a topic.
- To check whether a user emphasis has occurred before, query the stable `key:<ascii-slug>` tag; the promotion trigger is owned by `.specify/shared/guidelines/knowledge-promotion.md` § 2.

## Workflow
1. Derive a compact query from the task: key terms, the feature key (if any), and useful tags.
2. Choose a scope:
   - `session` — recent working context only.
   - `knowledge` — durable, cross-session knowledge only.
   - `all` — both (default when unsure).
3. Run the shared engine from the project root:
   ```bash
   python3 "${SKILL_WORKDIR}/.specify/scripts/python/memory-utils.py" \
     --action recall \
     --scope <one member of the declared set, or all> \
     --query "<key terms>" \
     --tags "<optional,tags>" \
     --feature "<optional-feature-key>" \
     --since "<optional YYYY-MM-DD>" \
     --limit 5
   ```
   Use `--format json` when you need to parse results programmatically; the default text output is human-readable.
   Tag filtering is any-of: when checking a specific emphasis key, pass one `key:<ascii-slug>` tag at a time (not `user-emphasis` plus the key in one call).
4. Read the returned entry paths for full content when a summary is not enough, then fold the relevant points into your working context.
5. If nothing relevant is found, proceed without memory and rely on the current spec/plan.

## Related actions

The scope domain — the closed set `--scope` accepts, plus `all` as its expansion — is a machine fact
owned by `.specify/shared/declarations/facts/memory-types.yaml#/statement` and read by
`.specify/scripts/python/memory-utils.py`; this skill states which action answers which question, not the
member set.

- `--action list --scope <one member of the declared set, or all> --limit N` — browse the most recent entries without a query.
- `--action prune --scope session --max-entries N` / `--max-age-days D` — keep short-term memory bounded.
- `--action reindex --scope all` — rebuild `index.json` from files if an index is lost or stale.

## Path Conventions
- Engine (shared project script): `${SKILL_WORKDIR}/.specify/scripts/python/memory-utils.py`.
- Memory stores (read from): `${SKILL_WORKDIR}/.specify/session/` and `${SKILL_WORKDIR}/.specify/knowledge/` — the two first-class top-level memory stores; no other retrieval source exists.

## Resource ID
- Canonical ID: `<SKILL:.specify/skills/internal/memory-recall/SKILL.md>`
- Canonical Path: `.specify/skills/internal/memory-recall/SKILL.md`

## Programmatic Contract
- `invocation`: 以显式路径加载 `.specify/skills/internal/memory-recall/SKILL.md` 并遵照正文执行（不经人类聊天入口）
- `inputs`: 调用方按本技能正文的入口参数提供任务输入
- `outputs`: 本技能正文声明的产出（报告 / 制品 / 写集），不产生声明之外的输出
- `failure`: fail-closed：无法解析输入、制品无效或路径越界时停在本层并返回可行动错误；可执行体的退出码语义不变
- `human_entry`: `/speckit.instructions`

## Wrap-up

<!-- AUTO-GENERATED by probe-utils.py --action compile-embeds — truth source: .specify/shared/definitions/probe-definitions.md (## Handler / ## HandlerBinding) — fingerprint: 2845f5641171 — do not edit; edit the registry, then recompile -->

**Runtime-mode gate.** If `${SKILL_WORKDIR}/.specify/` does not exist, this skill is running in standalone mode (a non–Spec Kit deployment, e.g. a global agent skills directory) — skip this entire Wrap-up step: no engine call, no feedback entry.

1. Run Determination — `python3 .specify/scripts/python/run-determination.py --action determine --unit-id "skill:memory-recall" --unit-type skill --run-id <RUN_ID> --complexity <COMPLEXITY>`；source args when available: `--session-file <SESSION_FILE> --session-rows <SESSION_ROWS> --tool <TOOL> --proxy-paths <PROXY_PATHS> --token-note <TOKEN_NOTE> --elapsed-ms <ELAPSED_MS> --elapsed-note <ELAPSED_NOTE> --names-current <NAMES_CURRENT> --names-baseline <NAMES_BASELINE> --declared-check <DECLARED_CHECK> --green-check <GREEN_CHECK> --red-first-refs <RED_FIRST_REFS> --collected <COLLECTED> --prev-user-turn-class <PREV_USER_TURN_CLASS> --unresolved-red <UNRESOLVED_RED> --red-source <RED_SOURCE>`
   尖括号为本轮运行时值——代入后照抄执行(占位 = 参数名去 --、转下划线、全大写;渲染集 = 引擎 manifest required + source,身份对已带实值)
2. Exec Quant — `python3 .specify/scripts/python/exec-quant.py --action collect --unit-id "skill:memory-recall" --unit-type skill`；source args when available: `--run-id <RUN_ID>`
3. Feedback Record — `python3 .specify/scripts/python/feedback-utils.py --action record --unit-id "skill:memory-recall" --unit-type skill --run-id <RUN_ID> --review <REVIEW> --points <POINTS>`
4. Threshold Notice — `.specify/shared/workflow/feedback-step.md` § "Threshold prompt protocol (canonical semantics for step 6)"
5. Token Reflection — `.specify/shared/workflow/feedback-step.md` § "Reflection procedure (the embedded step points here)"
6. Closeout — `.specify/shared/workflow/artifact-commit-step.md` § "The `## Close-out` step"
