# PDFLocker

A lightweight, offline PDF password locker for Windows.  
Built as a free alternative to paid tools for password-protecting confidential PDFs.

> **All processing happens on your device. No cloud uploads. No telemetry. No tracking.**

---

## Why this exists

Most "free" online PDF tools require you to upload your file to a server. That is unacceptable for confidential documents (medical records, legal papers, personal financial data). PDFLocker does everything locally on your PC.

## Features (v1)

- Password-protect PDFs with real **AES-256** encryption (or AES-128 for older viewers)
- Real-time password strength meter (powered by zxcvbn, the same library Dropbox uses)
- Verifies the locked file opens correctly before showing success
- Displays the SHA-256 hash of the output so you can confirm file integrity
- Refuses to re-encrypt already-encrypted PDFs (prevents accidental double-locking)
- Rejects non-PDF files by checking file headers, not just extensions
- Light-mode UI, clean and minimal

## Privacy guarantees

PDFLocker is designed around these rules:

- **No network calls.** The app never connects to the internet. You can verify this with Wireshark or Windows Resource Monitor.
- **No telemetry.** No analytics, no crash reporting, no update checks.
- **No password storage.** Passwords exist only in memory during encryption and are cleared after use.
- **No recent files list.** The app does not remember which files you have locked.
- **No config files with sensitive data.** Settings are UI-only.

## Install

### Option 1: Download the prebuilt .exe (easiest)

1. Go to the [Releases page](../../releases)
2. Download `PDFLocker.exe` from the latest release
3. Double-click to run. No install, no admin rights needed.

> Windows may show a SmartScreen warning because the .exe is not code-signed. Click **More info**, then **Run anyway**. This warning appears for any unsigned program downloaded from the internet and does not mean the file is malicious. You can verify by checking the SHA-256 hash on the Releases page.

### Option 2: Run from source (for developers)

Requires Python 3.11 or newer.

```bash
git clone https://github.com/YOUR_USERNAME/pdf-locker.git
cd pdf-locker
pip install -r requirements.txt
python src/main.py
```

## Usage

1. Click **Browse PDF...** and select your file
2. Enter a password and confirm it (12+ characters recommended)
3. Watch the strength meter; aim for "Strong" or "Very Strong"
4. Click **Lock PDF**
5. Your encrypted file is saved in the same folder with `_locked` appended to the filename

The original file is left untouched. If you want to remove the original, do so manually after confirming the locked copy works.

## Security notes

**This app protects files, not the PC it runs on.** For confidential documents, combine PDFLocker with:

- **Full-disk encryption** on your PC (BitLocker on Windows Pro, or VeraCrypt on Home)
- **A password manager** to store your PDF passwords (Bitwarden, KeePassXC)
- **Strong, unique passwords** per file (reuse defeats the purpose)
- **Secure deletion** of the unencrypted original when no longer needed

> **Important:** If you forget the password, the file cannot be recovered. PDFLocker has no backdoor or recovery mechanism. This is by design.

## Build your own .exe

If you want to build from source and produce your own signed executable:

```bash
pip install -r requirements-build.txt
build.bat
```

The output will be in `dist\PDFLocker.exe`. Expected size: under 30 MB.

## Technology

- [pikepdf](https://github.com/pikepdf/pikepdf) - Python bindings for qpdf (the actual encryption engine)
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern UI for Python
- [zxcvbn](https://github.com/dropbox/zxcvbn) - Password strength estimation
- [PyInstaller](https://pyinstaller.org/) - Packaging to .exe

## Verify the release

Every release includes a `SHA256SUMS.txt` file listing hashes for each asset. After downloading, verify:

```powershell
# PowerShell
Get-FileHash .\PDFLocker.exe -Algorithm SHA256
```

Compare the output to the value in `SHA256SUMS.txt`. If they match, the file has not been tampered with.

## Limitations

- Windows only for now (source works on Linux/macOS, but prebuilt .exe is Windows)
- Single file at a time (batch mode planned for v2)
- No permission controls yet (block printing, copying, etc. planned for v2)
- No unlock mode yet (use any PDF reader to open with the password)

## License

MIT. See [LICENSE](LICENSE).

## Disclaimer

This is a personal tool, not a certified compliance solution. If you are handling documents under HIPAA, GDPR, or similar regulations in a professional capacity, consult your compliance officer before using any tool, including this one.

---

**Not affiliated with Adobe. Adobe, Acrobat, and related trademarks belong to Adobe Inc.**
