#!/usr/bin/env python
"""Render a CSV file to XLSX via openpyxl.

Optional fallback used when no `xlsx` agent skill is available. Best-fit for
the skill's risk register CSV but works on any well-formed CSV.

Usage:
    python render_to_xlsx.py INPUT.csv [--output OUTPUT.xlsx] [--sheet-name "Risk register"]

Dependencies: openpyxl. Install with:
    pip install openpyxl

Output features:
- First row formatted as a bold header.
- Auto-filter applied across the header row.
- Column widths sized to the longest cell value (capped at 60).
- Freeze panes set to A2 so the header stays visible while scrolling.
- Severity-column cells get a colour fill (Critical = red, High = orange,
  Medium = yellow, Low = green) when a column is detected as a Severity column.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


def check_dependencies() -> int:
    try:
        import openpyxl  # noqa: F401
        return 0
    except ImportError:
        print(
            "ERROR: openpyxl not installed.\n"
            "  Install: pip install openpyxl",
            file=sys.stderr,
        )
        return 1


SEVERITY_COLOURS = {
    "critical": "FFC7CE",
    "high":     "FFD8A8",
    "medium":   "FFEB9C",
    "low":      "C6EFCE",
}


def render(input_csv: Path, output_xlsx: Path, sheet_name: str) -> int:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name[:31] or "Sheet1"

    severity_col_idx: int | None = None
    longest_per_col: dict[int, int] = {}

    with input_csv.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        rows = list(reader)

    if not rows:
        print("ERROR: input CSV is empty.", file=sys.stderr)
        return 2

    header = rows[0]
    for idx, cell in enumerate(header, start=1):
        ws.cell(row=1, column=idx, value=cell)
        if cell.strip().lower() == "severity":
            severity_col_idx = idx
        longest_per_col[idx] = len(str(cell))

    header_font = Font(bold=True)
    for idx in range(1, len(header) + 1):
        c = ws.cell(row=1, column=idx)
        c.font = header_font
        c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

    for r_idx, row in enumerate(rows[1:], start=2):
        for c_idx, cell in enumerate(row, start=1):
            ws.cell(row=r_idx, column=c_idx, value=cell)
            longest_per_col[c_idx] = max(longest_per_col.get(c_idx, 0), len(str(cell)))
            if severity_col_idx is not None and c_idx == severity_col_idx:
                hex_fill = SEVERITY_COLOURS.get(str(cell).strip().lower())
                if hex_fill:
                    ws.cell(row=r_idx, column=c_idx).fill = PatternFill(
                        start_color=hex_fill, end_color=hex_fill, fill_type="solid"
                    )

    last_col_letter = get_column_letter(len(header))
    ws.auto_filter.ref = f"A1:{last_col_letter}{len(rows)}"
    ws.freeze_panes = "A2"

    for idx, width in longest_per_col.items():
        ws.column_dimensions[get_column_letter(idx)].width = min(max(width + 2, 10), 60)

    wb.save(output_xlsx)
    print(f"OK: wrote {output_xlsx}", file=sys.stderr)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a CSV file to XLSX via openpyxl.")
    parser.add_argument("input", help="Input CSV file")
    parser.add_argument("--output", default=None, help="Output XLSX path. Defaults to input with .xlsx extension.")
    parser.add_argument("--sheet-name", default="Risk register", help="Worksheet name. Default: 'Risk register'.")
    args = parser.parse_args()

    rc = check_dependencies()
    if rc != 0:
        return rc

    input_csv = Path(args.input)
    if not input_csv.exists():
        print(f"ERROR: input file not found: {input_csv}", file=sys.stderr)
        return 2
    output_xlsx = Path(args.output) if args.output else input_csv.with_suffix(".xlsx")

    return render(input_csv, output_xlsx, args.sheet_name)


if __name__ == "__main__":
    sys.exit(main())
