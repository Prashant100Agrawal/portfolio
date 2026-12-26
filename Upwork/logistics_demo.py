"""Synthetic shipment exception monitor; no API or external data."""
from dataclasses import dataclass
from datetime import datetime, timezone
from collections import Counter

AS_OF = datetime(2026, 1, 15, 12, tzinfo=timezone.utc)

def utc(value: str | None) -> datetime | None:
    """Read timezone-aware ISO timestamps; None represents missing data."""
    if value is None:
        return None
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise ValueError("timestamps must include a timezone")
    return result.astimezone(timezone.utc)

@dataclass(frozen=True)
class Shipment:
    shipment_id: str
    lane: str
    promised_at: datetime
    eta: datetime | None = None
    delivered_at: datetime | None = None

def classify(shipment: Shipment, as_of: datetime) -> str:
    """Classify a snapshot, giving actual delivery precedence over estimates."""
    if as_of.tzinfo is None or shipment.promised_at.tzinfo is None:
        raise ValueError("timezone-aware timestamps required")
    for timestamp in (shipment.eta, shipment.delivered_at):
        if timestamp is not None and timestamp.tzinfo is None:
            raise ValueError("timezone-aware timestamps required")
    if shipment.delivered_at is not None and shipment.delivered_at <= as_of:
        return "DELIVERED_LATE" if shipment.delivered_at > shipment.promised_at else "DELIVERED_ON_TIME"
    if as_of > shipment.promised_at:
        return "OVERDUE"
    if shipment.eta is None:
        return "ETA_MISSING"
    if shipment.eta > shipment.promised_at:
        return "ETA_AT_RISK"
    return "ON_TRACK"

ACTION = {
    "OVERDUE": ("HIGH", "Escalate to carrier and obtain updated delivery estimate."),
    "DELIVERED_LATE": ("REVIEW", "Record the SLA breach and review its cause."),
    "ETA_AT_RISK": ("MEDIUM", "Contact the carrier before the promised deadline."),
    "ETA_MISSING": ("REVIEW", "Obtain and validate an ETA."),
    "DELIVERED_ON_TIME": ("NONE", "No action."),
    "ON_TRACK": ("NONE", "Continue monitoring."),
}
EXCEPTIONS = frozenset({"OVERDUE", "DELIVERED_LATE", "ETA_AT_RISK", "ETA_MISSING"})

def sample_shipments() -> list[Shipment]:
    """Fictitious shipment IDs, lanes and timestamps for a repeatable demo."""
    rows = [
        ("SHP-001","North","2026-01-15T09:00+00:00",None,"2026-01-15T08:30+00:00"),
        ("SHP-002","West","2026-01-15T10:00+00:00",None,"2026-01-15T10:00+00:00"),
        ("SHP-003","South","2026-01-15T11:30+00:00",None,"2026-01-15T11:10+00:00"),
        ("SHP-004","East","2026-01-15T08:30+00:00",None,"2026-01-15T10:15+00:00"),
        ("SHP-005","North","2026-01-15T09:00+00:00",None,"2026-01-15T11:30+00:00"),
        ("SHP-006","West","2026-01-15T10:00+00:00","2026-01-15T14:00+00:00",None),
        ("SHP-007","East","2026-01-15T11:00+00:00",None,None),
        ("SHP-008","North","2026-01-15T15:00+00:00","2026-01-15T17:00+00:00",None),
        ("SHP-009","South","2026-01-15T16:00+00:00","2026-01-15T18:30+00:00",None),
        ("SHP-010","West","2026-01-16T09:00+00:00",None,None),
        ("SHP-011","East","2026-01-15T19:00+00:00","2026-01-15T18:00+00:00",None),
        ("SHP-012","South","2026-01-16T10:00+00:00","2026-01-16T09:00+00:00",None),
    ]
    return [Shipment(sid,lane,utc(promise),utc(eta),utc(delivered)) for sid,lane,promise,eta,delivered in rows]

def report(shipments: list[Shipment], as_of: datetime = AS_OF) -> dict:
    """Return deterministic exception rows and status metrics."""
    counts = Counter()
    queue = []
    for shipment in shipments:
        status = classify(shipment, as_of)
        counts[status] += 1
        if status in EXCEPTIONS:
            priority, action = ACTION[status]
            queue.append({"id": shipment.shipment_id, "lane": shipment.lane,
                          "status": status, "priority": priority, "action": action})
    rank = {"HIGH": 0, "MEDIUM": 1, "REVIEW": 2}
    queue.sort(key=lambda row: (rank[row["priority"]], row["id"]))
    return {"shipment_count": len(shipments), "exception_count": len(queue),
            "counts": dict(counts), "queue": queue}

def main() -> None:
    result = report(sample_shipments())
    print(f"Snapshot: {AS_OF.isoformat()} (synthetic data)")
    print(f"Shipments: {result['shipment_count']} | Exceptions: {result['exception_count']}")
    for status, count in sorted(result["counts"].items()):
        print(f"{status:<20} {count}")
    print("\nPrioritized queue:")
    for row in result["queue"]:
        print(f"{row['id']} | {row['priority']:<6} | {row['status']:<16} | {row['action']}")

if __name__ == "__main__":
    main()
