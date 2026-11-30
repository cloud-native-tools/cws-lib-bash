# Surface Interface Classification（表面接口分类） — Owner Page

**归属 / Owner**: this page is the single authoritative statement of the surface facing
principle, the closed vocabulary and its meaning, the classification criterion, the human
response contract, the programmatic contract, the rollout batches and the completion
criterion. The `classification` marker's **key and grammar** are owned by
`.specify/shared/definitions/script-interface-definitions.md`; this page owns only what the values
mean. Every other document — the constitution, `.specify/instructions.md`, the framework
map, the skills guide, templates and docs — carries a pointer to this page and MUST NOT
restate its rules.

## 1. Principle

Every command and every skill is a **surface**. Each surface is exactly one of two faces:

- a **human-facing** entry, reached by a person expressing intent in natural language at a
  chat entry; its default response is a human-readable answer — a summary, a status, or one
  concrete clarifying question — never a program syntax manual;
- a **machine-facing** entry, reached by a command, skill, script or agent through a
  programmatic contract: an explicit invocation form, declared inputs, declared outputs and
  fail-closed failure semantics. It is never a human entry.

The face decides the supported default experience. The other path may remain available
(program syntax stays for machine calls and advanced users), but it MUST NOT be the first
and only answer a person receives from a human-facing surface.

## 2. Closed Vocabulary

| Value | Prose synonym | Meaning |
|-------|---------------|---------|
| `external` | `human-facing` | A person addresses it in natural language; the default response is a human-readable answer |
| `internal` | `machine-facing` | A machine calls it through its programmatic contract; it is not a human entry |

The equivalence `external` = `human-facing` and `internal` = `machine-facing` is stated here
and nowhere else. The vocabulary is closed: no third value exists, and `unclassified` is a
**view literal** the inventory shows when a declaration is absent — it is a defect, never a
member of the vocabulary.

The `classification` marker carries exactly one meaning — the surface's facing (面向). Any
older provenance or distribution reading of the same marker is retired; provenance is
signalled by the distribution layer path alone (`.specify/shared/definitions/script-interface-definitions.md` § 1.5).

## 3. Classification Criterion (Declared, Never Inferred)

The classification is **declared, never inferred**: it is read from the surface file's
marker and from nothing else. Executor type, model, prompt wording, author, directory
convenience and self-description MUST NOT be used to infer, override or repair a
declaration. The directory layer is used only to raise a conflict finding, never to pick a
side.

- Every command template (`.specify/templates/commands/*.md`) MUST declare `external`; a command
  declaring `internal` is a `command-entry-conflict`.
- A skill under `skills/external/` MUST declare `external`; a skill under `skills/internal/`
  MUST declare `internal`; a contradiction is a `layer-conflict` naming both the value and
  the layer.

A surface declares its classification exactly once, in the YAML frontmatter of its file
(key and grammar: `.specify/shared/definitions/script-interface-definitions.md`). Zero occurrences,
two occurrences, or a value outside the closed set are findings, never defaults.

## 4. Surface Scope and the Authoritative Tree

Each installation has **exactly one authoritative surface tree**:

- **framework-source mode** enumerates `.specify/templates/commands/*.md`, `skills/external/*/SKILL.md`
  and `skills/internal/*/SKILL.md`;
- **client-install mode** enumerates `.specify/skills/<name>/SKILL.md`,
  `.specify/skills/internal/<name>/SKILL.md` and the present per-tool command-copy trees.

Installed mirrors and per-tool command copies **inherit** the source classification; they
are never separately classified and never counted twice. The command generator copies the
template's value into each generated copy's marker line, so a client installation without a
source tree stays self-describing; in client mode, copies of one command stem are
deduplicated and required to agree (`copy-disagreement` names the stem and the conflicting
values, never a silently preferred tool tree).

The single surface inventory is **derived per run** by the read-only checker
`.specify/scripts/python/surface-interface-check.py` (`--action check` / `inventory` / `lookup`). A
hand-written per-surface classification table, a second data file and a cached inventory
used as a gate input MUST NOT exist.

## 5. Rename, Merge and Dangling

A renamed or merged surface carries its marker with the file. A marker found inside the
declaration roots but outside the enumerated surface set is a `dangling-classification`
finding. The dangling scan covers the declaration roots and excludes `tests/`,
`.specify/archive/`, `.specify/specs/`, `.specify/history/` and ignored paths, so fixture
examples and dated records are not surface declarations. Because classification lives on
the surface file, there is no separate ledger entry to leave dangling.

## 6. The Human Response Contract

A human-facing surface MUST declare its default behavior for exactly three triggers:

1. `no-args` — invoked with no parameters;
2. `unclear-input` — natural-language input whose intent cannot be determined;
3. `unattended-missing-input` — an unattended / non-interactive run that lacks a required
   input or a needed confirmation.

Each trigger response MUST be exactly one **response kind** from the closed set
`session-or-status-summary` / `one-clarifying-question` / `honest-stop`. A response mixing
two kinds is split, or declared as one kind with the other named as its follow-up.

- **Observable-fact grounding**: every factual statement comes from an observable source —
  the current session, project state or a readable artifact — and carries an anchor (a
  session turn, a path, a command and its reading). Nothing is fabricated or inferred from
  impression.
- **Empty honesty**: when no reportable fact exists, the response says so explicitly; an
  empty template, a placeholder-filled report or a success-shaped message MUST NOT be
  produced.
- **Anti-pattern ban**: a bare usage/flag matrix MUST NOT be the default human output.
  Program syntax may remain for machine calls and advanced users, but a person MUST NOT be
  required to master internal flags or enumerations before receiving a valuable default
  response.
- **Unattended rule**: in an unattended run the surface MUST NOT block waiting for a person
  and MUST NOT answer on that person's behalf; it reports what input or confirmation is
  missing and stops.
- **Decidability**: the choice among summary, question and stop is supported by an explicit
  rule or a program, so two independent readers reach the same decision on the same input;
  natural language is the expression layer only.

**Standard declaration**: the three defaults above — answer with a grounded status summary,
ask one concrete clarifying question, and stop honestly when unattended — are the standard
declaration. A surface whose behavior equals the standard MAY cite it by pointer to this
section and state only its specifics; an override MUST be explicit, never a silent
omission.

Each human-facing surface carries a `## Default Response` block with three non-empty field
lines — `no_args`, `unclear_input`, `unattended` — each naming its response kind and the
surface's own rule. The declaration is the machine-checkable form of this contract; a
surface without the block fails the declaration guard.

## 7. The Programmatic Contract

A machine-facing surface MUST carry a `## Programmatic Contract` block declaring:

- `invocation` — the explicit path or carrier form through which a machine reaches it;
- `inputs` — the input contract (a pointer to the surface's own `## Input Contract` is
  allowed);
- `outputs` — outputs, artifacts or schema;
- `failure` — fail-closed semantics, with exit codes where the surface is executable;
- `human_entry` — always explicit: a `/speckit.<stem>` that resolves to an existing command
  template, or the literal `none` with honest wording when no human entry exists for this
  machine surface.

A standard-contract pointer MAY cover `invocation` / `inputs` / `outputs` / `failure` when
the surface follows this standard form, but the pointer MUST resolve and MUST NOT restate
the standard; `human_entry` stays explicit in every case.

**Fail-closed addressing**: when a person addresses a machine-facing surface through a chat
carrier (by name or by path), the carrier fails closed, names the human entry (or states
`none`), and performs no part of the surface's action — no dispatch, no write, no slot
acquisition, no substitute action. The carrier's invocation channel (`human-chat` or
`programmatic`) is declared by the caller and never inferred, and its decision is total over
the lookup result domain: found-external routes, found-internal on `human-chat` fails
closed, and not-found / unclassified / error stops with a named reason.

A machine-facing surface MUST NOT be registered as a directly invocable human entry — no
command template whose body is the surface, no top-level skill registration, no
user-invocable listing. A command or skill that delegates to it by explicit path as an
execution step is delegation, not registration.

## 8. Rollout Batches and Completion Criterion

The rollout uses exactly five units, in order; a new family is a revision of this page, and
B1…B4 MUST NOT be judged before B0 lands:

| Batch | Family | Scope |
|-------|--------|-------|
| B0 | foundation | this owner page, marker semantics, checker, generator projection, § 1.5 migration |
| B1 | commands | command templates' markers and default responses, `/speckit.skills` guard, copies, command docs |
| B2 | external skills | external skills' default responses, humanize mode/report changes |
| B3 | internal skills | internal skills' programmatic contracts and `human_entry` declarations |
| B4 | templates and docs | authoring schema, framework map, skills-guide pointer, concept page, governance pointers |

Every batch opens with the checker's runtime inventory restricted to its family, carries an
explicit change list, and attaches zero-regression evidence — machine-contract diff,
mirror/copy drift and the tests run with their names — before it is called complete. The
feature's **completion criterion** is: the checker reports zero findings on the
authoritative tree (coverage 100%, no unclassified or conflicting surface), every
human-facing surface declares its response block, every machine-facing surface declares its
contract block with a resolvable `human_entry`, documentation presentations agree, and every
substitution is recorded.

## 9. Documentation Presentation

User-facing documentation that presents a surface MUST present its classification as a
projection of the source marker and MUST NOT teach a programmatic usage block as the primary
human experience. The projection line form is:

`**接口面向 (Facing)**: \`<value>\`（<synonym>）— 投影自源模板 \`.specify/templates/commands/<stem>.md\` 的 \`classification\` 标记。`

A drift guard compares the presented value with the source marker; a mismatch is a defect.

## 10. Boundaries

- This axis is distinct from the **`flow_class`** execution/expression axis (owner:
  `.specify/shared/definitions/flow-class-definitions.md`); neither reads the other.
- This axis is distinct from the probe **`kind`** collection axis
  (`.specify/shared/definitions/probe-definitions.md`); both concepts keep their own names.
- This axis is distinct from **tool record** definitions (`.specify/tools/`); a tool record
  is not a surface classification.
- This contract adds no network behavior, no second dispatch mechanism, no new runtime store,
  no new permission boundary and no new command or skill. The existing carriers are
  sufficient.