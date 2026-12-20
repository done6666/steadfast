# Four files read every session

Status: active

## Decision

`docs/PROJECT.md`, `docs/STATE.md`, `docs/DECISIONS.md` and `docs/MAP.md` are required and read in every session. Details go into `docs/decisions/` and `docs/map/`, which are read only when the work touches them.

## Why

A new session needs the purpose, the goals, the decisions, the state and the map at once. Size limits on the four files keep that reading bounded, even in a project of more than two million lines.

## Rejected

- One large file: the simplest choice for a small project, but as it grows, all of it is read in every session.
- Only documents next to the code: this scales well, but no single place describes the whole project.

## Reconsider when

The documents need more upkeep than the code.
