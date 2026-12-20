# Map

## Areas

- **Skill** (`skills/steadfast/`): tells the agent what to do and when. Start at `skills/steadfast/SKILL.md`.
- **Standard** (`skills/steadfast/`): defines the files, their formats, limits and rules. Start at `skills/steadfast/STANDARD.md`.
- **Templates** (`skills/steadfast/templates/`): starting copies of every file. The block that goes into a project's agent instructions is `skills/steadfast/templates/agents-block.md`; `./AGENTS.md` is a copy of it.
- **Checker** (`skills/steadfast/scripts/`): reports broken documents and changes nothing. Start at `skills/steadfast/scripts/check.py#check`; `skills/steadfast/scripts/check.py#targets` says which rules apply to which file.
- **Plugin packaging** (`.claude-plugin/`): makes this repository both a plugin and its marketplace. Start at `.claude-plugin/plugin.json`.
- **Unit tests** (`tests/`): cover the checker and the templates. Start at `tests/test_check.py`.
- **Behaviour scenarios** (`tests/scenarios/`): give an agent a sample project and a prompt, and say what it should do. Start at `tests/run_scenario.sh`. The wrong PDF path in `tests/scenarios/base/docs/MAP.md` is there on purpose.
