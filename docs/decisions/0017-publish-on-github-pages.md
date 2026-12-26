# 0017 – Publish on GitHub Pages

- **Status:** accepted
- **Date:** 2026-12-26

## Context
Installing the game and playing offline needs an HTTPS address. Decision 0008 asks the owner.

## Decision
Every green push to `main` publishes `app/` to https://hilderonny.github.io/mergegame/. The game is public there.

## Rationale
Free, no server to run, updates reach installed apps through the service worker.

## Alternatives
- Private preview only: cannot be installed, no offline play.
