# Steadfast

## What it is

A documentation standard for projects built with a coding agent, and a skill that makes the agent follow it. It comes as a Claude Code plugin or an opencode skill, with a read-only checker for the documents. The [README](../README.md) shows how to install and use it in both.

It is meant first for a single developer whose project starts without a clear plan and may grow past two million lines of code.

## Goals

- A new session knows five things at once: what the project is, what it aims for, what was decided, where things stand and where to look in the code.
- The documents stay short and true as the project grows.
- The standard is plain Markdown and does not depend on the kind of project or on the agent.
- A skill applies the standard. It is tried in Claude Code and opencode.
- Decisions are never broken silently, but the agent can openly challenge them.

It has failed if the documents need more upkeep than the code, if every conversation is recorded as a decision, or if agents stop making suggestions because of past decisions.

## Not goals

- Team processes
- Producing API references or user guides
- Automatic code summaries
- Task tracking
