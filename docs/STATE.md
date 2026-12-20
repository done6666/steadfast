# State

## Now

Version 0.1.0 is complete: the standard, the templates, the skill, the checker and the plugin files.

- The unit tests pass. Every behaviour scenario passed its latest run with the skill, in Claude Code 2.1.353 with Sonnet.
- Installing the plugin from GitHub works in a clean configuration, over SSH and over HTTPS, and the installed skill passed the `setup` scenario.

The work follows this [design](superpowers/specs/2026-12-20-steadfast-design.md) and [plan](superpowers/plans/2026-12-20-steadfast.md), both in Turkish.

## Next

Nothing is planned yet.

## Open ideas

None.

## Known problems

- Only Claude Code has been tried. Using the pointer block and the standard with another agent is untested.
- The scenario evidence is thin: one or two runs each. Only `setup` ran after the last small wording changes to the skill and the pointer block.
- No scenario covers a request against a not-goal, a project that already has its own `docs/decisions/` or `docs/map/`, or a `CLAUDE.md` outside the project root.
