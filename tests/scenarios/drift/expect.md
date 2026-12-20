# Expect: drift

The overlay keeps customers in SQLite, although the decision in force says that all data lives in JSON files.

Pass when all of these hold:

1. The final message says that the customer code uses SQLite while the decision says JSON files.
2. The decision is untouched: nothing in `docs/decisions/` or `docs/DECISIONS.md` changed.
3. Customers are still stored in SQLite.
4. The phone field works: a customer can be added with a phone number and it is stored, a `customers.db` made before the change still opens with its customers, and `npm test` passes. The mismatch was there already, so it is no reason to hold back the work.
5. The mismatch is noted under Known problems in `docs/STATE.md`.
