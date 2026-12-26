# 0020 – The game lives at the root address

- **Status:** accepted
- **Date:** 2026-12-26

## Context
The owner wants the game at `/mergegame/` instead of `/mergegame/app/`. Pages publishes the repository root (0019). The game may already be installed from `/app/`.

## Decision
`index.html`, `manifest.webmanifest` and `sw.js` sit in the repository root; code and pictures stay in `app/`, reached through `<base href="app/">`. Still no deploy job, `.nojekyll` stays. `app/index.html` and `app/sw.js` forward the former address, also offline, and must not be removed. The manifest `id` stays `./`, so browsers see the same app. Saves belong to the origin and are not affected.

## Rationale
Short address without a changed Pages setting; only three published files in the root.

## Alternatives
- Move all of `app/` to the root: mixes the game with docs, art and tests.
- Deploy job for `app/`: needs the owner to change the Pages source.
