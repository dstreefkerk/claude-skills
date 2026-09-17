#!/usr/bin/env python
"""Convert the skill's risk-register CSV into a Jira-compatible import CSV.

Column mapping:
    Threat ID         -> Summary prefix (e.g. "[TM-API-003] Description")
    Description       -> Description
    Severity          -> Priority (Critical=Highest, High=High, Medium=Medium, Low=Low)
    Owner             -> Assignee
    Due date          -> Due Date
    Status            -> Status (mapped to a generic Jira workflow; customise per your org)
    Mitigation status -> Labels
    Risk score        -> Custom field "Risk Score"

Output is a Jira CSV importer-ready file. After importing, you may still need to
map fields in the Jira import wizard for custom fields.

Usage:
    python risk_register_to_jira_csv.py INPUT.csv [--output OUTPUT.csv] [--project KEY]

Dependencies: standard library only.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path


SEVERITY_TO_PRIORITY = {
    "critical": "Highest",
    "high": "High",
    "medium": "Medium",
    "low": "Low",
}

STATUS_TO_JIRA = {
    "identified": "To Do",
    "in progress": "In Progress",
    "mitigated": "Done",
    "mitigated (partial)": "In Progress",
    "accepted": "Won't Do",
    "transferred": "Done",
    "avoided": "Done",
}


def convert(input_csv: Path, output_csv: Path, project_key: str | None) -> int:
    with input_csv.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        in_fields = reader.fieldnames or []

    required = {"Threat ID", "Description", "Severity", "Owner", "Status"}
    missing = required - set(in_fields)
    if missing:
        print(f"ERROR: input CSV missing required columns: {sorted(missing)}", file=sys.stderr)
        return 2

    out_fields = [
        "Summary",
        "Description",
        "Priority",
        "Assignee",
        "Due Date",
        "Status",
        "Labels",
        "Issue Type",
        "Risk Score",
    ]
    if project_key:
        out_fields.insert(0, "Project Key")

    with output_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=out_fields)
        writer.writeheader()
        for row in rows:
            severity = row.get("Severity", "").strip().lower()
            status = row.get("Status", "").strip().lower()
            mit_status = row.get("Mitigation status", "").strip()
            tid = row.get("Threat ID", "").strip()
            desc = row.get("Description", "").strip()

            summary = f"[{tid}] {desc}" if tid else desc
            labels = []
            if mit_status:
                labels.append(f"mitigation-{mit_status.replace(' ', '-').lower()}")
            stride = row.get("STRIDE", "").strip()
            if stride:
                for letter in stride.replace(",", " ").split():
                    labels.append(f"stride-{letter}")
            component = row.get("Component", "").strip()
            if component:
                labels.append(f"component-{component.replace(' ', '-').lower()}")

            out_row = {
                "Summary": summary,
                "Description": (
                    f"{desc}\n\n"
                    f"*Mitigation:* {row.get('Mitigation summary', '')}\n"
                    f"*Residual risk:* {row.get('Residual risk', '')}\n"
                    f"*Notes:* {row.get('Notes', '')}"
                ).strip(),
                "Priority": SEVERITY_TO_PRIORITY.get(severity, "Medium"),
                "Assignee": row.get("Owner", "").strip(),
                "Due Date": row.get("Due date", "").strip(),
                "Status": STATUS_TO_JIRA.get(status, "To Do"),
                "Labels": " ".join(labels),
                "Issue Type": "Task",
                "Risk Score": row.get("Risk score", "").strip(),
            }
            if project_key:
                out_row["Project Key"] = project_key
            writer.writerow(out_row)

    print(f"OK: wrote {output_csv} with {len(rows)} row(s).", file=sys.stderr)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert the risk-register CSV into a Jira-compatible import CSV."
    )
    parser.add_argument("input", help="Input risk-register CSV")
    parser.add_argument("--output", default=None, help="Output CSV path. Defaults to <input>-jira.csv.")
    parser.add_argument(
        "--project",
        default=None,
        help=(
            "Optional Jira project key (e.g. SEC, RISK). If supplied, a Project Key column is added "
            "with this value on every row, which is helpful for multi-project Jira instances."
        ),
    )
    args = parser.parse_args()

    input_csv = Path(args.input)
    if not input_csv.exists():
        print(f"ERROR: input file not found: {input_csv}", file=sys.stderr)
        return 2
    if args.output:
        output_csv = Path(args.output)
    else:
        output_csv = input_csv.with_name(input_csv.stem + "-jira.csv")

    return convert(input_csv, output_csv, args.project)


if __name__ == "__main__":
    sys.exit(main())
