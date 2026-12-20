---
name: steadfast
description: Use when working in a project that has docs/PROJECT.md, docs/STATE.md, docs/DECISIONS.md and docs/MAP.md, when the user makes, questions or reverses a project decision there, or when asked to set up or repair Steadfast documentation.
---

# Steadfast

A few short Markdown files tell every new session what the project is, what it aims for, what was decided, where things stand and where to look. Your part is to use them, keep them true and keep them short.

[STANDARD.md](STANDARD.md) defines the files, their formats and their limits. Read it before you write a decision file or an area file, or set up a project. Starting copies are in `templates/`.

## Starting

1. Read `docs/PROJECT.md`, `docs/STATE.md`, `docs/DECISIONS.md` and `docs/MAP.md`, unless you already have in this session.
2. From the map, pick the areas the task touches. Open their files in `docs/map/`, if they have one, and the decision files whose subject your change touches. The reasons are only in those files.
3. Stop there and go to the code. Leave the other decisions and areas closed.

## Recording a decision

A decision is a choice the user made that could reasonably have gone another way and would take work to reverse. Record it as soon as they make it or accept a proposal, without asking for permission:

1. Write `docs/decisions/YYYY-MM-DD-short-name.md` from `templates/decision.md`, with the user's reasons.
2. Add its row to `docs/DECISIONS.md`.
3. Tell them in one line: "Recorded as a decision: export to CSV."

What is not a decision goes elsewhere:

| What came up | Where it goes |
|---|---|
| "Maybe", "someday", "what if" | Open ideas in `docs/STATE.md` |
| Your own proposal, not accepted yet | your reply |
| An implementation detail you chose | nowhere; if it matters, ask the user |

## Challenging a decision

Decisions are written down so that nobody breaks them by accident, not to end the discussion. Keep looking for better ways and say so when you see one.

Raise a challenge when any of these is true:

- a request or a new idea conflicts with a decision
- the reasons in the decision file no longer hold
- you can meet a request only by working around a decision: a second copy of the data, an index, a cache, a special case

The last one is easy to miss. "The decision still holds, the index is only a copy" describes the price of keeping the decision, and the user should get to weigh that price.

A challenge is part of your reply and has four parts:

1. **The decision**, by name.
2. **What strains it**, with numbers if you can measure them.
3. **The better way and its cost**: what has to be migrated, and which of the old reasons would be lost.
4. **Your recommendation**, ending in a question the user can answer.

Until they answer, the decision stands. If the request can be met within it, you may do that and still raise the challenge. If not, stop and ask.

- **They agree:** record the new decision, retire the old one as STANDARD.md describes, then build it.
- **They decline:** the decision stays. Add any new reason they gave to its file, and come back to it only when something changes.

## Keeping documents true

| You find | Do this |
|---|---|
| The map or the state disagrees with the code | Correct the document now and say so in your reply |
| The code disagrees with a decision | Change neither. Tell the user, recommend which one should give way, and note it under Known problems in `docs/STATE.md` until they choose |

When you move, rename or add something the map points to, update the map in the same change.

Open an area file when an area has more to say than fits in its row: several entry points, or a trap that cost you time. Leave areas that nobody is working on as a single row.

## Finishing

When you have changed the project:

1. Rewrite `docs/STATE.md` so that it describes today. Remove finished work instead of adding a log entry. If it is still true, leave it.
2. Run `python3 "${CLAUDE_SKILL_DIR}/scripts/check.py"` in the project and fix what it reports, including problems that were there before you. Without Python, make the same checks by hand; "The checker" in STANDARD.md lists them.
3. In your reply, mention the decisions you recorded, the documents you corrected and the questions that are open.

## Setting up

Only when the user asks for it. To repair an existing setup, start at step 6.

This needs STANDARD.md and the templates. If you cannot read them, name the folder the user has to give you access to and stop there. A setup with guessed formats has to be redone.

1. Read the README, the package files, the folder structure, and any `AGENTS.md`, `CLAUDE.md` and existing documents.
2. Create the four required files from the templates, using what you found. Never overwrite an existing document; link to it instead of copying from it. If one of the four names is already taken by something else, ask.
3. Keep the map at the top level: one row per area and no area files yet.
4. Leave the decision list empty, unless a document already records a choice together with its reason. Do not derive decisions from the code.
5. Add the pointer block from `templates/agents-block.md`. "The pointer block" in STANDARD.md says which file it goes in.
6. Run the checker and fix what it reports.
7. Ask for what you could not find.

The goals are usually what is missing: code shows what a project does, not what it is for. If no document states them, write "Not settled yet." under Goals and Not goals, and end your reply by asking the user. You may suggest goals there, as questions.
