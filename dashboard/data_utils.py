"""Data loading, validation, integration and filtering for the EduPro dashboard."""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

import pandas as pd

AGE_GROUP_ORDER = ["Under 18", "18–25", "26–35", "36–45", "46+"]

REQUIRED_COLUMNS = {
    "Users": {"UserID", "Age", "Gender"},
    "Teachers": {"TeacherID", "Expertise", "YearsOfExperience", "TeacherRating"},
    "Courses": {"CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel", "CoursePrice", "CourseDuration", "CourseRating"},
    "Transactions": {"TransactionID", "UserID", "CourseID", "TeacherID", "TransactionDate", "Amount", "PaymentMethod"},
}


def _excel_source(source: Any):
    """Make uploaded Streamlit files re-readable by pandas."""
    if hasattr(source, "getvalue"):
        return BytesIO(source.getvalue())
    if isinstance(source, (bytes, bytearray)):
        return BytesIO(source)
    return source


def add_age_group(users: pd.DataFrame) -> pd.DataFrame:
    users = users.copy()
    users["Age"] = pd.to_numeric(users["Age"], errors="coerce")
    users["AgeGroup"] = pd.cut(
        users["Age"],
        bins=[0, 17, 25, 35, 45, float("inf")],
        labels=AGE_GROUP_ORDER,
        include_lowest=True,
        right=True,
    )
    users["AgeGroup"] = users["AgeGroup"].astype("string").fillna("Unknown")
    return users


def load_edupro_data(source: Any) -> tuple[dict[str, pd.DataFrame], pd.DataFrame, dict[str, Any]]:
    """Load workbook sheets, validate relations, and create one row per transaction."""
    source = _excel_source(source)
    sheets = {
        name: pd.read_excel(source, sheet_name=name, engine="openpyxl")
        for name in ["Users", "Teachers", "Courses", "Transactions"]
    }

    for sheet_name, required in REQUIRED_COLUMNS.items():
        actual = set(sheets[sheet_name].columns)
        missing = sorted(required - actual)
        if missing:
            raise ValueError(f"{sheet_name} sheet is missing required columns: {', '.join(missing)}")

    users = add_age_group(sheets["Users"])
    teachers = sheets["Teachers"].copy()
    courses = sheets["Courses"].copy()
    transactions = sheets["Transactions"].copy()

    # Normalize join keys without changing the source workbook.
    for frame, columns in [
        (users, ["UserID"]),
        (teachers, ["TeacherID"]),
        (courses, ["CourseID"]),
        (transactions, ["TransactionID", "UserID", "CourseID", "TeacherID"]),
    ]:
        for col in columns:
            frame[col] = frame[col].astype("string").str.strip()

    transactions["TransactionDate"] = pd.to_datetime(transactions["TransactionDate"], errors="coerce")
    transactions["Amount"] = pd.to_numeric(transactions["Amount"], errors="coerce")

    users_for_join = users[["UserID", "Age", "AgeGroup", "Gender"]].copy()
    teachers_for_join = teachers[["TeacherID", "Expertise", "YearsOfExperience", "TeacherRating"]].copy()
    courses_for_join = courses[["CourseID", "CourseName", "CourseCategory", "CourseType", "CourseLevel", "CoursePrice", "CourseDuration", "CourseRating"]].copy()

    merged = transactions.merge(users_for_join, on="UserID", how="left", validate="many_to_one")
    merged = merged.merge(courses_for_join, on="CourseID", how="left", validate="many_to_one")
    merged = merged.merge(teachers_for_join, on="TeacherID", how="left", validate="many_to_one")

    # Referential integrity and duplicate-key checks.
    user_ids = set(users["UserID"].dropna())
    course_ids = set(courses["CourseID"].dropna())
    teacher_ids = set(teachers["TeacherID"].dropna())
    tx_user_ids = set(transactions["UserID"].dropna())
    tx_course_ids = set(transactions["CourseID"].dropna())
    tx_teacher_ids = set(transactions["TeacherID"].dropna())

    duplicate_keys = {
        "Users.UserID": int(users["UserID"].duplicated().sum()),
        "Teachers.TeacherID": int(teachers["TeacherID"].duplicated().sum()),
        "Courses.CourseID": int(courses["CourseID"].duplicated().sum()),
        "Transactions.TransactionID": int(transactions["TransactionID"].duplicated().sum()),
    }
    unmatched = {
        "Transactions → Users": len(tx_user_ids - user_ids),
        "Transactions → Courses": len(tx_course_ids - course_ids),
        "Transactions → Teachers": len(tx_teacher_ids - teacher_ids),
    }
    nulls_by_sheet = {name: int(df.isna().sum().sum()) for name, df in sheets.items()}
    audit = {
        "sheet_rows": {name: int(len(df)) for name, df in sheets.items()},
        "sheet_columns": {name: int(len(df.columns)) for name, df in sheets.items()},
        "duplicate_keys": duplicate_keys,
        "unmatched_references": unmatched,
        "null_cells": nulls_by_sheet,
        "transaction_rows": int(len(transactions)),
        "integrated_rows": int(len(merged)),
        "row_count_preserved": bool(len(merged) == len(transactions)),
    }
    return {"Users": users, "Teachers": teachers, "Courses": courses, "Transactions": transactions}, merged, audit


def filter_transactions(
    data: pd.DataFrame,
    age_groups: list[str] | None = None,
    genders: list[str] | None = None,
    categories: list[str] | None = None,
    levels: list[str] | None = None,
) -> pd.DataFrame:
    """Apply dashboard selections to transaction-level integrated records."""
    filtered = data.copy()
    if age_groups is not None:
        filtered = filtered[filtered["AgeGroup"].isin(age_groups)]
    if genders is not None:
        filtered = filtered[filtered["Gender"].isin(genders)]
    if categories is not None:
        filtered = filtered[filtered["CourseCategory"].isin(categories)]
    if levels is not None:
        filtered = filtered[filtered["CourseLevel"].isin(levels)]
    return filtered


def get_dashboard_metrics(data: pd.DataFrame) -> dict[str, Any]:
    learner_count = int(data["UserID"].nunique())
    enrollments = int(len(data))
    return {
        "enrollments": enrollments,
        "learners": learner_count,
        "courses": int(data["CourseID"].nunique()),
        "avg_enrollments": (enrollments / learner_count) if learner_count else 0.0,
        "recorded_amount": float(data["Amount"].fillna(0).sum()),
        "paid_enrollments": int((data["Amount"].fillna(0) > 0).sum()),
    }
