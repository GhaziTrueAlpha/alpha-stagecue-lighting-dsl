# StageCue Lighting DSL

> Community theaters and small venues need a repeatable way to turn a lighting plot into per-beat dimmer levels without manual spreadsheet math. StageCue is a compact lighting-show DSL whose compiler validates fixtures, expands all targets, interpolates fades and exports DMX frame timelines plus safety warnings.

**Stack:** Alpha (custom mini-language)

**Status:** v0.21.0 development checkpoint (2026-10-23)

## Recent checkpoints
- v0.16.0 (2025-04-11): review Harden StageCue parser validation for channels, cue order, duplicates and fade limits...
- v0.17.0 (2025-05-09): Harden StageCue parser validation for channels, cue order, duplicates and fade limits
- v0.18.0 (2026-09-20): Fix all-target expansion to exclude explicit fixtures and report unused rig fixtures
- v0.19.0 (2026-09-26): refine Add tests for all-target overrides, unused-fixture warnings and strict parser rules implementation...
- v0.20.0 (2026-10-20): Add tests for all-target overrides, unused-fixture warnings and strict parser rules
- v0.21.0 (2026-10-23): summarize Add strict warning exit mode and CLI contract tests for StageCue implementation notes in DEVLOG

## Next milestone
- v0.22.0: Add strict warning exit mode and CLI contract tests for StageCue
