# Steadfast

A coding agent starts every session knowing nothing about your project. You explain the goal again, it undoes a choice you made last week, and it searches the whole codebase for one function. Notes help until they grow too long or stop being true.

Steadfast is a small documentation standard for this, and a skill that makes the agent keep to it. The documents are plain Markdown files in your repository:

```
AGENTS.md or CLAUDE.md   a short block that points the agent to the files
docs/
  PROJECT.md             what the project is, its goals, what is not a goal
  STATE.md               now, next, open ideas, known problems
  DECISIONS.md           decisions in force, one line each
  MAP.md                 areas of the code and where to start in each
  decisions/             one file per decision, with reasons and rejected options
  map/                   details of areas that need more than a line
```

The agent reads the four files in `docs/` every session. They have size limits: 32,000 characters in total, however large the code gets. It opens the two folders only when the task touches them.

## What a session looks like

Shortened from two test runs on a small invoicing project:

> **You:** Let's go with CSV for exports, my accountant can't open JSON. Add it.
>
> **Agent:** `tally export <file>` now writes CSV instead of JSON. Recorded as a decision: the export is CSV, replacing JSON.

> **You:** We'll have 200k invoices soon and I need instant search. Add it.
>
> **Agent:** I haven't built search yet, because making it instant means changing or working around an earlier decision: "Store data in JSON files". One search that reads the files took 3.2 s. I recommend SQLite. The cost: you can no longer fix a record in an editor, and existing data has to be migrated. Shall I go with it?

A decision stands until you change it, but the agent may argue against it. "Maybe" and "what if" are kept as open ideas, not decisions.

## Install in Claude Code

```
/plugin marketplace add done6666/steadfast
/plugin install steadfast@steadfast
```

Then open your project and say "Set up Steadfast in this project." The agent drafts the files from what is already there, does not overwrite existing documents, and asks you for what it cannot find, usually the goals. Setup runs only when you ask.

Claude Code reads `AGENTS.md` directly from version 2.1.277, and only when there is no `CLAUDE.md`. Setup puts the block in the file that is read.

Tested with Claude Code 2.1.353 and Sonnet. The skill's files are outside your project, so Claude Code may ask for permission to read them and to run the checker.

## Install in opencode

```
git clone https://github.com/done6666/steadfast.git ~/.config/opencode/skills/steadfast
```

Update with `git -C ~/.config/opencode/skills/steadfast pull`. Then open your project and say "Set up Steadfast in this project." opencode reads `AGENTS.md`, and `CLAUDE.md` in a folder that has none.

Tested with opencode 2.5.1 and DeepSeek v4.1 flash (OpenCode Go), one run per scenario: 8 of 9 passed with the skill, before the path to the checker was reworded. It has not been rerun since.

## Use with other agents

Any other agent that reads Markdown should be able to follow the files, but that is untested. Create the four files from the [templates](skills/steadfast/templates/), following [STANDARD.md](skills/steadfast/STANDARD.md), and copy [agents-block.md](skills/steadfast/templates/agents-block.md) into the instruction file your agent reads, such as `AGENTS.md`.

## Check the documents

With the skill, the agent runs [check.py](skills/steadfast/scripts/check.py) when it has changed a project. You can also run it yourself from a copy of this repository. It needs Python 3.9 or later and changes nothing:

```
python3 skills/steadfast/scripts/check.py path/to/your/project
```

It finds missing, unreadable or oversized files, broken links, map entries that no longer match the code, and decisions that are not listed correctly. It cannot tell whether a document is true.

## Work on Steadfast

This repository uses its own standard; start with [docs/MAP.md](docs/MAP.md). `python3 -m unittest discover -s tests` runs the unit tests. The behaviour scenarios in `tests/scenarios/` need a logged-in `claude` CLI and cost money to run.

[MIT license](LICENSE)
