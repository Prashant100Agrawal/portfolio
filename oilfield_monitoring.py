"""Synthetic oilfield telemetry replay. No equipment control or operational limits."""
from collections import defaultdict


def episodes(events, demo_limit=80):
    # Batch replay by event minute. Each sensor produces one value per minute.
    readings = defaultdict(dict)
    for asset, minute, value in events:
        if minute in readings[asset] and readings[asset][minute] != value:
            raise ValueError("Conflicting measurement")
        readings[asset][minute] = value
    for asset, series in sorted(readings.items()):
        previous, streak, active = None, 0, False
        for minute, value in sorted(series.items()):
            if previous is not None and minute != previous + 1:
                streak = 0
                yield asset, minute, "gap"
            previous = minute
            if value > demo_limit:
                streak += 1
                if streak >= 2 and not active:
                    active = True
                    yield asset, minute, "open"
            else:
                streak = 0
                if active:
                    active = False
                    yield asset, minute, "recovered"


if __name__ == "__main__":
    rows = [("A",2,86), ("A",1,81), ("A",2,86), ("A",3,88), ("A",4,62),
            ("B",1,82), ("B",3,89)]
    result = list(episodes(rows))
    assert result == [("A",2,"open"), ("A",4,"recovered"), ("B",3,"gap")]
    assert not list(episodes([("A",1,99), ("A",2,50)]))
    print(result)

