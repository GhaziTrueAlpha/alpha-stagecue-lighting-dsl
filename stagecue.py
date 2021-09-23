#!/usr/bin/env python3
"""Compile StageCue lighting shows into DMX timelines."""
import argparse
import sys
from pathlib import Path
from lux_engine import LuxError, parse_show
from lux_timeline import compile_show

def main(argv=None):
    parser = argparse.ArgumentParser(description="Compile StageCue lighting shows into DMX timelines.")
    parser.add_argument("show", help="path to .lux show file")
    args = parser.parse_args(argv)
    try:
        path = Path(args.show)
        show = parse_show(path.read_text(encoding="utf-8"))
        plan = compile_show(show)
    except (LuxError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"StageCue: {path.name} | fixtures: {len(show['fixtures'])} | cues: {len(plan['cues'])} | beats: {plan['total_beats']}")
    for cue in plan["cues"]:
        print(f"  {cue['name']}: beats {cue['start_beat']}-{cue['end_beat']} ({cue['beats']})")
    for fixture in show["fixtures"]:
        print(f"  fixture {fixture['name']} -> DMX {fixture['channel']} (start {fixture['initial']}%)")
    for warning in plan["warnings"]:
        print(f"warning: {warning}")
    if not plan["warnings"]:
        print("warnings: none")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
