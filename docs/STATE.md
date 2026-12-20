# State

## Now

Version 0.1.0 is complete: the standard, the templates, the skill, the checker and the plugin files.

- The unit tests pass. Every behaviour scenario passed its latest run with the skill, in Claude Code 2.1.353 with Sonnet.
- Installing the plugin from a local copy of this repository works in a clean configuration.

The work follows this [design](superpowers/specs/2026-12-20-steadfast-design.md) and [plan](superpowers/plans/2026-12-20-steadfast.md), both in Turkish.

## Next

Install from GitHub with the two commands in the README.

## Open ideas

None.

## Known problems

- Installing from GitHub is untested.
- Only Claude Code has been tried. Using the pointer block and the standard with another agent is untested.
- The scenario evidence is thin: one or two runs each. `find`, `musing`, `conflict`, `stale-map`, `drift` and `setup` last ran just before one clause about `docs/PROJECT.md` was added to the skill and the standard.
- No scenario covers a request against a not-goal, a project that already has its own `docs/decisions/` or `docs/map/`, or a `CLAUDE.md` outside the project root.
