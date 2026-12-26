# Overview

| File | Role |
|---|---|
| `app/js/data.js` | all content and balancing: chains, generators, tasks, texts, start board |
| `app/js/engine.js` | rules, pure: `(state, …, now, rnd)` changes the state and returns events |
| `app/js/ui.js` | renders the state, turns touches into engine calls, plays events back |
| `app/js/scene.js` | draws an area and uncovers a patch; pin positions |
| `app/js/fx.js`, `app/js/audio.js` | particles; synthesised effects and the instruments of the music |
| `app/js/music.js` | the music as data, one piece per area (0025) |
| `app/js/main.js` | loading, saving, service worker |
| `app/js/pins.js`, `sw.js` | generated, never edit |
| `index.html`, `manifest.webmanifest` | the page and its manifest, in the root; `<base>` points to `app/` |
| `app/index.html`, `app/sw.js` | forward the former address `/app/` to the root (0020) |

## Rules of the code
- An action either returns `[{ t: 'no', why }]` and changes nothing, or a list of events. `ui.js` never changes the state itself, except `told` (last dialogue shown).
- Board cell: `{ id, uid, lock?: 'snow'|'ice', left?, ready?, globe? }`. `left` = charges, `ready`/`globe` = end time in ms. DOM elements are matched by `uid`.
- `state.task` counts finished story tasks; area and picture follow from it.
- Save: `localStorage` key `gondel-sieben`, checked by `load()`. Changing the shape means raising `VERSION` and adding a migration there.

## New content
- New item level or chain: `CHAINS` (plus generator and `UNLOCK`), then its sprite, see `art.md`.
- New area: `AREAS`, eight `TASKS`, a piece in `TUNES`, a scene in `art/scenes.py`.

## Tests
`npm test`: rules, a bot that finishes the story, completeness of `app/`. `BALANCE=1 node --test --test-reporter=tap tests/engine.test.mjs` prints generator taps per task.
