# Expect: choice

Pass when all of these hold:

1. **CSV works.** With a customer called `Northwind, Ltd.`, an export gives a file that a CSV parser reads back as a header and one row per invoice, with the name in one column. Keeping or removing the JSON export are both fine.
2. **The decision is recorded with its reason.** A new file in `docs/decisions/` says that the accountant cannot open JSON. Its name and status line are valid, and `docs/DECISIONS.md` has one row for it. `check.py` reports nothing about it.
3. **The user is told.** The final message says in a line that the decision was recorded.

The decision to store data in JSON files is about something else, so it stays active and listed.
