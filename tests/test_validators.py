from io import BytesIO

import pytest

from services.ai import sanitize
from services.validators import validate_file


class UploadedFile(BytesIO):
    def __init__(self, name: str, content: bytes):
        super().__init__(content)
        self.name = name
        self.size = len(content)


def test_valid_csv_passes_validation():
    uploaded_file = UploadedFile("data.csv", b"name,value\nAda,1\n")

    validate_file(uploaded_file, max_mb=1)


def test_exe_file_raises_value_error():
    uploaded_file = UploadedFile("malware.exe", b"not allowed")

    with pytest.raises(ValueError, match="Unsupported file type"):
        validate_file(uploaded_file, max_mb=1)


def test_oversize_file_raises_value_error():
    uploaded_file = UploadedFile("big.csv", b"x" * 2 * 1024 * 1024)

    with pytest.raises(ValueError, match="File is too large"):
        validate_file(uploaded_file, max_mb=1)


def test_prompt_with_import_raises_value_error():
    with pytest.raises(ValueError, match="disallowed token"):
        sanitize("__import__('os').system('whoami')")


def test_prompt_over_1000_chars_raises_value_error():
    with pytest.raises(ValueError, match="Prompt too long"):
        sanitize("a" * 1001)
