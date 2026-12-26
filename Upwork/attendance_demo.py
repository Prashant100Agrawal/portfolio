"""A reproducible school attendance reporting demo; all IDs/data are fictional."""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from typing import Iterable


def generate_sample() -> list[dict[str, str]]:
    """Create 24 students x 5 days with deterministic absence patterns."""
    classes = {
        "Class A": ({}, {1}, {1}, {}, {2}),
        "Class B": ({1}, {1, 2}, {3}, {1, 2}, {4}),
        "Class C": ({}, {1}, {}, {2}, {}),
    }
    rows = []
    monday = date(2026, 12, 14)
    for class_name, absent_days in classes.items():
        prefix = class_name[-1]
        for i, absences in enumerate(absent_days):
            for student in range(1, 9):
                rows.append({
                    "date": (monday + timedelta(days=i)).isoformat(),
                    "class": class_name,
                    "student_id": f"{prefix}{student:02}",
                    "status": "Absent" if student in absences else "Present",
                })
    return rows


def analyse(rows: Iterable[dict[str, str]], review_threshold: int = 2) -> dict:
    """Aggregate class attendance and identify fictional IDs for follow-up."""
    if review_threshold < 1:
        raise ValueError("review_threshold must be at least 1")
    class_counts: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    missed: dict[tuple[str, str], int] = defaultdict(int)
    keys: set[tuple[str, str]] = set()
    students: set[tuple[str, str]] = set()
    present = total = 0
    for row in rows:
        day, class_name, student, status = (
            row["date"], row["class"], row["student_id"], row["status"]
        )
        date.fromisoformat(day)
        key = (day, student)
        if key in keys:
            raise ValueError(f"Duplicate attendance record: {key}")
        if status not in {"Present", "Absent"}:
            raise ValueError(f"Invalid attendance status: {status}")
        keys.add(key)
        students.add((class_name, student))
        total += 1
        class_counts[class_name][0] += 1
        if status == "Present":
            present += 1
            class_counts[class_name][1] += 1
        else:
            missed[class_name, student] += 1
    if not total:
        raise ValueError("No attendance records")
    class_summary = [
        dict(class_name=name, records=counts[0], present=counts[1],
             attendance_rate=round(100 * counts[1] / counts[0], 1))
        for name, counts in sorted(class_counts.items())
    ]
    follow_up = [
        dict(class_name=class_name, student_id=student_id, missed_days=missed_days)
        for (class_name, student_id), missed_days in
        sorted(missed.items(), key=lambda item: (-item[1], item[0]))
        if missed_days >= review_threshold
    ]
    return dict(records=total, students=len(students), present=present,
                absent=total-present, attendance_rate=round(100 * present / total, 1),
                classes=class_summary, review_threshold=review_threshold,
                follow_up=follow_up)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("demo_output"))
    parser.add_argument("--threshold", type=int, default=2)
    args = parser.parse_args()
    rows = generate_sample()
    report = analyse(rows, args.threshold)
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "attendance.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "class", "student_id", "status"])
        writer.writeheader()
        writer.writerows(rows)
    (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Synthetic attendance: {report['attendance_rate']:.1f}% | "
          f"{report['absent']} absences | {len(report['follow_up'])} IDs for manual review")
    for group in report["classes"]:
        print(f"{group['class_name']}: {group['attendance_rate']:.1f}% attendance")
    print(f"Reports saved in {args.output}")


if __name__ == "__main__":
    main()
