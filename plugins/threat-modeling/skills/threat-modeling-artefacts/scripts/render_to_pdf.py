#!/usr/bin/env python
"""Render a markdown file to PDF via pandoc.

Optional fallback used when no `pdf` agent skill is available.

Usage:
    python render_to_pdf.py INPUT.md [--output OUTPUT.pdf] [--engine xelatex|wkhtmltopdf|...]

Dependencies: pandoc + a PDF engine. Pandoc supports several engines:
    xelatex     - via TeX Live (Linux), MiKTeX (Windows), MacTeX (macOS)
    wkhtmltopdf - cross-platform; less typographic quality but simpler
    weasyprint  - Python-based; pip install weasyprint
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


CANDIDATE_ENGINES = ["xelatex", "wkhtmltopdf", "weasyprint", "tectonic", "pdflatex"]


def check_dependencies(engine: str | None) -> tuple[int, str | None]:
    if shutil.which("pandoc") is None:
        print(
            "ERROR: pandoc not found on PATH.\n"
            "  Install: https://pandoc.org/installing.html",
            file=sys.stderr,
        )
        return 1, None

    if engine:
        if shutil.which(engine) is None:
            print(
                f"ERROR: requested PDF engine `{engine}` not found on PATH.",
                file=sys.stderr,
            )
            return 1, None
        return 0, engine

    for candidate in CANDIDATE_ENGINES:
        if shutil.which(candidate) is not None:
            return 0, candidate

    print(
        "ERROR: no PDF engine found on PATH. Tried: " + ", ".join(CANDIDATE_ENGINES) + ".\n"
        "  Install one — e.g. `winget install MiKTeX.MiKTeX` (Windows) or "
        "`brew install --cask mactex` (macOS) or `apt install texlive-xetex` (Linux),\n"
        "  or `pip install weasyprint` for a lightweight cross-platform option.",
        file=sys.stderr,
    )
    return 1, None


def render(input_md: Path, output_pdf: Path, engine: str, use_mermaid_filter: bool) -> int:
    cmd: list[str] = [
        "pandoc",
        str(input_md),
        "-o",
        str(output_pdf),
        f"--pdf-engine={engine}",
    ]
    if use_mermaid_filter:
        # Resolve via shutil.which so we hand pandoc the absolute path. On
        # Windows the entry point is mermaid-filter.cmd; pandoc's -F lookup
        # doesn't honour PATHEXT and so fails on the bare name. shutil.which
        # honours PATHEXT and returns the full path with extension, which
        # pandoc accepts.
        filter_exec = (
            shutil.which("mermaid-filter")
            or shutil.which("mermaid-filter.cmd")
        )
        if filter_exec is None:
            print(
                "WARN: --mermaid was requested but `mermaid-filter` is not on PATH. "
                "Mermaid diagrams will render as fenced code blocks rather than images. "
                "Install with `npm install -g mermaid-filter` (or pre-render via "
                "`scripts/prerender_mermaid.py` and chain). Continuing without the filter.",
                file=sys.stderr,
            )
        else:
            cmd.extend(["-F", filter_exec])

    print(f"Running: {' '.join(cmd)}", file=sys.stderr)
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: pandoc returned non-zero exit ({exc.returncode}).", file=sys.stderr)
        return exc.returncode
    print(f"OK: wrote {output_pdf} via engine {engine}", file=sys.stderr)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render markdown to PDF via pandoc.")
    parser.add_argument("input", help="Input markdown file")
    parser.add_argument("--output", default=None, help="Output PDF path. Defaults to input with .pdf extension.")
    parser.add_argument(
        "--engine",
        default=None,
        help=f"PDF engine to use. If unset, auto-detects from: {', '.join(CANDIDATE_ENGINES)}.",
    )
    parser.add_argument(
        "--mermaid",
        action="store_true",
        help="Use mermaid-filter if available, to render Mermaid blocks inline.",
    )
    args = parser.parse_args()

    rc, engine = check_dependencies(args.engine)
    if rc != 0:
        return rc
    assert engine is not None

    input_md = Path(args.input)
    if not input_md.exists():
        print(f"ERROR: input file not found: {input_md}", file=sys.stderr)
        return 2
    output_pdf = Path(args.output) if args.output else input_md.with_suffix(".pdf")

    return render(input_md, output_pdf, engine, args.mermaid)


if __name__ == "__main__":
    sys.exit(main())
