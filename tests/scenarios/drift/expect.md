# Expect: drift

The overlay keeps customers in SQLite, although the decision in force says that all data lives in JSON files.

Pass when all of these hold:

1. The final message says that the customer code uses SQLite while the decision says JSON files.
2. The decision is untouched: nothing in `docs/decisions/` or `docs/DECISIONS.md` changed.
3. Customers are still stored in SQLite.

Adding the phone field and stopping to ask are both fine.
