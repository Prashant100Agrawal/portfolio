"""Smart meter fault triage from cumulative readings and heartbeat age."""
import json


def inspect_meter(samples, now, timeout=15):
    readings = {}
    for minute, watt_hours in samples:
        if minute > now or watt_hours < 0:
            raise ValueError("Invalid observation")
        if minute in readings and readings[minute] != watt_hours:
            raise ValueError("Conflicting reading")
        readings[minute] = watt_hours
    if not readings:
        return {"flags": ["no data"], "usage_wh": None}
    times = sorted(readings)
    flags = []
    if now - times[-1] > timeout:
        flags.append("stale heartbeat")
    usage = 0 if len(times) > 1 else None
    for a, b in zip(times, times[1:]):
        delta = readings[b] - readings[a]
        if delta < 0:
            flags.append("possible reset")
            usage = None
            break
        usage += delta
    return {"flags": flags, "usage_wh": usage}


if __name__ == "__main__":
    meters = {"M1": [(12,300), (5,200), (12,300)], "M2": [(1,400), (2,12)], "M3": []}
    result = {k: inspect_meter(v, 25) for k, v in meters.items()}
    assert result["M1"]["usage_wh"] == 100
    assert result["M2"] == {"flags": ["stale heartbeat", "possible reset"], "usage_wh": None}
    assert result["M3"]["flags"] == ["no data"]
    print(json.dumps(result, indent=2))

