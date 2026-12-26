# 0016 – Balancing targets

- **Status:** assumption
- **Date:** 2026-12-26

## Context
The bot in `tests/engine.test.mjs` plays the whole story.

## Decision
About 1100 generator taps for the story, one energy per 90 seconds, at most 100 by regeneration.

## Rationale
Several days of short sessions, no waiting in the first area.

## Alternatives
- Slower energy as in commercial games: pointless without purchases.
