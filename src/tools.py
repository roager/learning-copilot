import csv
from collections import Counter
from datetime import date
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "training_assignments.csv"


def _today() -> date:
    """Current date, isolated so tests can pin it.

    Deliberately not a function parameter: a parameter would surface in the
    FastAPI request model and therefore in /openapi.json, which lets the agent
    supply its own date. Date arithmetic stays deterministic and local.
    """
    return date.today()


def analyze_training_data(course_name: str) -> dict:
    # utf-8-sig strips the file's byte-order mark so the first column parses
    # as 'employee_id' rather than '﻿employee_id'.
    with open(DATA_PATH, newline="", encoding="utf-8-sig") as f:
        rows = [
            row for row in csv.DictReader(f)
            if row["course_name"].strip().lower() == course_name.strip().lower()
        ]

    if not rows:
        raise ValueError(f"Course '{course_name}' not found")

    course = rows[0]["course_name"]
    assigned = len(rows)
    completed = sum(1 for row in rows if row["status"] == "Completed")
    pending = assigned - completed
    completion_rate = round(completed / assigned * 100, 2)

    pending_by_department = Counter(
        row["department_name"] for row in rows if row["status"] == "Pending"
    )
    highest_pending_department = (
        max(pending_by_department, key=pending_by_department.get)
        if pending_by_department
        else None
    )

    # Earliest due date across the course's rows; deterministic regardless of
    # row order. Signed: positive = days remaining, 0 = due today, negative =
    # overdue.
    due_date = min(row["due_date"] for row in rows)
    days_until_due = (date.fromisoformat(due_date) - _today()).days

    return {
        "course": course,
        "assigned": assigned,
        "completed": completed,
        "pending": pending,
        "completion_rate": completion_rate,
        "highest_pending_department": highest_pending_department,
        "due_date": due_date,
        "days_until_due": days_until_due,
    }
