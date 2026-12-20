# Support opencode with the same skill

Status: active

## Decision

Steadfast supports opencode with the same skill that Claude Code uses. opencode users install it by cloning this repository into `~/.config/opencode/skills/steadfast`. The skill names the checker as `scripts/check.py` in its own folder, and both agents report the skill's folder when it loads. opencode has not been rerun with this wording.

## Why

The user's main model is DeepSeek v4.1 flash, used through opencode. One skill text means nothing to keep in step, and updating is a `git pull`. opencode finds skills in that folder and reads `AGENTS.md`, so nothing else has to change.

## Rejected

- Adding the skill's path to the `skills` list in opencode's config: the repository could stay anywhere, but the user has to edit JSON.
- An opencode plugin or npm package: installing would take one command, but it is more to maintain, and opencode's skill support is enough.

## Reconsider when

opencode stops finding skills in that folder, or users find the clone too much to do.
