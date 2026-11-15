#!/usr/bin/env python3
"""Compile StageCue lighting shows into DMX timelines."""
import argparse
import csv
import json
import sys
from pathlib import Path
from lux_engine import LuxError, parse_show
from lux_timeline import compile_show

def emit_summary(path, show, plan, stream):
    print(f"StageCue: {path.name} | fixtures: {len(show['fixtures'])} | cues: {len(plan['cues'])} | beats: {plan['total_beats']}", file=stream)
    for cue in plan["cues"]:
        print(f"  {cue['name']}: beats {cue['start_beat']}-{cue['end_beat']} ({cue['beats']})", file=stream)
    for fixture in show["fixtures"]:
        print(f"  fixture {fixture['name']} -> DMX {fixture['channel']} (start {fixture['initial']}%)", file=stream)
    for warning in plan["warnings"]:
        print(f"warning: {warning}", file=stream)
    if not plan["warnings"]:
        print("warnings: none", file=stream)

def emit_frames(plan, stream):
    payload = {"total_beats": plan["total_beats"], "channels": plan["channels"], "cues": plan["cues"]}
    json.dump(payload, stream, indent=2)
    stream.write("\n")

def emit_csv(plan, stream):
    channels = sorted(plan["channels"], key=int)
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["beat"] + [f"ch{channel}" for channel in channels])
    for index in range(plan["total_beats"]):
        writer.writerow([index + 1] + [plan["channels"][channel][index] for channel in channels])

def main(argv=None):
    parser = argparse.ArgumentParser(description="Compile StageCue lighting shows into DMX timelines.")
    parser.add_argument("show", help="path to .lux show file")
    parser.add_argument("--format", choices=("summary", "frames", "csv"), default="summary")
    parser.add_argument("--strict", action="store_true", help="exit 1 when warnings are present")
    args = parser.parse_args(argv)
    try:
        path = Path(args.show)
        show = parse_show(path.read_text(encoding="utf-8"))
        plan = compile_show(show)
    except (LuxError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.format == "summary":
        emit_summary(path, show, plan, sys.stdout)
    elif args.format == "frames":
        emit_frames(plan, sys.stdout)
    else:
        emit_csv(plan, sys.stdout)
    if args.strict and plan["warnings"]:
        print("strict mode: warnings promoted to failure", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
