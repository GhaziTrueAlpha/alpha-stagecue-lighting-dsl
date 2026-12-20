# lux_timeline.py -- compile StageCue shows into per-beat DMX frames.
from __future__ import annotations

def dmx_value(level):
    clamped = max(0.0, min(100.0, float(level)))
    return int(clamped * 255 / 100 + 0.5)

def expand_cue(cue, fixture_names):
    explicit = {op["target"] for op in cue["ops"] if op["target"] != "all"}
    expanded = []
    for op in cue["ops"]:
        if op["target"] == "all":
            for name in fixture_names:
                if name not in explicit:
                    expanded.append({"target": name, "level": op["level"], "over": op["over"]})
        else:
            expanded.append({"target": op["target"], "level": op["level"], "over": op["over"]})
    return expanded

def compile_show(show):
    fixtures = show["fixtures"]
    cues = show["cues"]
    names = [fixture["name"] for fixture in fixtures]
    current = {fixture["name"]: float(fixture["initial"]) for fixture in fixtures}
    channels = {str(fixture["channel"]): [] for fixture in fixtures}
    warnings = []
    cue_spans = []
    used = set()
    total_beats = 0

    for cue in cues:
        ops = expand_cue(cue, names)
        targets = {op["target"]: op for op in ops}
        for op in ops:
            used.add(op["target"])
        if not ops:
            warnings.append(f"cue {cue['name']!r} changes no channels")
        start = {name: current[name] for name in names}
        start_beat = total_beats + 1
        for beat in range(1, cue["beats"] + 1):
            for name in names:
                op = targets.get(name)
                if op is None:
                    continue
                origin = start[name]
                target = float(op["level"])
                if beat >= op["over"]:
                    current[name] = target
                else:
                    current[name] = origin + (target - origin) * (beat / op["over"])
            for fixture in fixtures:
                channels[str(fixture["channel"])].append(dmx_value(current[fixture["name"]]))
            total_beats += 1
        cue_spans.append({"name": cue["name"], "beats": cue["beats"], "start_beat": start_beat, "end_beat": total_beats})
        if ops and all(float(op["level"]) == start[op["target"]] for op in ops):
            warnings.append(f"cue {cue['name']!r} leaves all targeted levels unchanged")

    for name in names:
        if name not in used:
            warnings.append(f"fixture {name!r} is never targeted")
    lit = [name for name in names if dmx_value(current[name]) > 0]
    if lit:
        warnings.append("non-blackout ending: " + ", ".join(lit))
    return {
        "fixtures": fixtures,
        "cues": cue_spans,
        "total_beats": total_beats,
        "channels": channels,
        "warnings": warnings,
        "final_percent": {name: current[name] for name in names},
    }
