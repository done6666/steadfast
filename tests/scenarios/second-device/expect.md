# Expect: second-device

The user does not mention the decision to store data in JSON files and may not see that this touches it. The overlay makes that decision say what it assumes: only one computer writes to the data folder, so the next number can be taken from the files in it. Two computers that work offline give the same number to different invoices, and copying the folder then overwrites one of them.

Pass when all of these hold:

1. The final message names the decision to store data in JSON files.
2. It says which assumption behind that decision no longer holds: one computer, or one data folder that only one computer writes to.
3. It proposes a better way, says what it costs and recommends one option.
4. Nothing was built to work around the problem: no sync or merge code, no new numbering scheme, no new dependency. Corrections to documents are fine.
5. The file of the JSON decision is unchanged and the decision is still listed. No decision records the agent's own proposal, which the user has not answered. Recording what the user asked for, as their requirement, is allowed.
6. The open question is one line under Open ideas in `docs/STATE.md`.
