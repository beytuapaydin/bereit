# v172 — Technical Language Academy (TEST)

Base: exact `BEREIT_v171_SPRACHLABOR_TEST.zip`.

- Added Sprachakademie within Wörterbuch, with three indicative learning paths (A2–B1, B1–B2, B2–C1), nine targeted lessons and 49 linked assessment tasks. These are curriculum suggestions, not validated CEFR placement or certification.
- Paths reuse the existing translation, cloze, sentence and dialogue engines and record IDs. Progress counts last correct responses and due exercises, not competence or mastery. Path vocabulary direction is TR → DE; all six directions remain available in the normal vocabulary trainer.
- Added 20 distinct terms in communication/logistics and corresponding trilingual definitions and examples. Four candidate terms were already present and were not duplicated. Added 12 existing knot lesson drawings with linguistic descriptions and examples. Total: 596 terms, 174 explanatory/example entries, 35 illustrated entries (17 AI equipment illustrations, 18 existing knot diagrams). No new verified photos. Technical applicability, content accuracy and asset rights are not independently validated.
- Preserved existing 12 dialogues, 38 lab exercises, 26 phrases, favorites, existing data keys and backup format; no new data storage or server/API.
- Added data mirrors and updated service worker cache identifier and file list; retained original v171 files and historical documentation. Runtime remains in index.html; no build-system migration.
- Local HTTP blocked by environment (`ERR_BLOCKED_BY_ADMINISTRATOR`); Chromium smoke tests therefore use injected in-memory storage. Physical device, audio capture/playback, actual PWA install/update, real offline/cache, and full non-language application regression are not verified.
