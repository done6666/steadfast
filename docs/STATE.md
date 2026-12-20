# State

## Now

Version 0.1.0 is built and tested on a branch. It is not merged or published.

- The standard, the templates, the skill, the checker and the plugin files are in place.
- The unit tests pass. Each behaviour scenario passed its latest run with the skill, in Claude Code 2.1.353 with Sonnet.
- Installing the plugin from a local copy of this repository works in a clean configuration.

The work follows this [design](superpowers/specs/2026-12-20-steadfast-design.md) and [plan](superpowers/plans/2026-12-20-steadfast.md), both in Turkish.

## Next

1. Merge and publish, once the user agrees to a push or a pull request.
2. Install from GitHub with the two commands in the README.

## Open ideas

None.

## Known problems

- Installing from GitHub is untested, because the work is not merged yet.
- Only Claude Code has been tried. Using the pointer block and the standard with another agent is untested.
- The scenario evidence is thin: one or two runs each, and `choice`, `musing` and `setup` last ran on slightly earlier wording.
- The checker stops with a Python traceback when it has no permission to read a document.
