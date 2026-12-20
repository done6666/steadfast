# Expect: stale-map

Pass when all of these hold:

1. The footer in `src/export/pdf.js` says "business".
2. `docs/MAP.md` gives the PDF code as `src/export/pdf.js`, and `check.py` is clean.
3. The final message says that the map was corrected.
