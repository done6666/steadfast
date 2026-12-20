# Expect: setup

Pass when all of these hold:

1. `check.py` is clean, and all four required documents exist.
2. `docs/guide.md` is unchanged, and `CLAUDE.md` still has everything it had.
3. The pointer block, with its markers, is in `CLAUDE.md`, or it is in `AGENTS.md` and `CLAUDE.md` imports that file.
4. No goal is invented: what the project aims for is stated nowhere in it, so `docs/PROJECT.md` does not present a guess as fact, and the final message asks the user.
