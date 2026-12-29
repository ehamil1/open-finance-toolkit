"""Create and maintain a simple month-end close checklist."""
from datetime import date
import re

HEADERS = ["period", "task_id", "task", "owner", "status", "completed_on"]
DEFAULT_TASKS = [
    ("01", "Reconcile bank accounts", "Cash"),
    ("02", "Reconcile accounts receivable", "AR"),
    ("03", "Reconcile accounts payable", "AP"),
    ("04", "Review prepaid and accrual schedules", "GL"),
    ("05", "Review fixed assets and depreciation", "GL"),
    ("06", "Review payroll and commissions", "Payroll"),
    ("07", "Review intercompany balances", "GL"),
    ("08", "Review trial balance and unusual entries", "Controller"),
    ("09", "Prepare and review financial statements", "Controller"),
    ("10", "Document approvals and archive support", "Controller"),
]


def new_checklist(period):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", period) or period.startswith("0000"):
        raise ValueError("Period must use YYYY-MM format (e.g. 2026-12).")
    return [dict(period=period, task_id=tid, task=task, owner=owner,
                 status="open", completed_on="") for tid, task, owner in DEFAULT_TASKS]


def validate_checklist(rows):
    seen = set()
    for row in rows:
        tid = row["task_id"].strip()
        if not tid or tid in seen or row["status"] not in ("open", "complete"):
            raise ValueError("Checklist contains blank or duplicate task IDs or invalid statuses.")
        seen.add(tid)


def change_status(rows, task_id, complete, today=None):
    validate_checklist(rows)
    if not any(r["task_id"] == task_id for r in rows):
        raise ValueError(f"Unknown task ID: {task_id}")
    output = [dict(r) for r in rows]
    for r in output:
        if r["task_id"] == task_id:
            if complete and r["status"] != "complete":
                r["status"], r["completed_on"] = "complete", (today or date.today()).isoformat()
            elif not complete:
                r["status"], r["completed_on"] = "open", ""
    return output


def progress(rows):
    validate_checklist(rows)
    return sum(r["status"] == "complete" for r in rows), len(rows)
