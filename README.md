# StageCue Lighting DSL

> Community theaters and small venues need a repeatable way to turn a lighting plot into per-beat dimmer levels without manual spreadsheet math. StageCue is a compact lighting-show DSL whose compiler validates fixtures, expands all targets, interpolates fades and exports DMX frame timelines plus safety warnings.

**Stack:** Alpha (custom mini-language)

**Status:** v0.19.0 development checkpoint (2026-09-26)

## Recent checkpoints
- v0.14.0 (2025-03-24): Add JSON frame and CSV channel exports to StageCue CLI
- v0.15.0 (2025-03-30): record Harden StageCue parser validation for channels, cue order, duplicates and fade limits...
- v0.16.0 (2025-04-11): review Harden StageCue parser validation for channels, cue order, duplicates and fade limits...
- v0.17.0 (2025-05-09): Harden StageCue parser validation for channels, cue order, duplicates and fade limits
- v0.18.0 (2026-09-20): Fix all-target expansion to exclude explicit fixtures and report unused rig fixtures
- v0.19.0 (2026-09-26): refine Add tests for all-target overrides, unused-fixture warnings and strict parser rules implementation...

## Next milestone
- v0.20.0: Add tests for all-target overrides, unused-fixture warnings and strict parser rules
