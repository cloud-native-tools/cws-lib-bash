#!/usr/bin/env python3
"""canonicalize-readback.py — add the canonical readback fields a producer omitted.

`references/quality-gate.md` fixes the minimum report shape for every
`references/types/<engine>/scripts/native-readback.py` report:

    engine, source{path,sha256}, actual, semantic{status,...},
    visual{...}, overall, unsupported, not_evaluated

Engines grew independent schemas (`actual_counts`, `overall_status`,
`overall.status`, `status`, `records`, ...). This module projects any of those
onto the canonical keys **without inventing evidence**: it only renames or
nests data the producer already wrote. A field that has no source stays absent,
and `canonicalize` records why in `canonicalization.derived`.

`actual` is only ever filled from the producer's own extraction of the native
file (`records`, `actual_counts`, `records.source`). It is never copied from
`--semantics`; when a producer wrote no extraction, `actual` is left absent and
the missing key is reported, not fabricated.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

VERSION = "1.0.0"
CANONICAL = ("engine", "source", "actual", "semantic", "visual", "overall",
             "unsupported", "not_evaluated")
STATUSES = ("pass", "partial", "fail", "unsupported", "not_evaluated")


def _status_of(value):
    """Accept `"pass"`, `{"status": "pass"}`, `{"overall": "pass"}` shapes."""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        for key in ("status", "overall", "result"):
            nested = value.get(key)
            if isinstance(nested, str):
                return nested
    return None


def _first(mapping, *keys):
    for key in keys:
        if key in mapping and mapping[key] is not None:
            return mapping[key]
    return None


def canonicalize(report):
    """Return (report, notes). Mutates nothing the producer wrote."""
    if not isinstance(report, dict):
        raise ValueError("report must be a JSON object")
    out = dict(report)
    notes = []

    # `actual`: the producer's own extraction of the native artifact.
    if "actual" not in out:
        for key in ("records", "actual_counts", "actual_records"):
            value = out.get(key)
            if value is not None:
                out["actual"] = value
                notes.append({"field": "actual", "from": key})
                break

    # `overall`: producers wrote str, {"status":...}, or `status`.
    if "overall" not in out:
        value = _first(out, "overall_status", "status")
        status = _status_of(value)
        if status is not None:
            out["overall"] = status
            notes.append({"field": "overall", "from": "overall_status/status"})

    # `not_evaluated`: some producers use camelCase or a generic bucket.
    if "not_evaluated" not in out:
        for key in ("notEvaluated", "unsupported_or_not_evaluated"):
            value = out.get(key)
            if isinstance(value, list):
                out["not_evaluated"] = value
                notes.append({"field": "not_evaluated", "from": key})
                break

    if "unsupported" not in out and isinstance(out.get("unsupported_constructs"), list):
        out["unsupported"] = list(out["unsupported_constructs"])
        notes.append({"field": "unsupported", "from": "unsupported_constructs"})

    # `source`: PlantUML nests it under `inputs`.
    if "source" not in out and isinstance(out.get("inputs"), dict):
        nested = out["inputs"].get("source")
        if isinstance(nested, dict):
            out["source"] = nested
            notes.append({"field": "source", "from": "inputs.source"})

    # `semantic`/`visual` must be objects; a bare status string is wrapped.
    for key in ("semantic", "visual"):
        value = out.get(key)
        if isinstance(value, str):
            out[key] = {"status": value}
            notes.append({"field": key, "from": f"{key} (string status)"})
        elif isinstance(value, dict) and "status" not in value:
            status = _status_of(value)
            if status is not None:
                out[key] = {**value, "status": status}
                notes.append({"field": f"{key}.status", "from": f"{key} nested status"})

    missing = [key for key in CANONICAL if key not in out]
    if notes:
        existing = out.get("canonicalization")
        prior = existing.get("derived", []) if isinstance(existing, dict) else []
        out["canonicalization"] = {
            "version": VERSION,
            "derived": prior + notes,
            "missing": missing,
            "note": "field names projected onto the quality-gate shape; no value was "
                    "computed, re-measured, or copied from --semantics",
        }
    elif missing:
        out["canonicalization"] = {"version": VERSION, "derived": [], "missing": missing}
    return out


def missing_fields(report):
    return [key for key in CANONICAL if key not in report]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Project a native-readback report onto the canonical quality-gate keys. "
                    "Adds only fields the producer omitted and never invents values.",
        allow_abbrev=False,
    )
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--input", type=Path, required=True, help="existing readback report")
    parser.add_argument("--output", type=Path, required=True, help="new path; must not exist")
    parser.add_argument("--in-place", action="store_true",
                        help="rewrite --input (producer-owned file, opt-in only)")
    args = parser.parse_args(argv)
    if not args.input.is_file():
        print(f"error: input not found: {args.input}", file=sys.stderr)
        return 2
    if not args.in_place and args.output.exists():
        print(f"error: refusing to overwrite: {args.output}", file=sys.stderr)
        return 2
    try:
        report = json.loads(args.input.read_text(encoding="utf-8"))
        result = canonicalize(report)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    target = args.input if args.in_place else args.output
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = {
        "report": str(target),
        "derived": [item["field"] for item in result.get("canonicalization", {}).get("derived", [])],
        "missing": missing_fields(result),
    }
    print(json.dumps(summary, ensure_ascii=False))
    return 0 if not summary["missing"] else 3


if __name__ == "__main__":
    raise SystemExit(main())