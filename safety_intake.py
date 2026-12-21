"""Pharmacovigilance intake demo. Synthetic text only. Never makes clinical decisions."""
import json
import re


def extract(text):
    """Deterministic stand-in for structured model output. Preserve evidence offsets."""
    fields, issues = {}, []
    for match in re.finditer(r"(?m)^(case|product|event|date):[ \t]*([^\n]+)", text, re.I):
        key = match[1].lower()
        if key in fields:
            issues.append("multiple values for " + key)
        else:
            fields[key] = {"value": match[2].strip(), "span": match.span(2)}
    for key in ("case", "product", "event", "date"):
        if not fields.get(key, {}).get("value"):
            issues.append("missing " + key)
    return fields, issues


def intake(text, existing):
    fields, issues = extract(text)
    # Flag possible duplicates for a reviewer. Never merge on a text match alone.
    identity = tuple(fields.get(k, {}).get("value", "").casefold()
                     for k in ("case", "product", "date"))
    if all(identity) and identity in existing:
        issues.append("review possible duplicate of " + existing[identity])
    return {"state": "NEEDS_REVIEW", "evidence": fields, "issues": issues}


def decide(draft, reviewer, decision):
    if not reviewer.strip() or decision not in ("accept", "return"):
        raise ValueError("Named reviewer and explicit decision required")
    if draft["state"] != "NEEDS_REVIEW" or (decision == "accept" and draft["issues"]):
        raise ValueError("Resolve flags and resubmit before acceptance")
    return dict(draft, reviewer=reviewer, state=decision.upper())


if __name__ == "__main__":
    source = "Case: DEMO-1\nProduct: Example A\nEvent: Example observation\nDate: 2026-05-14"
    clean = intake(source, {})
    assert decide(clean, "demo-reviewer", "accept")["state"] == "ACCEPT"
    flagged = intake(source, {("demo-1", "example a", "2026-05-14"): "R-81"})
    assert flagged["issues"] and "missing date" in intake("Case: Demo", {})["issues"]
    try:
        decide(flagged, "demo-reviewer", "accept")
    except ValueError:
        pass
    else:
        raise AssertionError("An unresolved duplicate was accepted")
    print(json.dumps(flagged, indent=2))

