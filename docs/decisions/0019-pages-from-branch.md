# 0019 – Pages publishes from the branch

- **Status:** superseded by 0020
- **Date:** 2026-12-26

## Context
The owner set up GitHub Pages with the source "Deploy from a branch". The deploy job from 0017 ran next to it, and the branch build overwrote the game with the README.

## Decision
No deploy job. Pages publishes the repository root from `main`; `index.html` there forwards to the game in `app/`, `.nojekyll` switches the README site off. The address in 0017 keeps working, the game itself lives under `app/`.

## Rationale
Fits the setting as it is; only one publisher. The pre-commit hook keeps red states off `main`.

## Alternatives
- Source "GitHub Actions" with the deploy job: publishes only `app/`, needs the owner to change the setting.
