import csv
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lux_engine import LuxError, parse_show
from lux_timeline import compile_show

class StageCueCompilerTests(unittest.TestCase):
    def test_duet_show_compiles_to_sixteen_beats(self):
        show = parse_show((ROOT / "shows" / "duet.lux").read_text(encoding="utf-8"))
        plan = compile_show(show)
        self.assertEqual([fixture["name"] for fixture in show["fixtures"]], ["wash_left", "wash_right", "spot_center"])
        self.assertEqual([cue["name"] for cue in plan["cues"]], ["house_open", "sunset", "blackout"])
        self.assertEqual(plan["total_beats"], 16)
        self.assertEqual(sorted(plan["channels"]), ["1", "2", "3"])
        self.assertTrue(all(len(series) == 16 for series in plan["channels"].values()))
        self.assertEqual(plan["warnings"], [])

    def test_fades_hit_targets_and_blackout(self):
        plan = compile_show(parse_show((ROOT / "shows" / "duet.lux").read_text(encoding="utf-8")))
        self.assertEqual(plan["channels"]["1"][0], 22)
        self.assertEqual(plan["channels"]["1"][3], 89)
        self.assertEqual(plan["channels"]["3"][8], 230)
        self.assertEqual(plan["channels"]["1"][12], 19)
        self.assertEqual(plan["channels"]["1"][13], 0)
        self.assertEqual(plan["channels"]["1"][15], 0)

    def test_all_excludes_explicit_fixtures_in_same_cue(self):
        show = parse_show("\n".join([
            "fixture a dmx 1 @ 10",
            "fixture b dmx 2 @ 20",
            "cue mix 2 beats:",
            "  all 50 over 2",
            "  a 80 over 2",
        ]))
        plan = compile_show(show)
        self.assertEqual(plan["channels"]["1"], [115, 204])
        self.assertEqual(plan["channels"]["2"], [89, 128])
        self.assertEqual(plan["final_percent"], {"a": 80.0, "b": 50.0})

    def test_warning_rules_for_unused_noop_and_lit_ending(self):
        monsoon = compile_show(parse_show((ROOT / "shows" / "monsoon_gig.lux").read_text(encoding="utf-8")))
        self.assertEqual(monsoon["warnings"], [
            "fixture 'spare_dmx' is never targeted",
            "non-blackout ending: wash_a, wash_b, crowd_blind",
        ])
        show = parse_show("\n".join([
            "fixture a dmx 1 @ 40",
            "cue hold 2 beats:",
            "  a 40 over 1",
            "cue dim 2 beats:",
            "  a 20 over 2",
        ]))
        warnings = compile_show(show)["warnings"]
        self.assertIn("cue 'hold' leaves all targeted levels unchanged", warnings)
        self.assertIn("non-blackout ending: a", warnings)
        blackout = parse_show("\n".join([
            "fixture a dmx 1 @ 0",
            "cue up 1 beats:",
            "  a 50 over 1",
            "cue down 1 beats:",
            "  a 0 over 1",
        ]))
        self.assertEqual(compile_show(blackout)["warnings"], [])

    def test_strict_parser_rejects_structural_problems(self):
        cases = [
            ("duplicate channel", "fixture a dmx 1 @ 0\nfixture b dmx 1 @ 0\ncue c 1 beats:\n  a 10 over 1\n", "already assigned"),
            ("fixture after cue", "fixture a dmx 1 @ 0\ncue c 1 beats:\n  a 10 over 1\nfixture b dmx 2 @ 0\n", "before cues"),
            ("duplicate cue", "fixture a dmx 1 @ 0\ncue c 1 beats:\n  a 10 over 1\ncue c 1 beats:\n  a 20 over 1\n", "duplicate cue"),
            ("duplicate target", "fixture a dmx 1 @ 0\ncue c 2 beats:\n  a 10 over 1\n  a 20 over 2\n", "already used"),
            ("fade too long", "fixture a dmx 1 @ 0\ncue c 2 beats:\n  a 10 over 3\n", "exceeds cue"),
            ("reserved name", "fixture all dmx 1 @ 0\ncue c 1 beats:\n  all 10 over 1\n", "reserved"),
            ("empty cue", "fixture a dmx 1 @ 0\ncue c 2 beats:\ncue d 1 beats:\n  a 10 over 1\n", "no operations"),
        ]
        for label, source, pattern in cases:
            with self.subTest(label=label):
                with self.assertRaisesRegex(LuxError, pattern):
                    parse_show(source)

    def test_basic_parser_errors(self):
        with self.assertRaisesRegex(LuxError, "duplicate fixture"):
            parse_show("fixture a dmx 1 @ 0\nfixture a dmx 2 @ 0\ncue c 1 beats:\n  a 10 over 1\n")
        with self.assertRaisesRegex(LuxError, "unknown fixture"):
            parse_show("fixture a dmx 1 @ 0\ncue c 1 beats:\n  ghost 10 over 1\n")
        with self.assertRaisesRegex(LuxError, "between 0 and 100"):
            parse_show("fixture a dmx 1 @ 0\ncue c 1 beats:\n  a 120 over 1\n")
        with self.assertRaisesRegex(LuxError, "cannot parse"):
            parse_show("fixture a dmx 1 @ 0\nnonsense line\n")

class StageCueCliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "stagecue.py"), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_summary_export(self):
        result = self.run_cli("shows/duet.lux")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("StageCue: duet.lux | fixtures: 3 | cues: 3 | beats: 16", result.stdout)
        self.assertIn("warnings: none", result.stdout)

    def test_frames_and_csv_export(self):
        frames = self.run_cli("shows/duet.lux", "--format", "frames")
        self.assertEqual(frames.returncode, 0, frames.stderr)
        payload = json.loads(frames.stdout)
        self.assertEqual(payload["total_beats"], 16)
        self.assertEqual(len(payload["channels"]["1"]), 16)
        table = self.run_cli("shows/duet.lux", "--format", "csv")
        self.assertEqual(table.returncode, 0, table.stderr)
        rows = list(csv.reader(io.StringIO(table.stdout)))
        self.assertEqual(rows[0], ["beat", "ch1", "ch2", "ch3"])
        self.assertEqual(len(rows), 17)
        self.assertEqual(rows[1], ["1", "22", "22", "22"])

    def test_strict_mode_and_error_exit_codes(self):
        strict = self.run_cli("shows/monsoon_gig.lux", "--strict")
        self.assertEqual(strict.returncode, 1)
        self.assertIn("warning: fixture 'spare_dmx' is never targeted", strict.stdout)
        self.assertIn("warning: non-blackout ending: wash_a, wash_b, crowd_blind", strict.stdout)
        self.assertIn("strict mode: warnings promoted to failure", strict.stderr)
        missing = self.run_cli("shows/not_here.lux")
        self.assertEqual(missing.returncode, 2)
        self.assertIn("error:", missing.stderr)

if __name__ == "__main__":
    unittest.main()
