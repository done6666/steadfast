---
name: steadfast
description: Use when working in a project that has docs/PROJECT.md, docs/STATE.md, docs/DECISIONS.md and docs/MAP.md, when the user makes, questions or reverses a project decision there, or when asked to set up or repair Steadfast documentation.
---

# Steadfast

A few short Markdown files tell every new session what the project is, what it aims for, what was decided, where things stand and where to look. Your part is to use them, keep them true and keep them short.

[STANDARD.md](STANDARD.md) defines the files, their formats and their limits. Read it before you write a decision file or an area file, or set up a project. Starting copies are in `templates/`.

## Starting

1. Read `docs/PROJECT.md`, `docs/STATE.md`, `docs/DECISIONS.md` and `docs/MAP.md`, unless they are still in your context.
2. From the map, pick the areas the task touches. Open their files in `docs/map/`, if they have one, and the decision files whose subject your change touches. The reasons are only in those files.
3. Stop there and go to the code. Leave the other decisions and areas closed.

## Recording a decision

A decision is a choice the user made that could reasonably have gone another way and would take work to reverse. Record it as soon as they make it or accept a proposal, without asking for permission:

1. Write `docs/decisions/YYYY-MM-DD-short-name.md` from `templates/decision.md`, with the user's reasons.
2. Add its row to `docs/DECISIONS.md`.
3. If the choice changes what the project is, its goals or its not-goals, update `docs/PROJECT.md` to match, without describing work still to come as done.
4. Tell them in one line: "Recorded as a decision: the interface is German only."

When the user knowingly replaces an earlier decision, as in "forget the web app, make it a desktop app", that is their agreement. Do not ask them to confirm it. Record the new decision, retire the old one as STANDARD.md describes, mention in a line any old reason that is lost, and carry on with the work.

What is not a decision goes elsewhere:

| What came up | Where it goes |
|---|---|
| "Maybe", "someday", "what if" | Open ideas in `docs/STATE.md` |
| Your own proposal, not answered yet | your reply, and one line under Open ideas in `docs/STATE.md` |
| An implementation detail you chose | nowhere; if it matters, ask the user |

## Challenging a decision

Decisions are written down so that nobody breaks them by accident, not to end the discussion. Keep looking for better ways and say so when you see one.

Raise a challenge when any of these is true:

- you see a clearly better way, even if nothing is broken
- a request or a new idea conflicts with a decision, and the user may not realise it
- the reasons in the decision file no longer hold
- a request can be met only by working around a decision

A not-goal in `docs/PROJECT.md` counts as a decision here.

A workaround is something new you would add to make up for what a decision rules out. To recognise one, ask: would this be needed if the decision were different? If not, it is one, however small or easy to remove. Workarounds are easy to miss because the decision still seems to hold. It holds at a price, and the user should get to weigh that price.

Code that went against a decision before you came is not your workaround, and building on it is not one either. "Keeping documents true" covers that case.

A challenge is part of your reply and has four parts:

1. **The decision**, by name.
2. **What strains it**: the reason or assumption behind it that no longer holds, with numbers if you can measure them.
3. **The better way and its cost**: what has to be migrated, and which of the old reasons would be lost.
4. **Your recommendation**, ending in a question the user can answer.

Until they answer, the decision stands:

- **The request can be met without a workaround:** build it, and still raise anything worth raising.
- **It needs a workaround, or cannot be met:** ask before you build anything.

Either way, leave the open question under Open ideas in `docs/STATE.md`, as one line of this shape, however many parts the proposal has:

```markdown
- Proposed: <better way>, because <what strains it>. Would change "<decision>". Waiting for the user.
```

Do not raise it again unless the task touches it.

When they answer, remove that line.

- **They agree:** record the new decision, retire the old one, then build it.
- **They decline:** the decision stays. Add any new reason they gave to its file, and come back to it only when something changes.

## Keeping documents true

| You find | Do this |
|---|---|
| The map or the state disagrees with the code | Correct the document now and say so in your reply |
| The code already disagrees with a decision | Do the requested work now, in the code as it is. Leave the decision and the existing approach alone. Tell the user, recommend which one should give way, and note the mismatch under Known problems in `docs/STATE.md` until they choose |

When you move, rename or add something the map points to, update the map in the same change.

Open an area file when an area has more to say than fits in its row: several entry points, or a trap that cost you time. Leave areas that nobody is working on as a single row.

## Finishing

When you have changed the project:

1. Rewrite `docs/STATE.md` so that it describes today. Remove finished work instead of adding a log entry. If it is still true, leave it.
2. Run `python3 <this skill's folder>/scripts/check.py <project folder>`, passing the project folder explicitly, and fix what it reports, including problems that were there before you. If a report is wrong, because the path is generated, ignored by git or in a submodule and only missing on this machine, leave the text and say so. If you cannot tell where this skill's folder is, or have no Python, make the same checks by hand; "The checker" in STANDARD.md lists them. If a file is over its limit, ask the user before you merge decisions or drop an open idea.
3. In your reply, mention the decisions you recorded, the documents you corrected and the questions this work raised.

## Setting up

Only when the user asks for it.

To repair an existing setup, first look for what the checker cannot see: is the pointer block in the right file, complete and between its markers? Then run the checker. Do steps 2 to 5 only for what is missing, and finish with steps 6 and 7.

This needs STANDARD.md and the templates. If you cannot read them, name the folder the user has to give you access to and stop there. A setup with guessed formats has to be redone.

1. Read the README and the documents it points to, the package files, the folder structure, and any `AGENTS.md` and `CLAUDE.md`. Only list other documents by name.
2. Create the four required files from the templates, using what you found. Never overwrite an existing document; link to it instead of copying from it. If one of the four names is already taken, or `docs/decisions/` or `docs/map/` already holds something else, leave it as it is and ask.
3. Keep the map at the top level: one row per area and no area files yet.
4. Leave the decision list empty, unless a document already records a choice together with its reason. Do not derive decisions from the code.
5. Add the pointer block from `templates/agents-block.md`. "The pointer block" in STANDARD.md says which file it goes in and where else to look for a `CLAUDE.md`.
6. Run the checker and fix what it reports, except in files that were in `docs/decisions/` or `docs/map/` before you came.
7. Ask for what you could not find.

The goals are usually what is missing: code shows what a project does, not what it is for. If no document states them, write "Not settled yet." under Goals and Not goals, and end your reply by asking the user. You may suggest goals there, as questions.
