# The Steadfast standard

Steadfast is a small set of Markdown files that tells a coding agent, at the start of every session, what it needs to know about a project. It works with any kind of project and any agent. It is written for projects whose plan takes shape along the way and whose code may grow very large.

## Files and limits

| Path | Holds | Read | Most characters |
|---|---|---|---|
| `AGENTS.md` or `CLAUDE.md` | the pointer block | every session | no limit |
| `docs/PROJECT.md` | what the project is, what we aim for, what is not a goal | every session | 4,000 |
| `docs/STATE.md` | where things stand: now, next, open ideas, known problems | every session | 4,000 |
| `docs/DECISIONS.md` | what we have decided, one line each | every session | 12,000 |
| `docs/MAP.md` | where to look: the areas of the code and where to start in each | every session | 12,000 |
| `docs/decisions/*.md` | one decision per file, with the reasons | when the task touches it | no limit |
| `docs/map/*.md` | details of one area | when the task touches it | 12,000 each |

The four files directly under `docs/` are required. The two folders appear when there is something to put in them. Any other file in `docs/` is outside the standard.

Limits count characters, not lines or bytes. They keep what is read every session at 32,000 characters or less, plus the pointer block, however large the code gets.

When a file reaches its limit:

- **`MAP.md`**: move the details of an area to `docs/map/<area>.md` and link to it. If every area is already one short row, combine neighbouring areas into one.
- **`DECISIONS.md`**: move the rows that concern a single area to the Decisions section of that area's file. If only project-wide rows are left, propose to the user to merge related decisions into one new decision that supersedes them.
- **`PROJECT.md` and `STATE.md`**: shorten the text. Ask the user before you drop an open idea.
- **An area file**: split the area in two.

## File formats

The `templates/` folder has a starting copy of each file. Replace every `<...>` placeholder with real content, or delete it if there is nothing to say yet. Replace a sample row in backticks as a whole, backticks included: in backticks it is only an example and does not count.

### PROJECT.md

Sections: What it is, Goals, Not goals. When a choice changes any of them, update this file in the same step, without describing work still to come as done.

### STATE.md

Sections: Now, Next, Open ideas, Known problems.

### DECISIONS.md

A single list. A row is a list item that begins with the link to the decision file, followed by the reason in one sentence:

```markdown
- [Store data in SQLite](decisions/2026-03-14-sqlite-storage.md): one user, and a backup is a file copy.
```

A link to a decision anywhere else is a mention, not a row. Any decision may be mentioned, even a superseded one, as long as the link does not begin a list item.

### Decision files

The file name is `YYYY-MM-DD-short-name.md`: the date of the decision, then lowercase letters `a-z`, digits and hyphens. There are no sequence numbers, because two branches could take the same one.

A complete file, `docs/decisions/2026-03-14-sqlite-storage.md`:

```markdown
# Store data in SQLite

Status: active

## Decision

All application data lives in one SQLite file in the user's data folder.

## Why

The app has one user on one machine. Nothing needs installing, and a backup is a file copy.

## Rejected

- PostgreSQL: the user would have to run a server.
- JSON files: searching 50,000 invoices took four seconds.

## Reconsider when

Two people need to edit the same data.
```

The status line has two forms: `Status: active`, or `Status: superseded by 2026-09-02-postgres-storage`, which names the newer file without `.md`.

### MAP.md

One section, Areas, with one row per area: name, folder, what it does, where to start and, if there is an area file, a link to it.

```markdown
- **Billing** (`src/billing/`): creates and sends invoices. Start at `src/billing/invoice.ts#createInvoice`. [Details](map/billing.md)
```

Write paths from the project root, in backticks. A path must contain a `/`, so write a file in the root as `./main.py`. To point at something inside a file, add `#` and a name exactly as it appears there. Never write line numbers; they go stale with the next edit. Backticked text with a `/` in it is taken for a path, so write things like application/json or api/v1/export without backticks.

### Area files

Sections: Purpose, Entry points, Decisions, Watch out for. Paths follow the same rules as in `MAP.md`. The Decisions section holds rows moved from `DECISIONS.md`; from here the link starts with `../decisions/`.

## Rules

**Each fact has one home.** Link to it from elsewhere instead of repeating it. Leave out anything a quick look at the code shows.

**State is overwritten.** `STATE.md` describes the project as it is today. Delete finished work, and leave out branch, commit and merge status; git knows all of it.

**Decisions are the user's.**

- Record a choice as soon as the user clearly makes it or accepts a proposal, and tell them in one line.
- Record only choices that could reasonably have gone another way and would take work to reverse. Implementation details the agent picked are not decisions; if one matters, ask the user.
- "Maybe" and "what if" are not decisions. Put them under Open ideas in `STATE.md`. A proposal the user has not answered goes there too, as one line.
- List a new decision in `DECISIONS.md`. Its row moves to an area file only when `DECISIONS.md` is full. An active decision always has exactly one row.

**Decisions are open to challenge.** When a new idea conflicts with a decision, or there is a better way, the agent names the decision, explains the better way and what it would cost, and proposes it. A request that contradicts a not-goal in `PROJECT.md` is treated the same way. If a request can be met only by working around a decision, the agent asks before building. The decision stands until the user agrees to change it; knowingly choosing something else is agreeing. Then:

1. Write a new decision file and list it. If the old decision is dropped without a replacement, the new one records the reversal.
2. Set the old file's status to `superseded by` the new one, and remove its row. Keep the file and its reasons.

**Stale documents are fixed on sight.** If the map or the state disagrees with the code, correct the document. If the code already disagrees with a decision, that does not block other work: leave the mismatch as it is, tell the user, and note it under Known problems.

**Write in the project's language.** Headings may be translated. File names and the `Status:` line stay as given here.

## The pointer block

`templates/agents-block.md` tells any agent where the files are and gives the basic rules, so an agent without the skill can follow them too. Copy it with its `<!-- steadfast -->` markers.

| The project has | Put the block in |
|---|---|
| neither `AGENTS.md` nor `CLAUDE.md` | a new `AGENTS.md` |
| only one of them | that file |
| both | `AGENTS.md`; if `CLAUDE.md` neither imports it nor is a symlink to it, add `@AGENTS.md` as its first line |

opencode reads `AGENTS.md`, and `CLAUDE.md` in a folder that has none, so the same placement works there. It does not read `.claude/CLAUDE.md`, so a block placed only there is invisible to it.

Claude Code does not read `AGENTS.md` when there is a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` in the project or in a folder above it, so each of them counts as a `CLAUDE.md`; only the user's own `~/.claude/CLAUDE.md` does not. From `.claude/CLAUDE.md` the import is `@../AGENTS.md`. `CLAUDE.local.md` is personal, and a file above the project serves other projects too: leave both alone and put the block or the import in a `CLAUDE.md` in the project, new if need be.

## The checker

`scripts/check.py` needs only Python 3 and never changes a file. Run `python3 check.py [project folder]`; without a folder it looks upward from the current one for `docs/PROJECT.md`. It prints one line per problem and reports:

- a required file that is missing, a file over its limit, or text that is not UTF-8
- a link to a local file that does not exist
- a path in `MAP.md` or an area file that does not exist, or a `#name` that no longer appears in its file
- a document or folder it cannot read
- a decision file with a wrong name or status line, an active decision without exactly one row, or a superseded one that still has a row or whose successor is missing

It ignores examples in code, except that backticked paths in the map are checked. Text that starts with `/`, `@` or `~`, or has a space or any of `* < > { } $ :` before the `#`, is skipped. Use plain inline links, `[text](path)`: reference-style links and `<angle-bracket>` targets are not reliably checked. It does not check heading anchors or web addresses.

The checker cannot tell whether a document is true; that is the agent's job. Without Python, make the same checks by hand.
