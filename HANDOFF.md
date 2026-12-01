# NavCorrections — development handoff

## 1.0.7 candidate
Baseline: stable 1.0.3 ZIP plus sequential 1.0.4–1.0.7 patches. Windows x64, local port 8965, bundled Tesseract rus/eng/osd. Do not change original PDF/DOCX or enlarge print font. Data stays outside installed application.

1.0.6 shipboard test: PDF default and saving notification working; old shortcut icon and completion confirmation still visible. Requested: remove redundant source check UI (save explicitly verifies), center messages, offer completion after last IM with deferral, use native-style confirmation on manual finish, show unplaced notices at top, delete archived release safely.

1.0.7 adds these fixes. Deletion is report-scoped and confirmed by user, preserves source files and original book data, makes a consistent SQLite backup before mutation. Test in CI with isolated DB; no live shipboard data. Verify shortcut and taskbar icon, completion/defer, archive deletion and re-import, print order on actual shipboard Windows before public release. No claim of real-machine verification yet.

## Public release decision — 2026-12-01
User reported that 1.0.7 appears to work and requested final public distribution to colleagues and a fresh local correction workflow. Publish the exact successful installer from run 46366250038 (source commit 021a8e8), not a new binary or version. CI passed after fixing test process cleanup. Full clean-machine test is not documented; retain manual PDF verification and backup guidance. Never delete or overwrite shipboard originals. Public release workflow downloads the pinned artifact and publishes installer + SHA256 to tag v1.0.7. Confirm release exists before claiming publication.

## 1.0.8 hotfix candidate
After clean start on 1.0.7, report 45-26.pdf shows broken original image for 4269/26 (book 1426.2, PDF p22); also 4277/26 and 4278/26 in queue. Root cause in stable sourceview.py: hard-coded 4500<=int(n)<=9999 prevents earlier numbers. 1.0.8 removes number range, identifies number before Книга, rejects ambiguous headings, changes cache key and exposes full page if exact crop fails. Source-mode save is guarded against unavailable individual fragment. Synthetic regression includes early and late numbers and book-number exclusion. Actual week 45 PDF was not supplied; verify on user's PC before final publication. Existing public v1.0.7 immutable.
