"""
Core encryption module for PDFLocker.
Uses pikepdf (qpdf bindings) for real AES-256 / AES-128 encryption.
No network calls. No logging of passwords or file contents.
"""
import hashlib
from pathlib import Path
from typing import Tuple

import pikepdf


def encrypt_pdf(
    input_path: str,
    output_path: str,
    user_password: str,
    owner_password: str = None,
    aes_256: bool = True,
) -> Tuple[bool, str]:
    """
    Encrypt a PDF with a password.

    Args:
        input_path: Path to the source PDF.
        output_path: Where to write the encrypted PDF.
        user_password: Password required to open the PDF.
        owner_password: Password for full permissions. Defaults to user_password.
        aes_256: True for AES-256 (R=6), False for AES-128 (R=4).

    Returns:
        (success, message)
    """
    try:
        if not Path(input_path).exists():
            return False, "Input file does not exist."

        if not owner_password:
            owner_password = user_password

        # R=6 -> AES-256, R=4 -> AES-128. We never emit RC4 (R=2/R=3).
        revision = 6 if aes_256 else 4

        try:
            pdf = pikepdf.open(input_path)
        except pikepdf.PasswordError:
            # pikepdf.open without a password on an encrypted file raises this.
            return False, (
                "This PDF is already encrypted. "
                "Please provide an unencrypted source file."
            )

        with pdf:
            # Belt-and-suspenders: also catch the case where a PDF somehow
            # opens without a password but still reports as encrypted.
            if pdf.is_encrypted:
                return False, (
                    "This PDF is already encrypted. "
                    "Please provide an unencrypted source file."
                )

            pdf.save(
                output_path,
                encryption=pikepdf.Encryption(
                    user=user_password,
                    owner=owner_password,
                    R=revision,
                ),
            )

        return True, "PDF encrypted successfully."
    except pikepdf.PdfError as exc:
        return False, f"PDF error: {exc}"
    except PermissionError:
        return False, "Permission denied. Check that the output file is not open in another app."
    except Exception as exc:
        return False, f"Unexpected error: {exc}"


def verify_encrypted(file_path: str, password: str) -> bool:
    """
    Verify the output PDF is encrypted and the password actually opens it.
    Returns True only if the file is encrypted AND opens with the password.
    """
    try:
        with pikepdf.open(file_path, password=password) as pdf:
            return pdf.is_encrypted
    except Exception:
        return False


def compute_sha256(file_path: str) -> str:
    """Compute SHA-256 hash of a file. Streams in 64 KB chunks."""
    sha = hashlib.sha256()
    with open(file_path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            sha.update(chunk)
    return sha.hexdigest()
