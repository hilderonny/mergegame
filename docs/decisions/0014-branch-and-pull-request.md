# 0014 – Branch with pull request per session

- **Status:** superseded by 0018
- **Date:** 2026-12-26

## Context
Decision 0009 asks for this at the start; the session environment assigns a branch.

## Decision
Each session works on a branch and opens a pull request that the owner merges.

## Rationale
The owner sees changes before they reach `main`.

## Alternatives
- Direct push to `main`: less visible.
