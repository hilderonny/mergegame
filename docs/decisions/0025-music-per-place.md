# 0025 – Every place has its own music

- **Status:** accepted
- **Date:** 2026-12-26

## Context
Areas 1 and 2 shared one waltz, only slower and transposed. The owner wants different music in every scene, fitting the place.

## Decision
`TUNES` in `app/js/music.js` holds one original piece per area; no piece is another one transposed (tested). Assumption, open to change after listening:
- Valley station: brisk 4/4 march in G, zither and bells, ticking machinery.
- Stone pine hut: slow 3/4 song in F, accordion and dulcimer, crackling stove.
- Observatory: floating 4/4 in E, glass sounds over soft chords.

The music follows the area shown and fades over when it changes. Rounds without melody keep it unobtrusive.

## Rationale
Metre, key, tempo and instruments all differ, so each place is recognised by ear. Synthesis stays: no audio files, works offline.

## Alternatives
- Recorded music files: larger download, licences.
