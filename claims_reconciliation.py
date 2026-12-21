"""Compare synthetic medical and pharmacy migrations in integer minor units."""
from collections import Counter, defaultdict


def index(rows):
    result = defaultdict(Counter)
    for claim, line, kind, currency, amount in rows:
        result[claim, line][kind, currency, amount] += 1
    return result


def reconcile(source, target):
    left, right = index(source), index(target)
    for key in sorted(left.keys() | right.keys()):
        a, b = left[key], right[key]
        flags = []
        if not a:
            flags.append("unexpected")
        if not b:
            flags.append("missing")
        if sum(a.values()) > 1 or sum(b.values()) > 1:
            flags.append("duplicate key")
        if a and b and a != b:
            flags.append("line mismatch")
        if flags:
            yield key, flags


if __name__ == "__main__":
    source = [("M1",1,"medical","INR",5000), ("P2",1,"pharmacy","INR",3000)]
    target = [("M1",1,"medical","INR",4800), ("P2",1,"pharmacy","INR",3200)]
    # Both totals are 8000. A totals-only check would miss both errors.
    assert sum(r[-1] for r in source) == sum(r[-1] for r in target)
    errors = list(reconcile(source, target))
    assert len(errors) == 2 and not list(reconcile(source, source[::-1]))
    assert list(reconcile(source, source[:1]))[0][1] == ["missing"]
    assert "duplicate key" in list(reconcile(source, source + source[:1]))[0][1]
    print(errors)

