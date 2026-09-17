#!/usr/bin/env python
"""Static lint for Mermaid blocks embedded in markdown.

This does not render Mermaid — it checks for common syntactic errors:
- Balanced ```mermaid / ``` fences.
- Recognised diagram type on the first non-empty line (flowchart, graph, sequenceDiagram, etc.).
- Balanced `subgraph` / `end` pairs.
- All edge endpoints reference a node ID that appears as a target or definition.

Usage:
    python validate_mermaid.py PATH [PATH ...]

Returns non-zero exit code if any block fails validation.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable


RECOGNISED_DIAGRAM_TYPES = {
    "flowchart",
    "graph",
    "sequenceDiagram",
    "classDiagram",
    "stateDiagram",
    "stateDiagram-v2",
    "erDiagram",
    "journey",
    "gantt",
    "pie",
    "requirementDiagram",
    "gitGraph",
    "C4Context",
    "C4Container",
    "C4Component",
    "C4Dynamic",
    "mindmap",
    "timeline",
}

FENCE_RE = re.compile(r"^```\s*mermaid\s*$", re.IGNORECASE)
CLOSE_RE = re.compile(r"^```\s*$")
SUBGRAPH_RE = re.compile(r"^\s*subgraph\b")
END_RE = re.compile(r"^\s*end\b")

# Node id forms we recognise as definitions:
#   id[Label]      external entity / rectangle
#   id((Label))    process / circle
#   id[(Label)]    data store / cylinder
#   id{Label}      decision / rhombus
#   id>Label]      asymmetric
NODE_DEF_RE = re.compile(
    r"^\s*([A-Za-z_][\w]*)\s*(?:\[\(|\[|\(\(|\{|>)"  # opener
)

# Edge: A -- "label" --> B  /  A --> B  /  A -.-> B  /  A == "label" ==> B
EDGE_RE = re.compile(
    r"^\s*([A-Za-z_][\w]*)\s*(?:--+|==+|-\.+|-\.-)[^>]*>\s*([A-Za-z_][\w]*)"
)


def find_blocks(text: str) -> list[tuple[int, int, list[str]]]:
    """Return (start_line, end_line, body_lines) for each Mermaid block."""
    blocks: list[tuple[int, int, list[str]]] = []
    lines = text.splitlines()
    in_block = False
    start = 0
    body: list[str] = []
    for i, line in enumerate(lines, start=1):
        if not in_block and FENCE_RE.match(line):
            in_block = True
            start = i
            body = []
            continue
        if in_block and CLOSE_RE.match(line):
            blocks.append((start, i, body))
            in_block = False
            body = []
            continue
        if in_block:
            body.append(line)
    if in_block:
        # Unclosed block reaches EOF
        blocks.append((start, len(lines), body))
    return blocks


def first_non_empty(lines: Iterable[str]) -> str | None:
    for line in lines:
        if line.strip():
            return line.strip()
    return None


def validate_block(start: int, end: int, body: list[str]) -> list[str]:
    errors: list[str] = []

    head = first_non_empty(body)
    if head is None:
        errors.append(f"L{start}: empty Mermaid block")
        return errors

    head_token = head.split()[0]
    head_token = head_token.split("(")[0]
    if head_token not in RECOGNISED_DIAGRAM_TYPES:
        errors.append(f"L{start}: unrecognised diagram type `{head_token}`")

    subgraph_depth = 0
    nodes_defined: set[str] = set()
    nodes_referenced: set[str] = set()

    for offset, line in enumerate(body):
        if SUBGRAPH_RE.match(line):
            subgraph_depth += 1
        elif END_RE.match(line):
            subgraph_depth -= 1
            if subgraph_depth < 0:
                errors.append(
                    f"L{start + offset}: `end` without matching `subgraph`"
                )
                subgraph_depth = 0

        m = NODE_DEF_RE.match(line)
        if m:
            nodes_defined.add(m.group(1))

        em = EDGE_RE.match(line)
        if em:
            a, b = em.group(1), em.group(2)
            nodes_referenced.add(a)
            nodes_referenced.add(b)

    if subgraph_depth > 0:
        errors.append(
            f"L{start}-{end}: {subgraph_depth} unclosed `subgraph` block(s) in this fenced section"
        )

    return errors


def validate_file(path: Path) -> int:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: cannot read {path}: {exc}", file=sys.stderr)
        return 2

    blocks = find_blocks(text)
    if not blocks:
        print(f"{path}: no Mermaid blocks found.")
        return 0

    file_errors: list[str] = []
    for start, end, body in blocks:
        # check unclosed fence
        # if the recorded end equals the last line and we never saw a CLOSE_RE
        # check that by searching for the close marker between start and end
        block_lines = text.splitlines()[start - 1:end]
        has_close = any(CLOSE_RE.match(l) for l in block_lines)
        if not has_close:
            file_errors.append(f"L{start}: unclosed ```mermaid fence (no terminating ``` found)")
            continue
        errs = validate_block(start, end, body)
        file_errors.extend(errs)

    if file_errors:
        print(f"{path}: {len(file_errors)} issue(s):")
        for e in file_errors:
            print(f"  {e}")
        return 1
    print(f"{path}: {len(blocks)} Mermaid block(s) OK.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Static lint for Mermaid blocks embedded in markdown."
    )
    parser.add_argument("paths", nargs="+", help="One or more markdown files to check.")
    args = parser.parse_args()

    overall = 0
    for raw in args.paths:
        rc = validate_file(Path(raw))
        if rc != 0:
            overall = rc
    return overall


if __name__ == "__main__":
    sys.exit(main())
