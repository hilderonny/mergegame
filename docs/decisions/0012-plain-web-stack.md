# 0012 – Plain ES modules without build step

- **Status:** assumption
- **Date:** 2026-12-26

## Context
The game needs a board of 56 cells, some canvas effects and offline use.

## Decision
`app/` holds plain HTML, CSS and ES modules and is published as is. No runtime dependencies. `scripts/build-sw.mjs` only writes the service worker file list.

## Rationale
Nothing to install or update; every session can read and run it at once.

## Alternatives
- Phaser or PixiJS: more than a DOM board needs.
- Vite and TypeScript: a toolchain to maintain.
