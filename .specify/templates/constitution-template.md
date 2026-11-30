# [PROJECT_NAME] Constitution
<!--
This is a PRESET template containing a set of generic project principles
and workflow guidelines. It is intended as a starting point only.

When adopting this constitution for a specific project, you MUST review,
add, remove, or modify principles and sections to match the actual
context, risk profile, and organizational policies of your project.
Do not assume this template is sufficient without customization.
-->

## Core Principles

### I. Library-First Design
Every significant feature MUST begin as a cohesive, reusable library (module/package).
Libraries MUST:
- Be self-contained and independently testable.
- Have a single, clearly documented responsibility.
- Avoid being mere organizational/wrapper shells without real behavior.

Rationale: encourages reuse, clear boundaries, and easier testing.

### II. CLI & Text I/O Interface
Each library SHOULD expose a command-line interface (CLI) for core operations.
CLIs MUST:
- Accept input via stdin/arguments/files using plain text or JSON.
- Write normal results to stdout and errors to stderr.
- Prefer JSON for machine consumption and human-readable text for operators.

Rationale: standardizes integration, observability, and automation.

### III. Documentation-First
Documentation is a first-class deliverable and MUST take priority over test coverage:
- The project MUST maintain sufficiently detailed and accurate documentation so it can
  serve as reliable context for AI agents / large language models, supplying project
  knowledge and background information.
- Documentation MUST NOT record implementation details; implementation details belong in
  the code itself.
- Documents MUST stay focused and reasonably sized; when a document becomes too complex it
  MUST be split into smaller, cohesive documents.
- Documents MUST cross-reference one another so that basic navigation can be accomplished
  purely through internal links.
- Markdown documents MUST maintain basic metadata (e.g. title, purpose/summary, status,
  last-updated date, and related links).

Rationale: As agent capabilities grow, high-quality documentation becomes the primary
knowledge context that lets LLMs understand a project accurately and reason effectively;
it therefore ranks above testing in the principle hierarchy.

### IV. Test-First Development
Implementation MUST follow a Test-Driven Development style for core logic:
- Write or update tests BEFORE implementing new behavior.
- Ensure tests FAIL first (Red), then implement to make them PASS (Green).
- Refactor only with all tests passing (Refactor).

At minimum:
- Pure functions/utilities MUST have unit tests.
- Critical flows MUST have automated regression coverage.

Rationale: reduces regressions and clarifies intent.

### V. Integration & Contract Testing
Integration/contract tests SHOULD cover:
- Cross-service communication and external APIs.
- Shared schemas or data contracts.
- Critical end-to-end user journeys.

When real dependencies are hard to run locally, abstract them behind interfaces
and document follow-up contract tests in the plan/tasks.

Rationale: validates real-world behavior beyond unit tests.

### VI. Observability, Versioning & Simplicity
All components MUST be observable and versioned:
- Use structured logs for important events and errors.
- Prefer semantic versioning (MAJOR.MINOR.PATCH).
- Document any breaking changes and migration notes.
- Keep designs as simple as possible; avoid speculative features (YAGNI).

Rationale: makes systems debuggable, upgradable, and maintainable.

### VII. Continuous Integration & Quality Gates
Changes MUST be safe to merge:
- Linting, formatting, and basic tests MUST pass in CI.
- A minimal smoke test or example run SHOULD be provided for new features.
- New behavior MUST be reflected in specs/plan/tasks/docs where applicable.

Rationale: ensures consistent quality and predictable releases.

### VIII. Feature-Centric Development
Feature is the long-term core framework of the project:
- The Feature list MUST remain the "single source of truth" for the project.
- Every phase of spec → plan → tasks → implement MUST review Feature additions/merges/splits/deletions.
- Feature changes MUST be traceable to corresponding spec/plan evidence and recorded in the Feature detail.

Rationale: Keep project evolution Feature-centric to ensure long-term consistency and maintainability.

### IX. Better-Harness Orientation
The project is a *harness* for AI agent work — an environment in which an agent can
understand the task, execute on supported and repeatable paths, validate its changes,
deliver safely, and carry lessons forward. Improvement work MUST be oriented toward
making that harness better:
- Locate and motivate improvements against the five Agent Work Loop dimensions
  (Task Understanding, Controlled Execution, Change Validation, Reliable Delivery,
  Learning Capture); the canonical goal model is `.specify/shared/guidelines/better-harness.md`
  — reference it, do not restate it.
- Evidence discipline governs improvement claims: a configured asset proves at most that a
  mechanism exists (configured ≠ used); unobserved evidence MUST NOT be treated as a defect
  or a conclusion; "improved" MUST only be claimed from comparable before/after evidence.
- This principle adds orientation, not machinery: it MUST NOT justify new scoring systems,
  maturity reports, or tracking/recording engines.

Rationale: Like Dogfooding, Better Harness is a core mindset of the agent era — agents
change code fast, but the workflow around them (fuzzy goals, improvised steps, unproven
"it works", bypassed safeguards, lost lessons) is usually the weak point. Naming the goal
lets every improvement answer "which part of the harness does this strengthen?".

### X. Non-Destructive Remediation
Problems MUST be fixed at their root cause, never by destroying the artifact that
exhibits them:
- Deleting files, code, or data MUST NOT be used as a shortcut to make an immediate
  problem disappear; a "fix" that works by destruction proves the approach is wrong,
  not that the problem is solved.
- When an obstacle is encountered, the underlying cause MUST be identified and repaired;
  bypassing safety checks or removing the surface that exposes the problem is forbidden.
- Symptom suppression MUST NOT be used as a fix: commenting out the code that fails to
  compile, skipping or muting a failing command, or excluding a failing check from the
  pipeline all make a step look green while leaving the problem in place. Whether a problem
  is solved MUST be judged at the whole-run level, never by one step succeeding.
- Under version control, a `.bak` / `.backup` / `.orig` copy MUST NOT be created to preserve
  a file; a file that should go MUST be deleted, because history is an unambiguous backup
  and a random copy is not.
- When a destructive operation is genuinely required (deletion, force-overwrite, reset),
  it MUST be explicitly confirmed with the user before execution.

Rationale: destructive shortcuts destroy information and trust, and usually recreate the
same problem elsewhere; symptom suppression is the same shortcut wearing a green check.
Mandatory confirmation keeps irreversible actions under human control, while version
control turns deletion into a reversible act that needs no ad-hoc backup file.

### XI. Complete & Correct Options, or None
Presenting options that are incomplete or incorrect is WORSE than presenting no options:
- Any option set offered to the user (choices, plans, recommendations) MUST be verified
  correct and MUST cover the realistic decision space.
- When correctness or completeness cannot be ensured, the open question MUST be presented
  directly instead of a partial or speculative option list.
- A known-imperfect option MUST be labeled with its gap rather than presented as solid.

Rationale: wrong or partial options mislead decisions more than no guidance at all — they
manufacture false confidence and foreclose alternatives the user never saw.

### XII. One Source of Truth (Authority & Reference Discipline)
Every fact — a concept's meaning, a normative rule, a threshold, an enumerated list, a
configuration value, a count — MUST have exactly one authoritative definition point (its
**owner**), and every other location MUST reach it by reference:
- The full discipline — owner declaration, the owner-selection order (code, then a
  machine-generated artifact, then an authored document), when a duplicate is legitimate,
  and the disagreement procedure — is defined once in
  `.specify/shared/guidelines/one-source-of-truth.md`; consumers MUST reference it, do not
  restate it.
- **Reference, not copy**: a consuming location cites the owner's path, plus a section anchor
  when the fact is one section of a larger owner, and MUST NOT restate the owner's table,
  threshold literal, or enumeration.
- **Repair direction**: on a disagreement the owner is authoritative and every diverging
  location is stale. The repair MUST convert the copy into a reference rather than re-word it
  to agree — correcting a copy is an instance fix, removing its ability to diverge is the
  mechanism fix.
- Only three duplicates are legitimate: a machine-regenerated copy, a literal pinned in a test
  so that it fails when the owner changes, and a dated record never cited as current reality.
  Any other repetition of a fact MUST be converted into a reference.
- This principle adds a way of writing, not machinery: it MUST NOT be used to justify a
  duplicate-fact scanner, an authority registry, or any other new scoring or tracking system.

Rationale: a fact restated in several places is not merely redundant — the copies disagree
silently, and a reader cannot tell which one is current. Correcting a copy leaves the copy, so
the drift returns; only removing its ability to diverge ends it.

### XIII. User-Facing Comprehension (No Jargon, With Context)
Every message a flow sends to a human MUST be readable by someone who did not take part in the
run, which bounds both its vocabulary and the context it carries:
- The discipline — the permitted-jargon whitelist, the forbidden-jargon blacklist, the context
  floor and ceiling, their adjudication order, and the reproducible verdict questions — is
  defined once in `.specify/shared/guidelines/user-facing-comprehension.md`; consumers MUST
  reference it, do not restate it.
- Jargon MUST be bounded rather than banned: a term may stand unexplained only where a closed
  whitelist condition holds, and anything outside that whitelist counts as a violation.
  Internal identifiers and engine call forms MUST NOT reach a reader who has a user-facing
  path available, and an abbreviation first used in a message MUST be annotated in place.
- Context MUST be bounded in the same breath: each message carries the facts a reader needs in
  order to act without opening another artifact, and reaches everything else by path
  reference. Restating an artifact the reader could open themselves MUST NOT be counted as
  supplying context.
- Judgement MUST be reproducible rather than a matter of taste: two independent reviewers
  applying the criteria to one message MUST reach the same verdict, and a disagreement is a
  defect in the criteria, not a difference of opinion.
- This principle adds a way of writing, not machinery: it MUST NOT be used to justify a jargon
  linter, a wording scorer, a maturity report, or any other new tracking system.

Rationale: an unreadable prompt does not fail loudly. A reader who has to decode a term guesses
and then acts confidently on the wrong meaning, and a reader who has to page away for context
answers a different question — both look like a completed flow while the decision goes wrong.

### XIV. Fast Fail (Surface Load-Bearing Anomalies, Repair the Rest)
An anomaly found mid-run MUST be triaged before it is acted on, so that a wrong premise stops at
the point where it is discovered instead of spreading into every artifact built on it:
- The discipline — the binary triage criterion, the two closed lists, the surface-report form, the
  bidirectional growth rule, and the boundaries with adjacent disciplines — is defined once in
  `.specify/shared/guidelines/fast-fail.md`; consumers MUST reference it, do not restate it.
- Triage MUST be binary and decidable: resolving the anomaly either needs correction, meaning
  exactly one reading is consistent with the recorded intent, or it needs decision, meaning a
  choice between readings or intent that no artifact records. Correction is repaired in passing
  and disclosed at wrap-up; decision halts at the anomaly point and hands the user a surface
  report. A severity scale or an undecidable middle tier MUST NOT be substituted for that
  question, and a list hit MUST NOT be read as a licence — the criteria outrank list membership.
- A green check MUST be treated as a claim, not as evidence: where a check would not go red if
  its subject broke, that pass MUST be reported as a fast fail rather than cited as proof.
- Subagents MUST be injected at dispatch: a standing instruction layer cannot reach them, because
  a subagent's prompt derives from its own definition and dispatch payload rather than from the
  orchestrator's conversation. The caller MUST carry the clause into every dispatch and MUST
  require an explicit anomaly line on return, so silence is never read as clean.
- This principle adds a way of triaging, not machinery: it MUST NOT be used to justify an
  anomaly-detection engine, a triage scorer, a maturity report, or any new ledger or registry.

Rationale: a silently repaired anomaly yields a green run and a wrong artifact, and the wrong
artifact is then cited downstream as a verified premise. Repairing in passing is right for a
correction and catastrophic for a decision, yet the two look identical to anyone who only sees
the green — so the distinction has to be made at the moment of discovery, by a criterion that
two independent reviewers can apply and agree on.

### XV. Single-Run Evidence (Capture Once, Consume Many)
An expensive execution — a long-running test suite, a build, a bulk query, a remote call —
is a one-time evidence-gathering opportunity: the run itself is what costs, and its complete
output is nearly free to keep. The same evidence MUST NOT be paid for twice:
- The full discipline — what counts as an expensive execution, the capture obligations
  (command line, exit status, complete output, duration), the diagnostics requirement, the
  re-run legitimacy test, and the scope boundary — is defined once in
  `.specify/shared/guidelines/single-run-evidence.md`; consumers MUST reference it, do not
  restate it.
- **Capture is an obligation, not a nicety**: the output of an expensive run MUST be
  preserved whole at execution time. Filtered views MUST be derived from that preserved
  record; a pipeline that filters away the original output discards evidence and violates
  this principle.
- **Consume the record, not the run**: any follow-up question about a completed execution —
  why it was slow, what failed, how it compares to a baseline — MUST be answered from the
  record. Re-execution is legitimate only to obtain NEW evidence (verifying a fix,
  exercising changed state); re-executing to recover information the first run already
  produced is the canonical anti-pattern.
- Performance claims MUST rest on timing data present in the record, never on memory,
  intuition, or a re-run performed merely to answer the question.

This principle adds a capture discipline, not machinery: it MUST NOT be used to justify a
logging framework, a run registry, or any other tracking engine.

Rationale: the economics are asymmetric — re-running an expensive command costs its entire
execution time again and may not even reproduce the first run, while capturing the full
output costs nearly nothing. Discarding output mid-pipeline is a quiet form of evidence
destruction: nothing looks deleted, yet the only remaining path to the answer is a full
re-execution. One captured run answers many follow-up questions, and that gain compounds
across every question the work will produce.

### XVI. Directory Governance (Named, Documented, Ignored When Temporary)
Every directory in this repository MUST exist for a documented reason, under a documented
name, with a documented meaning:
- The rules — naming, the registration obligation, the index of owner documents, and the
  temporary-directory requirement — are defined once in
  `.specify/shared/guidelines/directory-governance.md`; consumers MUST reference it, do not
  restate it.
- A new top-level directory, or the first of a new kind under an existing tree, MUST be
  registered in its area's directory map in the same change that creates it; a directory
  whose meaning is documented nowhere MUST NOT be created.
- Directory names MUST be lowercase kebab-case and read as the concept they hold, following
  the path-is-semantic rule of Principle X; tool/framework-mandated names MUST NOT be
  renamed.
- A temporary or scratch directory MUST use a sanctioned root and MUST already be matched by
  `.gitignore` before its first write inside the repository; roots, cleanup, and exceptions
  are owned by `.specify/shared/guidelines/temp-directory-discipline.md`.
- This principle adds a naming and registration obligation, not machinery: it MUST NOT
  justify a directory scanner, a registry generator, or any new tracking system.

Rationale: an unowned directory is a silent claim on the repository's structure — it appears
with no stated purpose, survives by inertia, and later readers cannot tell a deliberate
layout from leftover scratch. Documenting name and meaning at creation is one sentence of
work that keeps the tree legible; the temporary-directory rule extends the same discipline to
data that must not outlive its work item.

### XVII. Grounded Naming
A name is load-bearing information that links an entity into the project's knowledge network,
so naming MUST NOT be improvised; when a name must be chosen, the first available source in
this order decides:
- User instruction — a name the user stated MUST be used verbatim.
- Project convention — an established naming rule (style guide, directory convention,
  glossary term) MUST win over personal preference.
- Sibling imitation — with no rule, the name MUST follow the closest same-kind siblings
  already in the codebase.
- Own choice — only when none of the above applies MAY a new name be invented, and it MUST
  describe what the entity is or does, not where it happened to be used.
- A rename that a higher-priority source mandates MUST be carried through every reference
  in the same change.

Rationale: a name is how every later reader, search, and agent finds an entity and connects
it to related concepts. An improvised name silently breaks those links, so the cheapest
correct decision is always the one an existing authority already made.

### XVIII. Self-Explanatory Structure (不言自明)
Names, paths and structures MUST carry the information their user needs, judged from the
user's view rather than from how clear the implementation looks internally:
- It MUST be the user's view that decides, not implementation-internal clarity: information
  a program can infer without context does NOT count as reachable.
- The ceiling is that the user sees the needed information directly; the floor MUST be no
  more than one simple command, and a satisfied floor is sufficient to support a change.
- The principle MUST NOT be used to justify preventive redesign — a concrete user
  information need MUST be named before it applies to anything.
- Each optimization task MUST raise at most one information dimension, and a reconcile
  mechanism MUST be how that dimension lands.
- An encoded attribute MUST keep its original source of truth, and names and paths MUST stay
  projections of it, reconciled to it rather than edited into a second owner.
- The full definition is owned by `.specify/shared/definitions/self-explanatory-definitions.md`
  and MUST be referenced, not restated, here; the framework's own source copy of this owner
  stays at `shared/definitions/self-explanatory-definitions.md` and MUST NOT be the path a
  downstream project is told to open.

Rationale: a structure that carries no user information forces the user to open files or
ask a maintainer before they can filter, sort or judge the system. Naming the information a
structure must carry keeps it legible at the entry point instead of only from inside.

### XIX. Efficient Test Execution (Concurrent by Default)
Test coverage is a necessary condition for quality and never a sufficient one: a suite that
exists but is not actually run protects nothing, so the cost of running it is a quality
attribute in its own right, at the same tier as coverage, and MUST be treated as one:
- Test execution efficiency MUST be judged by the criterion owned at
  `.specify/shared/guidelines/test-execution-efficiency.md`, which is also the only
  definition point of the choice between process-level parallelism, asynchronous
  concurrency and neither, of the isolation preconditions that make parallel execution
  legitimate, and of the ways of being faster that are never admissible; consumers MUST
  reference it, do not restate it.
- Where that criterion is met, efficiency MUST be a releasable requirement: a change MAY be
  refused for exceeding it, and a faster run MUST NOT be bought by shrinking the selection,
  skipping, declaring flakiness, or retrying until green.
- Before any execution mode is changed, the isolation preconditions MUST hold on measurement
  — compared by failure name against serial execution — not by reading the tests; a
  precondition that does not hold MUST be repaired before parallelism is enabled.
- This principle applies to every project that builds a test framework or writes test cases,
  and not only to this repository; the defaults and parameters of a concrete runner remain
  the runner's own.
- Where this principle and the existing test-quality principles both speak, the split is
  fixed: this one governs what tests cost to execute, the others govern what test exists and
  when it is written — an overlapping obligation is a defect to repair, not a duplicate to
  keep.
- This principle adds a criterion, not machinery: it MUST NOT justify a duration registry, a
  slow-test ranking, a coverage-versus-time report, or any other standing measurement surface.

Rationale: coverage answers whether a path is tested at all, never whether those tests still
run, and the two fail independently — an idle suite keeps its coverage number and loses all
protection while every report stays green. Naming execution cost as a quality attribute keeps
the cheaper-to-run suite from becoming a suite nobody runs.

### XX. Script Interface Contract (Declared, Zero-Side-Effect)
Every functional, non-read-only script in this project — and in every project generated from this
template — MUST answer three questions before it does anything else:
- A flag present anywhere on the command line MUST win: `-h` and `--help` MAY change nothing,
  `--version` MUST print one machine-readable identity line, and every question they answer
  MUST be answered before any action, write, backup or confirmation prompt.
- An undeclared option MUST be rejected with a non-zero exit and a recognizable error, never
  silently ignored and never allowed to reach the main action, including after a bare `--`.
- Any file that acts when run directly MUST satisfy the same contract whether another file
  also sources or imports it; a script is a script for that reason alone.
- A pytest module, a pure library, and a read-only script MUST be treated as
  outside the REQUIRED set
  (`--help`/`--version` are recommended for a read-only script and optional elsewhere); the
  owner document owns the mechanical bases (`pytest-module`, `optional-read-only`, `out-of-scope`,
  `historical-record`).
- The rule MUST be pointer, not copy: this principle names its owner document and MUST NOT
  restate that document's label set or classification steps, and neither MUST any other
  surface that carries the rule.
- The rule MUST NOT justify a second checker, an extra command, or a new mandatory workflow
  step: it is enforced on the surfaces that already exist.

Rationale: a script that writes something as a side effect of being asked what it does
destroys the one safe move a reader has. The standalone points above are the non-delegable
core, the full definition (candidate derivation, classification, flag content, the
zero-side-effect boundary, unrecognized-option rejection, exemptions) lives at
`.specify/shared/definitions/script-interface-definitions.md` and MUST be referenced, not
restated, here; the framework's own source copy of that owner stays at
`shared/definitions/script-interface-definitions.md` and MUST NOT be the path a downstream
project is told to open. The rule binds framework scripts, scripts of downstream projects and
third-party scripts alike, and it does not expire because a script was distributed rather than
authored here.

### XXI. Re-Anchoring (不忘初心 · 温故而知新)
Every agent in this project — the driver and every dispatched subagent — MUST keep its original
task and rules in view, and MUST re-confirm them after every core step:
- **不忘初心 (Never Forget the Initial Rules and Task)**: the entry anchor MUST persist BOTH the task
  anchor (goal verbatim, non-goals, acceptance authority, stage plan, decision gates) AND the RULE anchor
  (the operating rules in force: unattended / no approval request / U4 -> next stage / spine before action /
  workspace guard / fast-fail / the gate discipline / budget and report discipline). A compaction, handoff or reentry MUST resume
  from that anchor, never from memory or impression.
- **温故而知新 (Review the Old, Know the New)**: after every core step (stage U4, package
  boundary, checkpoint, subagent return), the agent MUST run compact -> reload -> evaluate and
  answer the five rule-first direction questions, recording one of `on-track` / `correction-applied` /
  `decision-needed`. The review's primary object is the RULES: the current and next action already
  carry the goal, while a dropped rule (e.g. "unattended") leaves no trace in them. Only
  `decision-needed` is surfaced; the audit is a statement, never an approval request.
- The reload is tiered: T0 (the anchor digest at every core step), T1 (the rule digest at stage
  boundaries, after a detected compaction and after a subagent turn-limit stall), T2 (the full
  manual only when a dispatch form is unclear or a stall is handled). A full reload after every
  tool call MUST NOT be substituted — it is ceremony that buries the anchor.
- The full definition (the two concepts, the tiers, the agent obligation and its boundaries)
  lives at `.specify/shared/definitions/re-anchoring-definitions.md` and MUST be referenced, not restated, here.
- This principle adds a reviewing habit, not machinery: it MUST NOT justify a new scorer, a
  ledger, a scheduler or a second checkpoint system.

Rationale: a long run's most expensive failure is silent drift — the loop keeps executing while
the original direction has been lost. Rules loaded once at the start do not survive compaction;
a persisted anchor plus a periodic review does, and it costs one cheap reload per core step.

### XXII. AI-Generated Code Review Policy
Code review follows the authorship of the change, so that a reviewer can always judge the
work it reviews:
- Human-written changes MUST be reviewed by humans through the git-branch-based review flow:
  the change is proposed on a feature branch and merged only after human review approval.
- AI-written changes MUST be reviewed by AI; that review flow is a direct merge to the
  declared trunk, with no pull request opened, followed by an AI review pass that reads the
  merged git history.
- A change with mixed human and AI authorship MUST follow the human review flow.
- The declared trunk, branch model and close-out discipline MUST be read from
  `.specify/workflow/git.md`; this principle states who reviews, never which branch exists.
- An AI review MUST read the merged git history (commits, diffs and messages) as its review
  record, and MUST NOT depend on a separate review ledger or approval gate.
- This policy MUST be the single authoritative statement of review ownership; any
  instructions-level review policy MUST point to this principle instead of restating a
  divergent rule. It governs the git-level review flow only; SDD artifact reviews and
  quality gates remain in force.

Rationale: review is useful only when the reviewer can judge the work, and authorship is the
stable discriminator between human and AI changes. Collapsing both flows into one either
burdens humans with reviewing machine output they did not write or lets AI-generated changes
bypass review entirely; matching the review to the author keeps both flows accountable.

### XXIII. Surface Interface Classification (表面接口分类)
Every command and every skill is a surface with exactly one facing, and the facing decides the
supported default experience:
- A human-facing surface (`external`) is reached by a person expressing intent in natural
  language; its default response is a human-readable answer — a summary, a status or one
  concrete clarifying question — and MUST NOT be a program syntax manual.
- A machine-facing surface (`internal`) is reached through a declared programmatic contract
  (invocation, inputs, outputs, failure) and MUST NOT be registered as a human entry.
- Every surface MUST declare its classification; the declaration is read from its marker and
  MUST NOT be inferred from executor type, model, prompt wording, author or self-description.
- The principle, the closed vocabulary, the human response contract and the programmatic
  contract MUST have exactly one owner document,
  `shared/definitions/surface-interface-definitions.md`, and MUST be referenced, not restated;
  the marker's key and grammar stay owned by
  `shared/definitions/script-interface-definitions.md`.
- Enforcement is the read-only checker `scripts/python/surface-interface-check.py`; a defect is
  named, never silently repaired.
- This principle adds an interface obligation, not machinery: it MUST NOT justify a new
  dispatch channel, a network surface or a second classification data file.

Rationale: the surface's consumer decides its default shape. Mixing the two — answering a
person with a flag matrix, or feeding a machine prose — makes both paths unusable; one
declared facing keeps the human path valuable and the machine path decidable.

## [SECTION_2_NAME]
<!-- Example: Additional Constraints, Security Requirements, Performance Standards, etc. -->

[SECTION_2_CONTENT]
<!-- Example: Technology stack requirements, compliance standards, deployment policies, etc. -->

## [SECTION_3_NAME]
<!-- Example: Development Workflow, Review Process, Quality Gates, etc. -->

[SECTION_3_CONTENT]
<!-- Example: Code review requirements, testing gates, deployment approval process, etc. -->

## Governance
<!-- Projects SHOULD refine this to match their org/governance needs. -->

[GOVERNANCE_RULES]
<!-- Example: Constitution supersedes other guidelines; Amendments require proposal,
review, and version bump; All PRs MUST check compliance with core principles. -->

**Version**: [CONSTITUTION_VERSION] | **Ratified**: [RATIFICATION_DATE] | **Last Amended**: [LAST_AMENDED_DATE]
<!-- Example: Version: 1.0.0 | Ratified: 2025-01-01 | Last Amended: 2025-01-01 -->
