# 0018 – Work directly on main

- **Status:** accepted
- **Date:** 2026-12-26

## Context
0014 assumed a pull request per session. After the first merge the owner said that work continues on `main` from now on.

## Decision
Commit and push directly to `main`, only with a green `npm run check`. This overrides a branch name the session environment assigns. Every push publishes the game (0017).

## Rationale
One owner, one line of work; changes are playable within a minute.

## Alternatives
- Pull request per session (0014): an extra step for the owner.
