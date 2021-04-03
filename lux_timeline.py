# lux_timeline.py -- compile StageCue shows into per-beat DMX frames.
from __future__ import annotations

def dmx_value(level):
    clamped = max(0.0, min(100.0, float(level)))
    return int(clamped * 255 / 100 + 0.5)

def compile_show(show):
    fixtures = show["fixtures"]
    cues = show["cues"]
    names = [fixture["name"] for fixture in fixtures]
    current = {fixture["name"]: float(fixture["initial"]) for fixture in fixtures}
    channels = {str(fixture["channel"]): [] for fixture in fixtures}
    cue_spans = []
    total_beats = 0

    for cue in cues:
        targets = {}
        for op in cue["ops"]:
            if op["target"] == "all":
                for name in names:
                    targets[name] = op
            else:
                targets[op["target"]] = op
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
    return {
        "fixtures": fixtures,
        "cues": cue_spans,
        "total_beats": total_beats,
        "channels": channels,
        "warnings": [],
        "final_percent": {name: current[name] for name in names},
    }
