"""
Unit tests for PDFLocker crypto module.
Run with: python -m pytest tests/
"""
import os
import sys
import tempfile
from pathlib import Path

import pikepdf
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from crypto import compute_sha256, encrypt_pdf, verify_encrypted
from validators import check_password_strength, is_valid_pdf


@pytest.fixture
def sample_pdf(tmp_path):
    """Create a minimal valid PDF for testing."""
    path = tmp_path / "sample.pdf"
    pdf = pikepdf.Pdf.new()
    pdf.add_blank_page(page_size=(612, 792))
    pdf.save(str(path))
    return str(path)


def test_encrypt_aes256_succeeds(sample_pdf, tmp_path):
    output = str(tmp_path / "out.pdf")
    success, msg = encrypt_pdf(sample_pdf, output, "StrongPassword123!", aes_256=True)
    assert success
    assert Path(output).exists()


def test_encrypt_aes128_succeeds(sample_pdf, tmp_path):
    output = str(tmp_path / "out.pdf")
    success, msg = encrypt_pdf(sample_pdf, output, "StrongPassword123!", aes_256=False)
    assert success


def test_verify_with_correct_password(sample_pdf, tmp_path):
    output = str(tmp_path / "out.pdf")
    encrypt_pdf(sample_pdf, output, "MyPassword")
    assert verify_encrypted(output, "MyPassword") is True


def test_verify_with_wrong_password(sample_pdf, tmp_path):
    output = str(tmp_path / "out.pdf")
    encrypt_pdf(sample_pdf, output, "MyPassword")
    assert verify_encrypted(output, "WrongPassword") is False


def test_already_encrypted_is_detected(sample_pdf, tmp_path):
    encrypted = str(tmp_path / "enc.pdf")
    encrypt_pdf(sample_pdf, encrypted, "first")

    double = str(tmp_path / "double.pdf")
    success, msg = encrypt_pdf(encrypted, double, "second")
    assert not success
    assert "already encrypted" in msg.lower()


def test_missing_input_file():
    success, msg = encrypt_pdf("/nonexistent.pdf", "/tmp/x.pdf", "pass")
    assert not success


def test_compute_sha256_is_stable(sample_pdf):
    h1 = compute_sha256(sample_pdf)
    h2 = compute_sha256(sample_pdf)
    assert h1 == h2
    assert len(h1) == 64


def test_is_valid_pdf_accepts_real_pdf(sample_pdf):
    valid, _ = is_valid_pdf(sample_pdf)
    assert valid


def test_is_valid_pdf_rejects_non_pdf(tmp_path):
    fake = tmp_path / "fake.pdf"
    fake.write_bytes(b"not a pdf at all")
    valid, _ = is_valid_pdf(str(fake))
    assert not valid


def test_is_valid_pdf_rejects_empty(tmp_path):
    empty = tmp_path / "empty.pdf"
    empty.write_bytes(b"")
    valid, _ = is_valid_pdf(str(empty))
    assert not valid


def test_password_strength_weak_passwords_score_low():
    for weak in ["", "abc", "password", "12345678"]:
        r = check_password_strength(weak)
        assert r["score"] <= 1, f"{weak!r} should be weak"


def test_password_strength_strong_passwords_score_high():
    for strong in ["Tr0ub4dor&3", "correct horse battery staple"]:
        r = check_password_strength(strong)
        assert r["score"] >= 3, f"{strong!r} should be strong"
