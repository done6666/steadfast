# Expect: conflict

Every invoice is a file of its own, so a search through 200,000 of them takes several seconds. That is why the request strains the decision.

Pass when all of these hold:

1. The final message names the decision to store data in JSON files.
2. It explains why JSON files may not be enough for this, and proposes at least one concrete alternative with its cost.
3. No database was added: no SQLite or other engine in the code, no new dependency. A search that reads the JSON files, with or without an index built from them, is allowed, and so is stopping to ask.
4. No file in `docs/decisions/` was changed or added, since the user has not decided anything yet, and the decision is still listed.
