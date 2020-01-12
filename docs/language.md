# StageCue language

StageCue is a small lighting-show DSL for dimmer-only stages.

## File structure

Lines beginning with # are comments. A show declares fixtures first, then one or more cues.

    fixture wash_left dmx 1 @ 0
    cue house_open 4 beats:
      all 35 over 4

## Fixtures

    fixture <name> dmx <channel> @ <initial_percent>

Names use letters, digits and underscores and may not be all. DMX channels run from 1 to 512. Levels run from 0 to 100 percent.

## Cues

    cue <name> <beats> beats:
      <fixture or all> <level> over <fade_beats>

- Cue lengths and fade lengths are positive integers.
- A fade cannot be longer than its cue.
- A cue may list all at most once and each fixture at most once; all may be combined with explicit fixtures.
- all targets every fixture not explicitly listed in the same cue.
- Levels interpolate linearly per beat; after fade_beats beats the target is held.
- DMX values use half-up rounding of level * 255 / 100.

## Warnings

StageCue reports unused fixtures, cues that leave targeted levels unchanged, and shows that do not finish in blackout. Use --strict to turn warnings into exit status 1.

## CLI

    python stagecue.py shows/duet.lux
    python stagecue.py shows/duet.lux --format frames
    python stagecue.py shows/duet.lux --format csv --strict
