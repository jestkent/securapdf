"""
Utility helpers for PDFLocker.
"""
from pathlib import Path


def get_default_output_path(input_path: str) -> str:
    """
    Generate default output path: same folder, same name with '_locked' suffix.
    Example: C:/docs/patient.pdf -> C:/docs/patient_locked.pdf
    """
    path = Path(input_path)
    return str(path.parent / f"{path.stem}_locked{path.suffix}")


def wipe_bytearray(data: bytearray) -> None:
    """Overwrite a bytearray with zero bytes. Use for password buffers."""
    for i in range(len(data)):
        data[i] = 0
