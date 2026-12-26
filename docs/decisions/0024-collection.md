# 0024 – Collection with a look per place

- **Status:** accepted
- **Date:** 2026-12-26

## Context
The owner wants an overview of all items, grey silhouettes for what is missing and gems for complete chains. From three mockups the ticket booklet was chosen for the valley station, with the idea to match the look to each place.

## Decision
One structure (`albumCard`), one stylesheet block per look, `ALBUM_LOOK` maps area to look: tickets for area 1, shelf for area 2, constellations for area 3. Gems are claimed at any time and once per chain: 15, 10 or 5 by group (assumption). No badge or reminder on the button (0021).

## Rationale
A new place needs a stylesheet block and an entry in `ALBUM_LOOK`; only the constellations add positions and lines.

## Alternatives
- Ropeway lines: takes the most space.
