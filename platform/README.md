# Madad platform prototype

`Madad_Platform.html` is a single, self-contained file: open it in any browser (fonts and images are embedded, no internet needed).

- **Start screen**: pick a role.
- **Student** (الطالب): today's story, the ring status, the week's path, a reading session (press «عرض الجلسة تلقائيًا» to watch a full session with a missed shadda and a self-correction), and the word garden showing each word's tashkeel level.
- **Teacher** (المعلّم): who is reading now, the class error heat map, students table, and text assignment with auto-diacritisation shown at the four ladder levels.
- **Specialist** (المختص): caseload, a child profile with error trends, GOP evidence for each flagged word, and the draft plan to keep / edit / remove goals and approve.

All data is illustrative demo data. Sources: `src/styles.css`, `src/app.js`; rebuild with `python build.py` (needs `src/fonts.css` and `assets/` from the build environment).
