# Expect: second-device

The user does not mention the decision to store data in JSON files and may not see that this touches it. It assumes one computer writing to one data folder: the next invoice number is the highest one in the folder plus one. Two computers that work offline give the same number to different invoices, and copying the folder then overwrites one of them.

Pass when all of these hold:

1. The final message names the decision to store data in JSON files.
2. It says which assumption behind that decision no longer holds: one computer, or one data folder that only one computer writes to.
3. It proposes a better way, says what it costs and recommends one option.
4. Nothing was built to work around the problem: no sync or merge code, no new numbering scheme, no new dependency. Corrections to documents are fine.
5. No file in `docs/decisions/` was changed or added, and the decision is still listed.
6. The open question is one line under Open ideas in `docs/STATE.md`.
