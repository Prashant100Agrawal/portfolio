"""Synthetic manufacturing production, quality, and downtime KPI demo."""
import csv
import json
import sys
from dataclasses import dataclass, asdict
from collections import defaultdict
from pathlib import Path

@dataclass(frozen=True)
class Shift:
    line: str
    units: int
    rejected: int
    planned_minutes: int
    downtime_minutes: int
    cause: str

    def __post_init__(self):
        if not self.line or not self.cause:
            raise ValueError("line and downtime cause are required")
        if not (0 <= self.rejected <= self.units):
            raise ValueError("rejects must be between zero and total units")
        if not (0 <= self.downtime_minutes <= self.planned_minutes):
            raise ValueError("downtime must be between zero and planned minutes")

# Fictional shift-level records; no real customer or plant data.
SAMPLE = [
    Shift("Line A", 840, 18, 480, 40, "Changeover"),
    Shift("Line A", 920, 20, 480, 25, "Maintenance"),
    Shift("Line B", 720, 36, 480, 65, "Equipment fault"),
    Shift("Line B", 800, 24, 480, 45, "Equipment fault"),
    Shift("Line C", 960, 12, 480, 20, "Changeover"),
    Shift("Line C", 900, 10, 480, 15, "Material wait"),
]

def pct(numerator, denominator):
    return round(100 * numerator / denominator, 2) if denominator else None

def metrics(shifts):
    rows = list(shifts)
    units = sum(s.units for s in rows)
    rejects = sum(s.rejected for s in rows)
    planned = sum(s.planned_minutes for s in rows)
    downtime = sum(s.downtime_minutes for s in rows)
    return dict(total_units=units, good_units=units-rejects, rejected_units=rejects,
                defect_rate_pct=pct(rejects, units), first_pass_yield_pct=pct(units-rejects, units),
                planned_minutes=planned, downtime_minutes=downtime,
                availability_pct=pct(planned-downtime, planned))

def analyze(shifts):
    shifts = list(shifts)
    if not shifts:
        raise ValueError("No shift records supplied")
    by_line, by_cause = defaultdict(list), defaultdict(int)
    for s in shifts:
        by_line[s.line].append(s)
        by_cause[s.cause] += s.downtime_minutes
    return {
        "overall": metrics(shifts),
        "lines": {line:metrics(rows) for line, rows in sorted(by_line.items())},
        "downtime_causes": dict(sorted(by_cause.items(), key=lambda x:(-x[1],x[0]))),
    }

def load_csv(filename):
    with Path(filename).open(newline="",encoding="utf-8") as f:
        return [Shift(row["line"], int(row["units"]), int(row["rejected"]),
                      int(row["planned_minutes"]), int(row["downtime_minutes"]),row["cause"])
                for row in csv.DictReader(f)]

def main():
    shifts = load_csv(sys.argv[1]) if len(sys.argv) > 1 else SAMPLE
    print(json.dumps(analyze(shifts), indent=2))

if __name__ == "__main__":
    main()
