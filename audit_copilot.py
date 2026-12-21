"""Evidence retrieval with access filtering and extractive citations. Local demo."""
import re
import json

# engagement, reference, effective start, exclusive end, text
CORPUS = [
    ("E1", "FIN-04-v2", "2024-01-01", "2026-01-01", "Finance approval above INR 90000."),
    ("E1", "FIN-04-v3", "2026-01-01", None, "Finance approval is required above INR 100000."),
    ("E1", "AP-72", "2026-05-16", None, "Purchase PO1842 received approval on 16 May."),
    ("E2", "FIN-99", "2025-01-01", None, "Finance approval threshold for another engagement."),
]


def tokens(value):
    return set(re.findall(r"[a-z0-9]+", value.lower())) - {"is", "the", "on", "for"}


def retrieve(question, scope, as_of, limit=2):
    # A deployed service must derive scope from the authenticated principal.
    if not scope:
        raise PermissionError("Missing engagement")
    candidates = []
    query = tokens(question)
    for tenant, ref, start, end, text in CORPUS:
        if tenant != scope or start > as_of or (end and as_of >= end):
            continue
        common = query & tokens(text)
        if len(common) >= 2:
            candidates.append((len(common), ref, text))
    return sorted(candidates, reverse=True)[:limit]


def answer(question, scope, as_of):
    hits = retrieve(question, scope, as_of)
    if not hits:
        return {"status": "insufficient evidence", "citations": []}
    return {"status": "extracts for review",
            "citations": [{"id": ref, "quote": text} for _, ref, text in hits]}


if __name__ == "__main__":
    q = "What finance approval is required?"
    result = answer(q, "E1", "2026-05-14")
    assert [r["id"] for r in result["citations"]] == ["FIN-04-v3"]
    assert retrieve(q, "E1", "2025-12-31")[0][1] == "FIN-04-v2"
    assert not answer("Insurance premium rules", "E1", "2026-05-14")["citations"]
    assert not retrieve("PO1842 approval", "E1", "2026-05-14")
    print(json.dumps(result, indent=2))

