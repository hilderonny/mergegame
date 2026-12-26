# CLAUDE.md – Gondel Sieben

## Goal
Original merge-2 game, an offline PWA for upright tablets and phones. Only genre mechanics are shared with Merge Mansion; names, story, art and texts are our own.
Product spec (German, authoritative): `docs/spec.md`.

**Start every session by reading `docs/status.md`.** Read other docs only when needed (doc map).

## Commands
```
npm run check    # everything that must be green before a commit
npm start        # http://localhost:8080
npm run build    # refresh sw.js after changes in app/
```

## Roles
- The owner decides goals, scope and everything users see; Claude proposes and implements.
- Accepted decisions in `docs/decisions/` are binding while implementing.
- Missing detail: make the smallest sensible assumption, record it as `assumption` (`docs/decisions/README.md`), continue. Ask only if a wrong guess is costly to undo.

## Workflow
1. **Plan** with the owner: `/plan-milestone` writes `plans/Mx-<name>.md`.
2. **Implement**: `/implement-plan` without follow-up questions.
3. **Close** every session: `/close-session` updates status and docs in the code's commit.
4. **Lessons learned** (`LL`, always last): process insights go to `docs/lessons-learned.md` as they come up.

One session per milestone (0007).
Push directly to `main`; every push publishes the game (0018, 0020).

## Rules
- Every fact lives in exactly one place (schema, data layer, config); everything else references it.
- Domain logic is pure (no UI, no clock, no randomness unless injected) and tested without a browser.
- A rule that can be checked by a test or hook is enforced there, not only written here.
- Language: everything Claude reads (this file, `docs/`, `plans/`, skills, code, commits) is English; UI, `README.md` and `docs/spec.md` are German. Terms: `docs/glossary.md`.
- URLs in `app/` are relative; no build step or dependencies (0012).
- Do not build: retention hooks (0021), purchases, ads, accounts, server, tracking, anything copied from other games.

## Changing instructions or the process
Before editing this file, `docs/meta/`, `plans/README.md` or `.claude/`: read `docs/meta/authoring.md` and use `/change-process`.

## Doc map
| Question | File |
|---|---|
| What is done, what is next | `docs/status.md` |
| What was decided and assumed | `docs/decisions/README.md` (index, then one file) |
| How the code is organised | `docs/architecture/README.md` (index, then one topic file) |
| German term ↔ identifier | `docs/glossary.md` |
| How a plan must look | `plans/README.md` |
| How instructions are written, size limits | `docs/meta/authoring.md`, `docs/meta/limits.json` |
| Finished detail (never required reading) | `docs/archive.md` |
