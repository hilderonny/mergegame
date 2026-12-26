# Decisions

One file per decision: `NNNN-short-title.md` (four digits, no gaps, never renumbered). This index lists every file with its status; `tests/meta.test.mjs` checks both.

## Format
```markdown
# NNNN – <title>

- **Status:** accepted | assumption | superseded by NNNN
- **Date:** YYYY-MM-DD

## Context
## Decision
## Rationale
## Alternatives
```

- `accepted` = decided by the owner, binding.
- `assumption` = made by Claude while implementing; the owner may overturn it (then a new file replaces it).
- A changed decision gets a new file; the old one is kept with `Status: superseded by NNNN`. Never rewrite an accepted decision; add a `Note:` line pointing to the newer one.

## Index
| No. | Title | Status |
|---|---|---|
| [0001](0001-development-model-opus.md) | Development model is Claude Opus | accepted |
| [0002](0002-instruction-size-limits.md) | Size limits for instructions, enforced by test | accepted |
| [0003](0003-start-project-dialogue.md) | New projects start with `/start-project` in dialogue | accepted |
| [0004](0004-one-file-per-decision.md) | One file per decision with context and alternatives | accepted |
| [0005](0005-milestones-as-only-work-list.md) | Milestone table is the only work list | accepted |
| [0006](0006-lessons-learned-milestone.md) | Lessons learned is always the last milestone | accepted |
| [0007](0007-token-efficiency.md) | Token efficiency: quiet checks, one session per milestone, targeted subagents | accepted |
| [0008](0008-hosting-asked-at-start.md) | Hosting is asked at the start; Pages projects get a deploy job and a link | accepted |
| [0009](0009-branching-asked-at-start.md) | Branching is asked at the start | accepted |
| [0010](0010-mockups-for-ui-milestones.md) | UI milestones are planned with mockups stored in the repository | accepted |
| [0011](0011-claude-projects.md) | Claude projects: the repository is the source | accepted |
| [0012](0012-plain-web-stack.md) | Plain ES modules without build step | assumption |
| [0013](0013-rendered-3d-art.md) | Art is rendered from 3D models written in Python | accepted |
| [0014](0014-branch-and-pull-request.md) | Branch with pull request per session | superseded by 0018 |
| [0015](0015-theme-gondel-sieben.md) | Theme, story and economy of Gondel Sieben | assumption |
| [0016](0016-balancing.md) | Balancing targets | assumption |
| [0017](0017-publish-on-github-pages.md) | Publish on GitHub Pages | accepted |
| [0018](0018-work-on-main.md) | Work directly on main | accepted |
| [0019](0019-pages-from-branch.md) | Pages publishes from the branch | superseded by 0020 |
| [0020](0020-game-at-root-address.md) | The game lives at the root address | accepted |
| [0021](0021-no-retention-hooks.md) | No retention hooks, occasional play | accepted |
| [0022](0022-tablet-first.md) | Upright tablet is the main format | accepted |
| [0023](0023-energy-maximum.md) | Energy countdown and a larger maximum for coins | accepted |
| [0024](0024-collection.md) | Collection with a look per place | accepted |
| [0025](0025-music-per-place.md) | Every place has its own music | accepted |
