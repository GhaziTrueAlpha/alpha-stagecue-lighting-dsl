# StageCue Lighting DSL

Community theaters and small venues need a repeatable way to turn a lighting plot into per-beat dimmer levels without manual spreadsheet math. StageCue is a compact lighting-show DSL whose compiler validates fixtures, expands all targets, interpolates fades and exports DMX frame timelines plus safety warnings.

**Stack:** Alpha (custom mini-language)  
**Edition:** Public  
**Maintainer:** Alpha Insiders

## Features
- Human-readable fixture and cue DSL with linear per-beat fades
- all target expansion that preserves explicit per-fixture overrides
- Summary, JSON frame and CSV channel exports with strict warning mode
- Warnings for unused fixtures, no-op cues and non-blackout endings

## Quick start
```bash
Run python stagecue.py shows/duet.lux --format summary. Use --format frames for JSON DMX timelines or --format csv for a beat-by-channel table; add --strict to fail on warnings. Run python -m unittest discover -s tests -v for tests.
```

## Project layout
- `CHANGELOG.md`
- `LICENSE`
- `README.md`
- `VERSION`
- `docs/DEVLOG.md`
- `docs/language.md`
- `lux_engine.py`
- `lux_timeline.py`
- `shows/duet.lux`
- `shows/monsoon_gig.lux`
- `stagecue.py`
- `tests/test_stagecue.py`

## Versioning
This repository follows a versioned commit timeline: each commit in the history records a concrete milestone, starting from 0.1.0 up to v1.0.0. See `CHANGELOG.md` for the full release timeline.

## License
MIT © 2026 Alpha Insiders
