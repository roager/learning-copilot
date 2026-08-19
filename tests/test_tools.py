from datetime import date

import pytest

from src import tools
from src.tools import analyze_training_data

PINNED_TODAY = date(2026, 8, 19)


@pytest.fixture
def pin_today(monkeypatch):
    """Pin src.tools._today so date-dependent assertions stay deterministic."""

    def _pin(value: date) -> None:
        monkeypatch.setattr(tools, "_today", lambda: value)

    return _pin


def test_analyze_training_data_information_security(pin_today):
    pin_today(PINNED_TODAY)

    result = analyze_training_data("Information Security")

    assert result == {
        "course": "Information Security",
        "assigned": 40,
        "completed": 31,
        "pending": 9,
        "completion_rate": 77.5,
        "highest_pending_department": "Sales",
        "due_date": "2026-08-22",
        "days_until_due": 3,
    }


def test_analyze_training_data_unknown_course_raises():
    with pytest.raises(ValueError):
        analyze_training_data("Nonexistent Course")


def test_due_date_is_not_hardcoded_per_course(pin_today):
    pin_today(PINNED_TODAY)

    assert analyze_training_data("Code of Conduct")["due_date"] == "2026-09-05"
    assert analyze_training_data("Excel Advanced")["due_date"] == "2026-09-30"


def test_days_until_due_is_zero_on_the_due_date(pin_today):
    pin_today(date(2026, 8, 22))

    assert analyze_training_data("Information Security")["days_until_due"] == 0


def test_days_until_due_is_negative_when_overdue(pin_today):
    pin_today(date(2026, 9, 1))

    result = analyze_training_data("Information Security")

    assert result["days_until_due"] == -10
    assert result["pending"] == 9  # overdue with pending assignments


def test_days_until_due_signs_across_courses(pin_today):
    pin_today(date(2026, 9, 10))

    assert analyze_training_data("Information Security")["days_until_due"] == -19
    assert analyze_training_data("Code of Conduct")["days_until_due"] == -5
    assert analyze_training_data("Excel Advanced")["days_until_due"] == 20


def test_bom_is_stripped_so_first_column_is_readable():
    """utf-8-sig regression guard: the CSV carries a byte-order mark."""
    import csv

    with open(tools.DATA_PATH, newline="", encoding="utf-8-sig") as f:
        fieldnames = csv.DictReader(f).fieldnames

    assert fieldnames[0] == "employee_id"
    assert not fieldnames[0].startswith("﻿")


def test_today_seam_defaults_to_real_date():
    """_today() is unpatched here and must return the real current date."""
    assert tools._today() == date.today()
