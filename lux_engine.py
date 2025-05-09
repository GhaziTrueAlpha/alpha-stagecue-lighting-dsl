# lux_engine.py -- parser and validator for StageCue lighting show files.
from __future__ import annotations
import math
import re

class LuxError(ValueError):
    pass

FIXTURE_RE = re.compile(r"^fixture\s+([A-Za-z_][A-Za-z0-9_]*)\s+dmx\s+(\d+)\s+@\s+(\d+(?:\.\d+)?)$")
CUE_RE = re.compile(r"^cue\s+([A-Za-z_][A-Za-z0-9_]*)\s+(\d+)\s+beats\s*:$")
OP_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*|all)\s+(\d+(?:\.\d+)?)\s+over\s+(\d+)$")

def _level(raw, line_no, label):
    value = float(raw)
    if not math.isfinite(value):
        raise LuxError(f"line {line_no}: {label} must be finite")
    if not 0 <= value <= 100:
        raise LuxError(f"line {line_no}: {label} must be between 0 and 100")
    return int(value) if value.is_integer() else value

def parse_show(text):
    if not isinstance(text, str):
        raise LuxError("show source must be text")
    fixtures = {}
    cues = []
    cue_names = set()
    current = None
    seen_cue = False
    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        match = FIXTURE_RE.match(line)
        if match:
            if seen_cue:
                raise LuxError(f"line {line_no}: fixtures must be declared before cues")
            name, channel_raw, initial_raw = match.groups()
            channel = int(channel_raw)
            if name == "all":
                raise LuxError(f"line {line_no}: fixture name 'all' is reserved")
            if name in fixtures:
                raise LuxError(f"line {line_no}: duplicate fixture {name!r}")
            if not 1 <= channel <= 512:
                raise LuxError(f"line {line_no}: DMX channel must be 1..512")
            if any(item["channel"] == channel for item in fixtures.values()):
                raise LuxError(f"line {line_no}: DMX channel {channel} already assigned")
            fixtures[name] = {"name": name, "channel": channel, "initial": _level(initial_raw, line_no, "fixture level")}
            continue
        match = CUE_RE.match(line)
        if match:
            seen_cue = True
            name, beats_raw = match.groups()
            beats = int(beats_raw)
            if name in cue_names:
                raise LuxError(f"line {line_no}: duplicate cue {name!r}")
            if beats < 1:
                raise LuxError(f"line {line_no}: cue length must be at least 1 beat")
            cue_names.add(name)
            current = {"name": name, "beats": beats, "ops": [], "line": line_no}
            cues.append(current)
            continue
        match = OP_RE.match(line)
        if match:
            if current is None:
                raise LuxError(f"line {line_no}: cue operation outside a cue")
            target, level_raw, over_raw = match.groups()
            level = _level(level_raw, line_no, "cue level")
            over = int(over_raw)
            if over < 1:
                raise LuxError(f"line {line_no}: fade beats must be at least 1")
            if over > current["beats"]:
                raise LuxError(f"line {line_no}: fade of {over} beats exceeds cue {current['name']!r} length {current['beats']}")
            if target != "all" and target not in fixtures:
                raise LuxError(f"line {line_no}: unknown fixture or target {target!r}")
            if any(op["target"] == target for op in current["ops"]):
                raise LuxError(f"line {line_no}: target {target!r} already used in cue {current['name']!r}")
            current["ops"].append({"target": target, "level": level, "over": over, "line": line_no})
            continue
        raise LuxError(f"line {line_no}: cannot parse {line!r}")
    if not fixtures:
        raise LuxError("show must declare at least one fixture")
    if not cues:
        raise LuxError("show must define at least one cue")
    for cue in cues:
        if not cue["ops"]:
            raise LuxError(f"cue {cue['name']!r} has no operations")
    return {"fixtures": list(fixtures.values()), "cues": cues}
