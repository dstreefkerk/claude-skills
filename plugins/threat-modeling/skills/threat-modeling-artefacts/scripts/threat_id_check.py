#!/usr/bin/env python
"""Validate threat-ID uniqueness and cross-reference resolution across artefacts.

Scans the given files for threat IDs matching the format TM-[COMPONENT]-[NUMBER]
(or a custom format supplied via --pattern) and verifies:

- Every threat ID is unique within a single threat-model document.
- Every threat ID referenced in a risk register / acceptance criteria / compliance
  mapping resolves to a threat defined in the threat-model document(s).
- Every threat in the threat-model document is referenced by at least one of the
  downstream artefacts (this check is informational — some threats may legitimately
  not have downstream artefacts yet).

Usage:
    python threat_id_check.py --tm TM_DOC.md [--register R.md ...] [--criteria C.md ...] [--mapping M.md ...]

Returns non-zero exit code if any required check fails. Informational findings
print to stdout without affecting the exit code.

Dependencies: standard library only.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DEFAULT_PATTERN = r"TM-[A-Z]+-\d{3}"


def find_ids(text: str, pattern: re.Pattern[str]) -> list[str]:
    return pattern.findall(text)


def find_definitions(text: str, pattern: re.Pattern[str]) -> list[tuple[str, int]]:
    """Return (id, line_number) tuples where IDs appear in apparent definition contexts.

    Heuristic: an ID is a *definition* if it appears at the start of a markdown
    heading (####, ###, ## or table-cell-leading) or appears in a row beginning
    with `|` in a column 1 position.
    """
    out: list[tuple[str, int]] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if not stripped:
            continue
        if stripped.startswith(("####", "###", "## ", "# ")):
            for tid in pattern.findall(line):
                out.append((tid, lineno))
        elif line.lstrip().startswith("|"):
            # Look for IDs in the first table-cell position
            parts = [c.strip() for c in line.split("|")]
            if len(parts) >= 2:
                first_cell = parts[1]
                for tid in pattern.findall(first_cell):
                    out.append((tid, lineno))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate threat-ID uniqueness and cross-reference resolution."
    )
    parser.add_argument("--tm", action="append", default=[], help="Threat-model document file(s). Required.")
    parser.add_argument("--register", action="append", default=[], help="Risk register file(s).")
    parser.add_argument("--criteria", action="append", default=[], help="Security acceptance criteria file(s).")
    parser.add_argument("--mapping", action="append", default=[], help="Compliance mapping file(s).")
    parser.add_argument(
        "--pattern",
        default=DEFAULT_PATTERN,
        help=f"Threat-ID regex. Default: '{DEFAULT_PATTERN}'.",
    )
    args = parser.parse_args()

    if not args.tm:
        print("ERROR: at least one --tm <file> is required.", file=sys.stderr)
        return 2

    try:
        pattern = re.compile(args.pattern)
    except re.error as exc:
        print(f"ERROR: invalid pattern: {exc}", file=sys.stderr)
        return 2

    exit_code = 0
    defined_ids: dict[str, tuple[Path, int]] = {}
    referenced_by_downstream: set[str] = set()

    # Parse TM documents
    for raw in args.tm:
        path = Path(raw)
        if not path.exists():
            print(f"ERROR: TM document not found: {path}", file=sys.stderr)
            return 2
        text = path.read_text(encoding="utf-8")
        defs = find_definitions(text, pattern)
        seen_in_file: dict[str, int] = {}
        for tid, lineno in defs:
            if tid in seen_in_file:
                print(
                    f"FAIL: duplicate threat ID `{tid}` in {path} "
                    f"(L{seen_in_file[tid]} and L{lineno})"
                )
                exit_code = 1
            else:
                seen_in_file[tid] = lineno
            if tid in defined_ids and defined_ids[tid][0] != path:
                # cross-file duplicates — informational
                other_path, other_line = defined_ids[tid]
                print(
                    f"INFO: threat ID `{tid}` defined in {path}:L{lineno} also in "
                    f"{other_path}:L{other_line}. Confirm intentional."
                )
            defined_ids[tid] = (path, lineno)

    if not defined_ids:
        print("FAIL: no threat IDs found in TM document(s). Check --pattern.")
        return 1
    print(f"OK: found {len(defined_ids)} unique threat ID(s) in TM document(s).")

    # Check downstream artefacts
    for tag, files in (
        ("register", args.register),
        ("criteria", args.criteria),
        ("mapping", args.mapping),
    ):
        for raw in files:
            path = Path(raw)
            if not path.exists():
                print(f"ERROR: {tag} file not found: {path}", file=sys.stderr)
                return 2
            text = path.read_text(encoding="utf-8")
            referenced = find_ids(text, pattern)
            unresolved = [tid for tid in referenced if tid not in defined_ids]
            if unresolved:
                unique = sorted(set(unresolved))
                print(
                    f"FAIL: {path} ({tag}) references {len(unique)} unresolved threat ID(s): "
                    f"{', '.join(unique)}"
                )
                exit_code = 1
            else:
                print(f"OK: {path} ({tag}) — {len(set(referenced))} referenced ID(s), all resolved.")
            referenced_by_downstream.update(tid for tid in referenced if tid in defined_ids)

    # Informational coverage
    if args.register or args.criteria or args.mapping:
        uncovered = sorted(set(defined_ids) - referenced_by_downstream)
        if uncovered:
            print(
                f"INFO: {len(uncovered)} threat ID(s) defined in TM but not referenced "
                f"by any downstream artefact: {', '.join(uncovered)}. "
                f"Some may be intentional; review for completeness."
            )
        else:
            print("OK: every defined threat ID is referenced by at least one downstream artefact.")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
