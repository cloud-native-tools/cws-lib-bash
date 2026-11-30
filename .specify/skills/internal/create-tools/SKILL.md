---
name: create-tools
description: Author a tool definition record for the Spec Kit tools system — a project-script, system-binary, shell-function, or webhook tool with explicit authoritative behavioral rules. Definition is the primary action; discovery only bootstraps a draft. Use this when the user mentions ["define a tool", "create a tool", "add a tool", "register a tool", "new tool", "tool record", "behavioral rules", "定义工具", "创建工具", "新增工具", "注册工具", "工具记录"]
skill_id: "<SKILL:.specify/skills/internal/create-tools/SKILL.md>"
classification: internal
---

# create-tools

> **Concurrency obligation（执行义务，按指针抵达）**: this skill is an execution body — before the first real action, run the one-shot assessment (class → carrier → partition), default to concurrent execution for two or more independent units, and when serial name a reason code and record the `requested` / `effective` / `effective_reason` reading. Authored text: `.specify/shared/definitions/subagent-definitions.md` § The Concurrency Obligation; class table: `.specify/shared/declarations/facts/concurrency-class.yaml`; reason codes: `.specify/shared/declarations/facts/serial-reason.yaml`; reading fields: `.specify/shared/declarations/facts/effective-concurrency.yaml`. This body restates none of their rules.


## Goal

Author a **single tool definition record** for the Spec Kit tools system — one of four types (`project-script`, `system-binary`, `shell-function`, `webhook`) — and persist it at `.specify/tools/<name>.md` with a generated `tool_id`. This skill is the authoring engine invoked by `/speckit.tools` for **define** intent; the command recognizes intent and delegates here rather than rendering templates inline. Modifying an existing record is out of scope — see `improve-tools`.

**Why a Tool exists** — a Tool is an **abstraction layer between an agent's intent and the environment's reality**, and it earns its keep two ways. (1) It **absorbs environment variance**: the same logical capability differs by command name, version, version-specific flags, CPU architecture, and OS, so an agent reasoning from training knowledge picks one plausible invocation and gets it wrong on the machine actually present. (2) It **replaces throwaway generated scripts**: without a Tool, an LLM writes ad-hoc script code per run, varying in quality and correctness and differing between runs. A record pins what was verified once so it is reused thereafter — buying **stability** (same behavior across runs and agents), **efficiency** (no re-deriving or re-validating the invocation, so less inference overhead), and **authority** (the record's behavioral rules override the model's built-in knowledge). The canonical definition is `.specify/shared/definitions/tool-definitions.md`.

**Definition-first is the core discipline.** Because a record's whole value is being *more trustworthy than the model's beliefs*, mandatory fields MUST come from the user or from a verified observation — never auto-populated from what the model believes it knows about a command. Discovery assists only by bootstrapping a `Draft` for the user to complete.

Canonical template home: `${SKILL_HOME}/templates/` (installed mirror: `.specify/skills/internal/create-tools/templates/`).

## Capability Matrix

Select the template from the tool's `tool_type`:

| `tool_type` | Scope | Source Identifier | Template |
|-------------|-------|-------------------|----------|
| `project-script` | Project-level — scripts bundled with this project | path relative to project root | `${SKILL_HOME}/templates/tool-project-script-template.md` |
| `system-binary` | System-level — executables on `PATH` | absolute binary path | `${SKILL_HOME}/templates/tool-system-binary-template.md` |
| `shell-function` | Shell-session — functions sourced from dotfiles | function name | `${SKILL_HOME}/templates/tool-shell-function-template.md` |
| `webhook` | Network-level — HTTP-triggered remote operation | URL endpoint | `${SKILL_HOME}/templates/tool-webhook-template.md` |

Type semantics, the RFC 2119 behavioral-rules format, edge cases, and the invocation preview contract are defined once in `.specify/shared/definitions/tool-definitions.md`. Read it before authoring; do not restate it here.

## ToolAuthoringRequest Intake

Resolve these before writing anything. Mandatory fields have **no default** — ask rather than guess:

| Field | Required | Notes |
|-------|----------|-------|
| `name` | yes | Command-like identifier (letters, digits, hyphens, underscores); names the record file |
| `tool_type` | yes | One of the four canonical types above; legacy short forms `system` / `shell` / `project` are normalized on save |
| `source_identifier` | yes | Per the Capability Matrix — the concrete thing that gets invoked |
| `description` | yes | One line: what it does and when to use it |
| `behavioral_rules` | recommended | RFC 2119 bullets; the whole reason records outrank model knowledge |
| `environment` | recommended | Verified version, version differences, platform, architecture, fallback, preflight check — the axes along which this capability actually varies. Record only what was verified; an empty field means "no known variance", never "verified everywhere" |
| `arguments` / `returns` | conditional | **Required when `status: Verified`** — a Verified record with neither is invalid |
| `aliases` | optional | Alternate names resolved to this record |
| `status` | derived | `Draft` until the contract is complete and confirmed; then `Verified` |

## Workflow

1. **Resolve the target and reject duplicates.** Check `.specify/tools/<name>.md` and alias matches. If a record already exists, stop and hand off: offer `modify` (→ `improve-tools`) or `view`. Never silently overwrite an existing definition. When the same name exists under a *different* type, require explicit user disambiguation and present all matching records.
2. **Collect mandatory fields from the user.** Ask for anything missing from the Intake table. **Do NOT auto-populate `source_identifier`, `description`, `arguments`, `returns`, or `behavioral_rules` from built-in knowledge about a well-known command** — that is the exact failure the record exists to prevent. If the user supplied only a name, offer discovery (step 3) to bootstrap a draft.
3. **Bootstrap from discovery only when asked.** Run `.specify/scripts/bash/create-new-tools.sh --json --name <name> --action find` to locate a candidate source. A discovery-derived record MUST be saved with `status: Draft` and `discovery_origin: discovery-assisted`, labelled `Draft — pending user confirmation`; a manually authored one uses `discovery_origin: manual-entry`. Discovery proposes; the user confirms.
4. **Author the record from the matching template.** Copy the template selected in the Capability Matrix and fill every placeholder. Preserve the template's section order and the `## Behavioral Rules` section — downstream consumers parse these headings. Write behavioral rules as `- {KEYWORD} {constraint}` bullets using only `MUST` / `MUST NOT` / `SHOULD` / `SHOULD NOT`. Append `${SKILL_HOME}/templates/tool-self-improvement.md` exactly once; it governs the Tool record, never the external executable.
5. **Capture the verified environment.** Fill `## Environment Applicability` with what was actually observed: the version the contract was verified against, any version-specific flag differences, OS/architecture applicability and per-platform differences, a fallback when the primary source is unavailable, and a cheap preflight check. **Never claim a version, platform, or architecture that was not verified** — state what you verified and leave the rest blank. Where variance is known but one invocation cannot cover it, put the branch in the relevant field rather than silently pinning one form. Omit the section entirely when the capability genuinely does not vary.
6. **Validate before persisting.** Confirm: `tool_type` is canonical; `name`, `source_identifier`, `description` are non-empty; behavioral-rule keywords are valid; `## Self-Improvement Contract` is present exactly once; and if `status: Verified`, at least one of `arguments` / `returns` is populated. If the source path/endpoint does not exist, warn the user but still allow creation as `Draft`. Contradictory user rules are persisted as-is with an advisory note — the user is the authority. Also check token-efficiency compliance per `.specify/shared/guidelines/token-efficiency.md`: behavioral rules must not direct whole-file injection of machine-managed data into LLM context; deterministic checks belong on the tool's program side.
7. **Persist and generate the `tool_id`.** Write to `.specify/tools/<name>.md`. The `tool_id` is the canonical form `<TOOL:.specify/tools/<name>.md>` — generate it from the workspace-relative path, never hand-type it.
8. **Report.** State the record path, the `tool_id`, the resolved `status`, and — when the record is `Draft` — exactly which fields the user must supply to reach `Verified`. No registration table exists — the record file is the single source of truth (see `.specify/tools.md`).

## Constraints

- **Never fabricate a tool's contract.** No auto-populated parameters, flags, return shapes, or rules from model knowledge. Absent user input, the field stays empty and the record stays `Draft`.
- **Never execute the tool while defining it.** Authoring is a write-a-record operation. Invocation is a separate mode behind the `/speckit.tools` preview → confirm → execute gate.
  > Gate probe: gate-create-tools-no-execute — after the user decision, record firing evidence per confirmation-gates.md §门控观察协议 (non-blocking).
- **One record per invocation.** Batch requests are handled one tool at a time, each with its own confirmation.
- **Do not edit `.specify/tools.md`** — its § Helper Tools Index is a hand-maintained MCP-server index, not a definition record and not the tools discovery inventory (those are the generated `.specify/tools/{system,shell,project}.json`). See `.specify/shared/definitions/tool-definitions.md`.
- **Behavioral rules are authoritative at invocation time.** When a record exists, agents MUST follow its persisted rules over training knowledge.
- **Self-Improvement contract is mandatory.** Every record contains the composed `## Self-Improvement Contract` exactly once; it MUST NOT authorize invocation or mutation of the external executable.

## Resource ID

- Canonical ID: `<SKILL:.specify/skills/internal/create-tools/SKILL.md>`
- Canonical Path: `.specify/skills/internal/create-tools/SKILL.md`

## Resources

| Path | Contents |
|------|----------|
| `${SKILL_HOME}/templates/` | Four type templates plus `tool-self-improvement.md`, the single cross-cutting contract composed into each record |
| `.specify/shared/definitions/tool-definitions.md` | Single source of truth for type semantics, RFC 2119 rules format, edge cases, and the invocation preview contract |
| `.specify/scripts/bash/create-new-tools.sh` | Discovery bootstrap + template-driven record creation (`--action find` / `create` / `list`) |
| `.specify/scripts/python/tools-utils.py` | Record model, validation, save/load, alias resolution |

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

If you identified your agent in Step 1, check if a guide exists at:

```
${SKILL_HOME}/references/<agent-slug>-guide.md
```

Where `<agent-slug>` is: `claude-code`, `copilot`, `qoder`, `opencode`, `codex`, `hermes`.

If the guide exists, read it and apply the agent-specific tool mappings, best practices, and pitfall avoidances during execution. If no guide exists for your agent, proceed with the standard workflow.

### Step 3: Capture Execution Feedback

If you encounter an agent-specific obstacle during execution (e.g., a tool call is unavailable, output format doesn't match expectations, a workaround was needed), generate a feedback document at:

```
.specify/feedback/create-tools-<agent-slug>-<YYYY-MM-DDTHH-MM-SS>.md
```

The feedback document MUST contain:

```markdown
# Agent Execution Feedback

**Source**: create-tools
**Agent**: <agent-slug>
**Timestamp**: <ISO-8601>
**Outcome**: <success-with-workaround | partial-failure | full-failure>

## Obstacle
[Description of the agent-specific issue encountered]

## Workaround Applied
[What was done to work around the issue, if anything]

## Suggested Improvement
[Specific change to the skill or reference document that would prevent this issue]
```

Only generate feedback when a genuine agent-specific obstacle was encountered.

## Self-Improvement Integration

A persisted Tool record is an Execution Subject; the external binary, function, script process, or webhook is not. Every created record includes `## Self-Improvement Contract`, referencing `.specify/shared/workflow/self-improvement-workflow.md` and naming invocation/preflight evidence, record-field mutation boundaries, `improve-tools`, validation, and the later comparison signal. The contract MUST NOT authorize invoking the Tool during definition or bypass the Tool invocation preview gate. This `create-tools` Skill routes its own qualified run evidence through `improve-skills`.

## Programmatic Contract
- `invocation`: 以显式路径加载 `.specify/skills/internal/create-tools/SKILL.md` 并遵照正文执行（不经人类聊天入口）
- `inputs`: 调用方按本技能正文的入口参数提供任务输入
- `outputs`: 本技能正文声明的产出（报告 / 制品 / 写集），不产生声明之外的输出
- `failure`: fail-closed：无法解析输入、制品无效或路径越界时停在本层并返回可行动错误；可执行体的退出码语义不变
- `human_entry`: `/speckit.tools`

## Wrap-up

<!-- AUTO-GENERATED by probe-utils.py --action compile-embeds — truth source: .specify/shared/definitions/probe-definitions.md (## Handler / ## HandlerBinding) — fingerprint: 2845f5641171 — do not edit; edit the registry, then recompile -->

**Runtime-mode gate.** If `${SKILL_WORKDIR}/.specify/` does not exist, this skill is running in standalone mode (a non–Spec Kit deployment, e.g. a global agent skills directory) — skip this entire Wrap-up step: no engine call, no feedback entry.

1. Run Determination — `python3 .specify/scripts/python/run-determination.py --action determine --unit-id "skill:create-tools" --unit-type skill --run-id <RUN_ID> --complexity <COMPLEXITY>`；source args when available: `--session-file <SESSION_FILE> --session-rows <SESSION_ROWS> --tool <TOOL> --proxy-paths <PROXY_PATHS> --token-note <TOKEN_NOTE> --elapsed-ms <ELAPSED_MS> --elapsed-note <ELAPSED_NOTE> --names-current <NAMES_CURRENT> --names-baseline <NAMES_BASELINE> --declared-check <DECLARED_CHECK> --green-check <GREEN_CHECK> --red-first-refs <RED_FIRST_REFS> --collected <COLLECTED> --prev-user-turn-class <PREV_USER_TURN_CLASS> --unresolved-red <UNRESOLVED_RED> --red-source <RED_SOURCE>`
   尖括号为本轮运行时值——代入后照抄执行(占位 = 参数名去 --、转下划线、全大写;渲染集 = 引擎 manifest required + source,身份对已带实值)
2. Exec Quant — `python3 .specify/scripts/python/exec-quant.py --action collect --unit-id "skill:create-tools" --unit-type skill`；source args when available: `--run-id <RUN_ID>`
3. Feedback Record — `python3 .specify/scripts/python/feedback-utils.py --action record --unit-id "skill:create-tools" --unit-type skill --run-id <RUN_ID> --review <REVIEW> --points <POINTS>`
4. Threshold Notice — `.specify/shared/workflow/feedback-step.md` § "Threshold prompt protocol (canonical semantics for step 6)"
5. Token Reflection — `.specify/shared/workflow/feedback-step.md` § "Reflection procedure (the embedded step points here)"
6. Closeout — `.specify/shared/workflow/artifact-commit-step.md` § "The `## Close-out` step"
