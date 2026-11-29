# NavCorrections

Offline Windows application for Russian nautical cumulative corrections (СК) and Notices to Mariners (ИМ).

## Release candidate 1.0.0

This repository uses the uploaded `NavCorrections_1.0.0_RELEASE_BUILD_KIT_R2.zip` as a source snapshot for its first Windows build. The source snapshot is not a user-facing installer.

### Build

1. Upload `NavCorrections_1.0.0_RELEASE_BUILD_KIT_R2.zip` to the repository root (GitHub → Add file → Upload files).
2. Open Actions → **Build Windows release candidate** → **Run workflow**.
3. Download the workflow artifact and inspect the Windows installer.

The Windows workflow runs PyInstaller with Python 3.12, packages Tesseract OCR (rus/eng/osd), runs the launch smoke test, and builds an Inno Setup installer. Publish a release only after testing installation and OCR on a clean Windows 10/11 x64 machine.

User corrections and the SQLite database must remain outside the application installation directory.
