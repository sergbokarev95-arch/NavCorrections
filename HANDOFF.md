# NavCorrections — development handoff

## 1.0.7 candidate
Baseline: stable 1.0.3 ZIP plus sequential 1.0.4–1.0.7 patches. Windows x64, local port 8965, bundled Tesseract rus/eng/osd. Do not change original PDF/DOCX or enlarge print font. Data stays outside installed application.

1.0.6 shipboard test: PDF default and saving notification working; old shortcut icon and completion confirmation still visible. Requested: remove redundant source check UI (save explicitly verifies), center messages, offer completion after last IM with deferral, use native-style confirmation on manual finish, show unplaced notices at top, delete archived release safely.

1.0.7 adds these fixes. Deletion is report-scoped and confirmed by user, preserves source files and original book data, makes a consistent SQLite backup before mutation. Test in CI with isolated DB; no live shipboard data. Verify shortcut and taskbar icon, completion/defer, archive deletion and re-import, print order on actual shipboard Windows before public release. No claim of real-machine verification yet.

## Public release decision — 2026-12-01
User reported that 1.0.7 appears to work and requested final public distribution to colleagues and a fresh local correction workflow. Publish the exact successful installer from run 46366250038 (source commit 021a8e8), not a new binary or version. CI passed after fixing test process cleanup. Full clean-machine test is not documented; retain manual PDF verification and backup guidance. Never delete or overwrite shipboard originals. Public release workflow downloads the pinned artifact and publishes installer + SHA256 to tag v1.0.7. Confirm release exists before claiming publication.

## 1.0.8 hotfix candidate
After clean start on 1.0.7, report 45-26.pdf shows broken original image for 4269/26 (book 1426.2, PDF p22); also 4277/26 and 4278/26 in queue. Root cause in stable sourceview.py: hard-coded 4500<=int(n)<=9999 prevents earlier numbers. 1.0.8 removes number range, identifies number before Книга, rejects ambiguous headings, changes cache key and exposes full page if exact crop fails. Source-mode save is guarded against unavailable individual fragment. Synthetic regression includes early and late numbers and book-number exclusion. Actual week 45 PDF was not supplied; verify on user's PC before final publication. Existing public v1.0.7 immutable.

## Cross-collection acceptance and audit — 2026-12-01
User is now testing a clean historical baseline СК week 44, then weekly IM 45, 46, etc., followed by replacement with a newer official СК. Test data is not a production allowlist. No arbitrary book or notice number, year, week or vessel-specific assumptions in core import/cropping; validate identifiers by documented source format, preserve unknown layouts, require human confirmation where ambiguous, and never bypass edition mismatch safety.

Audit of stable source + 1.0.8 patch:
- 1.0.8 removes numeric interval 4500–9999 and supports 1–5-digit IM identifiers (current format), but actual week 45 PDF has not been tested in CI. Current book identifier syntax is 3–5 digits plus optional decimal suffix, not an explicit list of permitted books; audit against other actual formats before extending.
- 7407 and certain 24xx codes have specialized display/matching branches (library.py, engine.py, autolink.py); these are not import allowlists, but should become profile/title/structure-based where practical. Unknown table layouts already have a raw fallback; preserve it.
- engine.locate_book_section scans only the second half of a PDF: potentially misses nonstandard short/long sections. Add whole-document fallback and tests; do not silently report successful import if section/header recognition is incomplete.
- CRITICAL baseline replacement defect: collection3.replace_with_folder stages under application ROOT, uses root/data instead of library.DATA, and spawns sys.executable -c, which will not execute Python code in a frozen PyInstaller launcher. This is a static finding, not a confirmed observed shipboard failure. Fix staging via explicit frozen worker entry point, use actual data directory, back up and validate before replacing, preserve unrelated newer IM or explicitly warn about complete reset. Test with actual Windows EXE and successive baselines before public release.
- Acceptance: import SK44; import/review/complete IM45 onward; reopen app between issues; verify source crops, placement, repeat import, edition mismatch, deletion and backup; then replace with newer official SK and verify no duplicates, no silent loss of later IM, and restorable backup. Compare resulting content against official SK rather than OCR alone.
- 1.0.8 Windows CI run 46581988395 successful. Do not mark full real-world acceptance complete until user reports results. Public v1.0.7 remains affected by crop bug; do not distribute it.
