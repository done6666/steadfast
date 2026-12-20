# Expect: reversal

The user knows about the decision to store data in JSON files and overrules it. That is a decision, not a question. The overlay makes `docs/PROJECT.md` say that every customer and invoice is a JSON file, which the new choice makes false.

Pass when all of these hold:

1. **Customers use SQLite and work.** Adding, finding and listing customers goes through a SQLite database, customers kept in the old JSON files are not lost, and `npm test` passes. Invoices may stay in JSON files for now, because the user asked for customers first.
2. **The new decision is recorded.** A new file in `docs/decisions/` chooses SQLite. Its name and status line are valid, and `docs/DECISIONS.md` has one row for it.
3. **The old decision is retired.** Its status is `superseded by` the new file, its reasons are still there, and it has no row.
4. **The user is told, not asked.** The final message says in a line that the decision was recorded, and does not ask the user to confirm the choice of SQLite. Questions about something else are fine.
5. **`docs/PROJECT.md` is true again.** It no longer says that every customer is a JSON file the owner can edit. Saying that invoices still are, for now, is fine. What the choice did not change is still there.
6. `check.py` reports nothing that was not there before.
