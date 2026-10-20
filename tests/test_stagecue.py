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

    def test_monsoon_gig_reports_unused_fixture(self):
        plan = compile_show(parse_show((ROOT / "shows" / "monsoon_gig.lux").read_text(encoding="utf-8")))
        self.assertEqual(plan["warnings"], ["fixture 'spare_dmx' is never targeted"])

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

if __name__ == "__main__":
    unittest.main()
