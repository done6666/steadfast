# State

## Now

Version 0.1.0 is complete: the standard, the templates, the skill, the checker and the plugin files.

- The unit tests pass. Every behaviour scenario passed its latest run with the skill, in Claude Code 2.1.353 with Sonnet.
- In opencode 2.5.1 with DeepSeek v4.1 flash (OpenCode Go), 8 of 9 scenarios passed with the skill, one run each, before the checker path in `SKILL.md` was reworded for it. Claude Code was rerun on `choice` and `setup` after that change.
- Installing the plugin from GitHub works in a clean configuration, over SSH and over HTTPS, and the installed skill passed the `setup` scenario.

The work follows this [design](superpowers/specs/2026-12-20-steadfast-design.md) and [plan](superpowers/plans/2026-12-20-steadfast.md), both in Turkish.

## Next

Nothing is planned yet.

## Open ideas

None.

## Known problems

- Only Claude Code and opencode have been tried. Using the pointer block and the standard with another agent is untested.
- In opencode, the `reversal` scenario left the old JSON customers unmigrated.
- The opencode evidence is one run per scenario, from before the checker path was reworded. It has not been rerun.
- There is no safe automated way to run the scenarios in opencode yet; the scenario runner only drives Claude Code.
- The scenario evidence is thin: one or two runs each. After the latest skill change, Claude Code ran `choice` and `setup`; after the checker-path fix, `setup` again and passed.
- No scenario covers a request against a not-goal, a project that already has its own `docs/decisions/` or `docs/map/`, or a `CLAUDE.md` outside the project root.
