# 0022 – Upright tablet is the main format

- **Status:** accepted
- **Date:** 2026-12-26

## Context
The owner wants the game built for an iPad held upright (3:4).

## Decision
Scenes are rendered at 1536 × 2048. All interface sizes are in `rem`; on tablets the root size grows with the height, and info bar and tools share a row so that the board gets the space. Phones keep their stacked layout and show the middle part of a scene (assumption).

## Rationale
One stylesheet and one set of pictures for both; the game was already installable on phones.

## Alternatives
- Tablet only: saves little and shuts phones out.
- CSS `zoom`: measured sizes differ between browsers.
