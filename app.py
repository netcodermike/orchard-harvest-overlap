from collections import defaultdict
from datetime import date


def ordinal(value):
    if not isinstance(value, str):
        raise ValueError("harvest dates must use YYYY-MM-DD")
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError("harvest dates must use YYYY-MM-DD")
    return day.toordinal()


def bins(data, field, minimum):
    value = data[field]
    if type(value) is not int or not minimum <= value <= 1_000_000:
        raise ValueError(f"{field} must be an integer from {minimum} through 1000000")
    return value


def analyze(payload):
    limit = bins(payload, "crew_capacity_bins_per_day", 0)
    blocks = payload["blocks"]
    if not isinstance(blocks, list) or len(blocks) > 500:
        raise ValueError("blocks must be a list of at most 500 harvest windows")
    events = defaultdict(list)
    names = set()
    for block in blocks:
        name = block["block"]
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 80:
            raise ValueError("block names must be nonempty labels of at most 80 characters")
        name = name.strip()
        if name in names:
            raise ValueError("block names must be unique")
        names.add(name)
        start, end = ordinal(block["start"]), ordinal(block["end"])
        if end < start:
            raise ValueError("a block must end on or after its first harvest day")
        load = bins(block, "bins_per_day", 1)
        events[start].append((name, load))
        events[end + 1].append((name, -load))

    boundaries = sorted(events)
    active = set()
    windows = []
    load = peak = days_over = 0
    for start, next_boundary in zip(boundaries, boundaries[1:]):
        for name, change in events[start]:
            load += change
            if change > 0:
                active.add(name)
            else:
                active.remove(name)
        peak = max(peak, load)
        if load > limit:
            duration = next_boundary - start
            days_over += duration
            windows.append({"start": date.fromordinal(start).isoformat(),
                            "end": date.fromordinal(next_boundary - 1).isoformat(),
                            "days": duration, "bins_per_day": load,
                            "excess_bins_per_day": load - limit, "blocks": sorted(active)})
    return {"crew_capacity_bins_per_day": limit, "peak_bins_per_day": peak,
            "total_excess_bins": sum(w["days"] * w["excess_bins_per_day"] for w in windows),
            "over_capacity_days": days_over, "overload_windows": windows}

if __name__ == "__main__":
    import json
    from pathlib import Path
    import sys
    try:
        path, = sys.argv[1:]
        result = analyze(json.loads(Path(path).read_text(encoding="utf-8-sig")))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        sys.exit(2)
