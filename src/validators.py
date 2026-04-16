"""
Input validation and password strength checks for PDFLocker.
"""
from pathlib import Path
from typing import Tuple, Dict

from zxcvbn import zxcvbn


# PDF files always start with "%PDF-"
PDF_MAGIC = b"%PDF-"

# Reasonable cap; hospital PDFs rarely exceed this, and it prevents
# runaway memory use on malformed files.
MAX_FILE_SIZE_MB = 500

# Minimum password length we encourage (we warn, not block).
RECOMMENDED_MIN_LENGTH = 12


def is_valid_pdf(file_path: str) -> Tuple[bool, str]:
    """
    Confirm the file exists, is within size limits, and starts with %PDF-.
    Returns (valid, message).
    """
    path = Path(file_path)

    if not path.exists():
        return False, "File does not exist."

    if not path.is_file():
        return False, "Path is not a file."

    size_bytes = path.stat().st_size
    if size_bytes == 0:
        return False, "File is empty."

    size_mb = size_bytes / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        return False, f"File exceeds {MAX_FILE_SIZE_MB} MB limit."

    try:
        with open(file_path, "rb") as handle:
            header = handle.read(5)
            if header != PDF_MAGIC:
                return False, "File is not a valid PDF (missing %PDF- header)."
    except Exception as exc:
        return False, f"Could not read file: {exc}"

    return True, "Valid PDF."


def check_password_strength(password: str) -> Dict:
    """
    Evaluate password strength using zxcvbn.
    Returns a dict with score (0-4), label, color hex, and feedback text.
    """
    if not password:
        return {
            "score": 0,
            "label": "Empty",
            "color": "#cccccc",
            "feedback": "Enter a password.",
        }

    result = zxcvbn(password)
    score = result["score"]

    labels = {
        0: ("Very Weak", "#d32f2f"),
        1: ("Weak", "#f57c00"),
        2: ("Fair", "#fbc02d"),
        3: ("Strong", "#689f38"),
        4: ("Very Strong", "#388e3c"),
    }
    label, color = labels[score]

    feedback = ""
    if result["feedback"].get("warning"):
        feedback = result["feedback"]["warning"]
    elif result["feedback"].get("suggestions"):
        feedback = result["feedback"]["suggestions"][0]
    else:
        crack = result["crack_times_display"]["offline_slow_hashing_1e4_per_second"]
        feedback = f"Estimated crack time: {crack}"

    return {
        "score": score,
        "label": label,
        "color": color,
        "feedback": feedback,
    }
