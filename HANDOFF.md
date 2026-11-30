# NavCorrections — development handoff

## 1.0.7 candidate
Baseline: stable 1.0.3 ZIP plus sequential 1.0.4–1.0.7 patches. Windows x64, local port 8965, bundled Tesseract rus/eng/osd. Do not change original PDF/DOCX or enlarge print font. Data stays outside installed application.

1.0.6 shipboard test: PDF default and saving notification working; old shortcut icon and completion confirmation still visible. Requested: remove redundant source check UI (save explicitly verifies), center messages, offer completion after last IM with deferral, use native-style confirmation on manual finish, show unplaced notices at top, delete archived release safely.

1.0.7 adds these fixes. Deletion is report-scoped and confirmed by user, preserves source files and original book data, makes a consistent SQLite backup before mutation. Test in CI with isolated DB; no live shipboard data. Verify shortcut and taskbar icon, completion/defer, archive deletion and re-import, print order on actual shipboard Windows before public release. No claim of real-machine verification yet.
