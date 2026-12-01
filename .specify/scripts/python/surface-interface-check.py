#!/usr/bin/env python3
"""Surface-interface classification checker (Feature 113) — read-only.

The single owner of the criteria and the values' meaning is
``.specify/shared/definitions/surface-interface-definitions.md``; the marker's key and grammar stay
owned by ``.specify/shared/definitions/script-interface-definitions.md``. This engine restates
neither: it enumerates the authoritative surface tree at run time and reports what the
declarations say.

Usage::

    surface-interface-check.py --action check     [--repo <root>] [--format text|json]
    surface-interface-check.py --action inventory [--repo <root>] [--format text|json]
    surface-interface-check.py --action lookup --unit-id <id> [--repo <root>] [--format text|json]

Actions:

* ``check`` — enumerate every surface of the detected tree mode, judge each declaration and
  the dangling scope, and report the closed finding kinds
  (``missing-classification`` / ``duplicate-classification`` / ``invalid-classification`` /
  ``layer-conflict`` / ``command-entry-conflict`` / ``dangling-classification`` /
  ``inventory-truncated`` / ``copy-disagreement``);
* ``inventory`` — emit the single derived view (``mode``, ``roots``, ``generated_at``,
  ``coverage``, one row per surface); a missing declaration shows as the literal
  ``unclassified``, never as an omitted row;
* ``lookup --unit-id <id>`` — return exactly one surface record with the same fields as an
  inventory row; an internal skill carries its declared ``human_entry``.

Two tree modes exist. **framework-source** enumerates ``.specify/templates/commands/*.md``,
``skills/external/*/SKILL.md`` and ``skills/internal/*/SKILL.md``. **client-install**
enumerates ``.specify/skills/<name>/SKILL.md``, ``.specify/skills/internal/<name>/SKILL.md``
and the present per-tool command-copy trees (the generated marker line carries the value;
copies of one stem are deduplicated and required to agree). A tree matching neither mode is
``owner-unavailable`` — never a green empty run.

Exit codes: ``0`` clean (``check``) / view emitted (``inventory``) / record found
(``lookup``); ``1`` at least one finding (``check``) or unit id not found (``lookup``);
``2`` input error or an unreadable owner / undetectable tree mode (``owner-unavailable``).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

#: The closed classification vocabulary. These two literals are the engine's executing
#: spelling of the owner page's declared values; a contract test asserts equality in both
#: directions (checker contract C-210).
CLASSIFICATION_VALUES = ("external", "internal")

#: The closed finding-kind vocabulary (checker contract C-203).
FINDING_KINDS = (
    "missing-classification",
    "duplicate-classification",
    "invalid-classification",
    "layer-conflict",
    "command-entry-conflict",
    "dangling-classification",
    "inventory-truncated",
    "copy-disagreement",
)

#: Tree mode names (owner page § 4).
FRAMEWORK_SOURCE = "framework-source"
CLIENT_INSTALL = "client-install"

COMMAND_ROOT = ".specify/templates/commands"
EXTERNAL_SKILL_ROOT = "skills/external"
INTERNAL_SKILL_ROOT = "skills/internal"
CLIENT_SKILL_ROOT = ".specify/skills"
CLIENT_INTERNAL_ROOT = ".specify/skills/internal"

#: Per-tool generated command-copy directories and their file suffix.
TOOL_COPY_DIRS = (
    (".claude/commands", ".md"),
    (".github/prompts", ".prompt.md"),
    (".qoder/commands", ".md"),
    (".opencode/command", ".md"),
)

#: Dangling-scan exclusions (owner page § 5): fixture examples and dated records are not
#: surface declarations.
DANGLING_EXCLUDED_PREFIXES = (
    "tests/",
    ".specify/archive/",
    ".specify/specs/",
    ".specify/history/",
)

#: Directory components never walked (VCS/caches/scratch).
IGNORED_PARTS = {"__pycache__", "node_modules", ".git", ".venv", ".tmp"}

MARKER_LINE_RE = re.compile(r"^\s{0,3}classification\s*:\s*(.*?)\s*$")
GEN_TOKEN_RE = re.compile(r"\[classification=([A-Za-z_-]+)\]")
HUMAN_ENTRY_RE = re.compile(r"^## Programmatic Contract\s*$(.*?)(?=^## |\Z)", re.M | re.S)
HUMAN_ENTRY_FIELD_RE = re.compile(r"^-\s*`human_entry`\s*:\s*(.+?)\s*$", re.M)
HUMAN_ENTRY_VALUE_RE = re.compile(r"`(/speckit\.[A-Za-z0-9_-]+)`|\bnone\b")


def _read(path: Path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _frontmatter_marker_lines(text: str):
    """The `classification` lines of the file's leading YAML frontmatter, with line numbers.

    The marker's grammar lives in a surface's YAML frontmatter; a line of prose elsewhere in
    the file is a mention, never a declaration.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return []
    found = []
    for index, line in enumerate(lines[1:], start=2):
        if line.strip() == "---":
            break
        match = MARKER_LINE_RE.match(line)
        if match:
            found.append((index, match.group(1)))
    return found


def _finding(kind: str, surface: str, path: str, detail: str, line=None) -> dict:
    return {"kind": kind, "surface": surface, "path": path, "detail": detail, "line": line}


def _classify_surface_file(path: Path, root: Path, unit_id: str, kind: str, layer: str,
                           expected: str, conflict_kind: str):
    """Judge one surface file's marker; return ``(classification_or_unclassified, findings)``."""
    rel = path.relative_to(root).as_posix()
    text = _read(path)
    if text is None:
        return "unclassified", [_finding("missing-classification", unit_id, rel,
                                         "surface file is unreadable")]
    occurrences = _frontmatter_marker_lines(text)
    if not occurrences:
        return "unclassified", [_finding(
            "missing-classification", unit_id, rel,
            "no classification marker in the frontmatter")]
    if len(occurrences) > 1:
        return "unclassified", [_finding(
            "duplicate-classification", unit_id, rel,
            "the classification key appears %d times in one frontmatter" % len(occurrences),
            occurrences[1][0])]
    line, value = occurrences[0]
    if value not in CLASSIFICATION_VALUES:
        return "unclassified", [_finding(
            "invalid-classification", unit_id, rel,
            "value %r is outside the closed set %s" % (value, "/".join(CLASSIFICATION_VALUES)),
            line)]
    if value != expected:
        if conflict_kind == "command-entry-conflict":
            return value, [_finding(
                conflict_kind, unit_id, rel,
                "a command declares %r; the command namespace is human-facing (external)"
                % value, line)]
        return value, [_finding(
            conflict_kind, unit_id, rel,
            "value %r contradicts the layer %s (expected %r)" % (value, layer, expected),
            line)]
    return value, []


def _human_entry_of(text: str):
    match = HUMAN_ENTRY_RE.search(text)
    if not match:
        return None
    field = HUMAN_ENTRY_FIELD_RE.search(match.group(1))
    if not field:
        return None
    raw = field.group(1)
    value = HUMAN_ENTRY_VALUE_RE.search(raw)
    if not value:
        return raw.strip().strip("`")
    return value.group(1) or "none"


def _row(path: Path, root: Path, unit_id: str, kind: str, layer: str):
    text = _read(path) or ""
    occurrences = _frontmatter_marker_lines(text)
    classification = occurrences[0][1] if len(occurrences) == 1 else "unclassified"
    if classification not in CLASSIFICATION_VALUES:
        classification = "unclassified"
    row = {
        "unit_id": unit_id,
        "kind": kind,
        "path": path.relative_to(root).as_posix(),
        "layer": layer,
        "classification": classification,
    }
    if kind == "skill" and layer == "skills-internal":
        row["human_entry"] = _human_entry_of(text)
    return row


def _iter_markdown(root: Path, base: Path):
    for path in sorted(base.rglob("*.md")):
        inner_parts = path.relative_to(base).parts[:-1]
        if any(part in IGNORED_PARTS or part.startswith(".") for part in inner_parts):
            continue
        rel = path.relative_to(root).as_posix()
        if any(rel.startswith(prefix) for prefix in DANGLING_EXCLUDED_PREFIXES):
            continue
        yield path


def _dangling_findings(root: Path, roots, enumerated: set):
    findings = []
    for base_rel in roots:
        base = root / base_rel
        if not base.is_dir():
            continue
        for path in _iter_markdown(root, base):
            rel = path.relative_to(root).as_posix()
            if rel in enumerated:
                continue
            text = _read(path)
            if text is None:
                continue
            if _frontmatter_marker_lines(text):
                findings.append(_finding(
                    "dangling-classification", rel, rel,
                    "a classification marker sits inside the declaration roots but outside "
                    "the enumerated surface set"))
    return findings


def _truncated(root: Path, base_rel: str, pattern: str) -> bool:
    base = root / base_rel
    if not base.is_dir():
        return True
    return not any(base.glob(pattern))


def _coverage(rows) -> dict:
    by_kind = {}
    by_layer = {}
    by_classification = {}
    for row in rows:
        by_kind[row["kind"]] = by_kind.get(row["kind"], 0) + 1
        by_layer[row["layer"]] = by_layer.get(row["layer"], 0) + 1
        by_classification[row["classification"]] = by_classification.get(
            row["classification"], 0) + 1
    return {
        "surfaces": len(rows),
        "commands": by_kind.get("command", 0),
        "skills": by_kind.get("skill", 0),
        "external": by_classification.get("external", 0),
        "internal": by_classification.get("internal", 0),
        "unclassified": by_classification.get("unclassified", 0),
        "gaps": by_classification.get("unclassified", 0),
        "by_kind": by_kind,
        "by_layer": by_layer,
        "by_classification": by_classification,
    }


def _enumerate_framework(root: Path):
    rows, findings, enumerated = [], [], set()

    for path in sorted((root / COMMAND_ROOT).glob("*.md")) if (root / COMMAND_ROOT).is_dir() else []:
        unit = "/speckit.%s" % path.stem
        classification, found = _classify_surface_file(
            path, root, unit, "command", "commands", "external", "command-entry-conflict")
        rows.append(_row(path, root, unit, "command", "commands"))
        findings.extend(found)
        enumerated.add(path.relative_to(root).as_posix())

    for base_rel, layer, expected in (
            (EXTERNAL_SKILL_ROOT, "skills-external", "external"),
            (INTERNAL_SKILL_ROOT, "skills-internal", "internal")):
        base = root / base_rel
        for path in sorted(base.glob("*/SKILL.md")) if base.is_dir() else []:
            unit = "skill:%s" % path.parent.name
            classification, found = _classify_surface_file(
                path, root, unit, "skill", layer, expected, "layer-conflict")
            rows.append(_row(path, root, unit, "skill", layer))
            findings.extend(found)
            enumerated.add(path.relative_to(root).as_posix())

    for base_rel, pattern in ((COMMAND_ROOT, "*.md"),
                              (EXTERNAL_SKILL_ROOT, "*/SKILL.md"),
                              (INTERNAL_SKILL_ROOT, "*/SKILL.md")):
        if _truncated(root, base_rel, pattern):
            findings.append(_finding(
                "inventory-truncated", base_rel, base_rel,
                "the root is missing or yields zero surfaces inside a detected mode"))

    roots = [COMMAND_ROOT, EXTERNAL_SKILL_ROOT, INTERNAL_SKILL_ROOT]
    findings.extend(_dangling_findings(root, roots, enumerated))
    return rows, findings, roots


def _copy_token(path: Path):
    text = _read(path)
    if text is None:
        return None
    head = "\n".join(text.splitlines()[:5])
    match = GEN_TOKEN_RE.search(head)
    return match.group(1) if match else None


def _enumerate_client(root: Path):
    rows, findings, enumerated = [], [], set()

    client_skills = root / CLIENT_SKILL_ROOT
    for base_rel, layer, expected in (
            (CLIENT_SKILL_ROOT, "skills-external", "external"),
            (CLIENT_INTERNAL_ROOT, "skills-internal", "internal")):
        base = root / base_rel
        pattern = "*/SKILL.md"
        for path in sorted(base.glob(pattern)) if base.is_dir() else []:
            unit = "skill:%s" % path.parent.name
            classification, found = _classify_surface_file(
                path, root, unit, "skill", layer, expected, "layer-conflict")
            rows.append(_row(path, root, unit, "skill", layer))
            findings.extend(found)
            enumerated.add(path.relative_to(root).as_posix())
        if _truncated(root, base_rel, pattern):
            findings.append(_finding(
                "inventory-truncated", base_rel, base_rel,
                "the root is missing or yields zero surfaces inside a detected mode"))

    copies = {}
    present_tool_dirs = []
    for dir_rel, suffix in TOOL_COPY_DIRS:
        base = root / dir_rel
        if not base.is_dir():
            continue
        present_tool_dirs.append(dir_rel)
        for path in sorted(base.glob("speckit.*")):
            name = path.name
            if not name.startswith("speckit."):
                continue
            stem = name[len("speckit."):]
            if suffix and stem.endswith(suffix):
                stem = stem[: -len(suffix)]
            copies.setdefault(stem, []).append(path)

    for stem in sorted(copies):
        unit = "/speckit.%s" % stem
        entries = copies[stem]
        values = [(path, _copy_token(path)) for path in entries]
        rels = [path.relative_to(root).as_posix() for path in entries]
        distinct = sorted({value for _p, value in values if value is not None})
        if any(value is None for _p, value in values):
            missing = [path.relative_to(root).as_posix()
                       for path, value in values if value is None]
            findings.append(_finding(
                "missing-classification", unit, missing[0],
                "generated copy carries no classification token: %s" % ", ".join(missing)))
        bad = [value for value in distinct if value not in CLASSIFICATION_VALUES]
        for value in bad:
            findings.append(_finding(
                "invalid-classification", unit, rels[0],
                "token value %r is outside the closed set %s"
                % (value, "/".join(CLASSIFICATION_VALUES))))
        if len(distinct) > 1:
            findings.append(_finding(
                "copy-disagreement", unit, rels[0],
                "copies of stem %r disagree: %s" % (stem, ", ".join(
                    "%s at %s" % (value, path.relative_to(root).as_posix())
                    for path, value in values if value is not None))))
            classification = "unclassified"
        elif distinct and distinct[0] in CLASSIFICATION_VALUES:
            classification = distinct[0]
            if classification != "external":
                findings.append(_finding(
                    "command-entry-conflict", unit, rels[0],
                    "a command copy declares %r; the command namespace is human-facing "
                    "(external)" % classification))
        else:
            classification = "unclassified"
        rows.append({
            "unit_id": unit,
            "kind": "command",
            "path": rels[0],
            "layer": "client-command-copy",
            "classification": classification,
        })

    roots = [CLIENT_SKILL_ROOT, CLIENT_INTERNAL_ROOT] + present_tool_dirs
    scan_roots = [CLIENT_SKILL_ROOT]
    findings.extend(_dangling_findings(root, scan_roots, enumerated))
    return rows, findings, roots


def _detect_mode(root: Path):
    if (root / COMMAND_ROOT).is_dir() or (root / "skills").is_dir():
        return FRAMEWORK_SOURCE
    if (root / CLIENT_SKILL_ROOT).is_dir():
        return CLIENT_INSTALL
    return None


def _finding_sort_key(finding: dict):
    order = {kind: index for index, kind in enumerate(FINDING_KINDS)}
    return (order.get(finding["kind"], len(FINDING_KINDS)), finding.get("surface", ""))


def _error(message: str, fmt: str, name: str) -> int:
    print("owner-unavailable: %s" % message, file=sys.stderr)
    if fmt == "json":
        print(json.dumps({"error": "owner-unavailable", "detail": message}, sort_keys=True))
    return 2


def _coverage_text(coverage: dict) -> str:
    by_layer = ",".join("%s:%d" % (key, coverage["by_layer"][key])
                        for key in sorted(coverage["by_layer"]))
    by_kind = ",".join("%s:%d" % (key, coverage["by_kind"][key])
                       for key in sorted(coverage["by_kind"]))
    return ("surfaces=%d commands=%d skills=%d external=%d internal=%d unclassified=%d "
            "gaps=%d by_kind=%s by_layer=%s" % (
                coverage["surfaces"], coverage["commands"], coverage["skills"],
                coverage["external"], coverage["internal"], coverage["unclassified"],
                coverage["gaps"], by_kind, by_layer))


def _surface_text(row: dict) -> str:
    return ("surface: %s | kind=%s | layer=%s | classification=%s | path=%s | "
            "human_entry=%s" % (
                row["unit_id"], row["kind"], row["layer"], row["classification"],
                row["path"], row.get("human_entry") or "-"))


def _header_text(mode: str, roots, generated_at: str, coverage: dict) -> list:
    return [
        "mode: %s" % mode,
        "roots: %s" % ", ".join(roots),
        "generated_at: %s" % generated_at,
        "coverage: %s" % _coverage_text(coverage),
    ]


def action_check(root: Path, fmt: str) -> int:
    mode = _detect_mode(root)
    if mode is None:
        return _error("no authoritative surface tree detected (neither %s nor %s)"
                      % (FRAMEWORK_SOURCE, CLIENT_INSTALL), fmt, "surface-interface-check.py")
    rows, findings, roots = (_enumerate_framework(root) if mode == FRAMEWORK_SOURCE
                             else _enumerate_client(root))
    findings = sorted(findings, key=_finding_sort_key)
    coverage = _coverage(rows)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    red_kind = findings[0]["kind"] if findings else None

    if fmt == "json":
        print(json.dumps({
            "mode": mode,
            "roots": roots,
            "generated_at": generated_at,
            "coverage": coverage,
            "findings": findings,
            "red_kind": red_kind,
        }, indent=2, sort_keys=True))
    else:
        for line in _header_text(mode, roots, generated_at, coverage):
            print(line)
        for finding in findings:
            print("finding: %s | %s | %s | %s" % (
                finding["kind"], finding["surface"], finding["path"], finding["detail"]))
        print("result: findings=%d red_kind=%s" % (len(findings), red_kind or "none"))
    return 1 if findings else 0


def action_inventory(root: Path, fmt: str) -> int:
    mode = _detect_mode(root)
    if mode is None:
        return _error("no authoritative surface tree detected (neither %s nor %s)"
                      % (FRAMEWORK_SOURCE, CLIENT_INSTALL), fmt, "surface-interface-check.py")
    rows, _findings, roots = (_enumerate_framework(root) if mode == FRAMEWORK_SOURCE
                              else _enumerate_client(root))
    coverage = _coverage(rows)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if fmt == "json":
        print(json.dumps({
            "mode": mode,
            "roots": roots,
            "generated_at": generated_at,
            "coverage": coverage,
            "surfaces": rows,
        }, indent=2, sort_keys=True))
    else:
        for line in _header_text(mode, roots, generated_at, coverage):
            print(line)
        for row in rows:
            print(_surface_text(row))
    return 0


def action_lookup(root: Path, fmt: str, unit_id) -> int:
    mode = _detect_mode(root)
    if mode is None:
        return _error("no authoritative surface tree detected (neither %s nor %s)"
                      % (FRAMEWORK_SOURCE, CLIENT_INSTALL), fmt, "surface-interface-check.py")
    if not unit_id:
        print("error: --action lookup requires --unit-id <id>", file=sys.stderr)
        return 2
    rows, _findings, _roots = (_enumerate_framework(root) if mode == FRAMEWORK_SOURCE
                               else _enumerate_client(root))
    matches = [row for row in rows if row["unit_id"] == unit_id]
    if not matches:
        if fmt == "json":
            print(json.dumps({"found": False, "unit_id": unit_id}, sort_keys=True))
        else:
            print("lookup: not-found | unit_id=%s" % unit_id)
        return 1
    row = matches[0]
    if fmt == "json":
        print(json.dumps(row, indent=2, sort_keys=True))
    else:
        print(_surface_text(row))
    return 0


# --version, wired through the one version source
#
# `guard_argv()` answers `--version` (and rejects an undeclared option) BEFORE any parser
# reads the line; `--help` is left to this module's own argparse body. The import is
# guarded so an engine copied WITHOUT the shared helper still runs its actions.
_SIG_DIR = str(Path(__file__).resolve().parent)
if _SIG_DIR not in sys.path:
    sys.path.insert(0, _SIG_DIR)
try:
    from script_interface_cli import configure_parser as _sig_configure
    from script_interface_cli import guard_argv as _sig_guard
except ImportError:  # a sandbox/handler copy carries the engine but not the helper
    def _sig_configure(parser, **_kwargs):
        return parser

    def _sig_guard(_argv=None, declared=None, **_kwargs):
        return None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Read-only surface-interface checker: --action check judges every command and "
            "skill declaration; --action inventory emits the derived single view; --action "
            "lookup --unit-id <id> returns one surface record. Two tree modes: "
            "framework-source (.specify/templates/commands + skills/external + skills/internal) and "
            "client-install (.specify/skills + present per-tool command-copy trees)."),
    )
    _sig_configure(
        parser,
        effects="none; the engine reads the tree and prints, and writes no file",
        codes="0 clean or view emitted or record found; 1 findings or unit id not found; "
              "2 input error or owner-unavailable (undetectable tree mode)")
    parser.add_argument("--action", required=True, choices=("check", "inventory", "lookup"))
    parser.add_argument("--repo", default=None,
                        help="repository root to inspect (default: the current directory)")
    parser.add_argument("--format", default="text", choices=("text", "json"))
    parser.add_argument("--unit-id", default=None, help="unit id for --action lookup")
    return parser


def main(argv=None) -> int:
    _sig_guard(argv, declared=["--action", "--repo", "--format", "--unit-id"])
    args = build_parser().parse_args(argv)
    root = Path(args.repo).expanduser().resolve() if args.repo else Path.cwd()
    if not root.is_dir():
        print("error: --repo is not a directory: %s" % root, file=sys.stderr)
        return 2
    if args.action == "check":
        return action_check(root, args.format)
    if args.action == "inventory":
        return action_inventory(root, args.format)
    return action_lookup(root, args.format, args.unit_id)


if __name__ == "__main__":
    sys.exit(main())