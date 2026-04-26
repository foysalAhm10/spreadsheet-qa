from pathlib import Path


ALLOWED_EXTENSIONS = {".csv", ".xls", ".xlsx"}


def validate_file(uploaded_file, max_mb: int) -> None:
    """Validate an uploaded CSV or Excel file."""
    if uploaded_file is None:
        raise ValueError("No file was uploaded.")

    extension = Path(uploaded_file.name).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise ValueError(f"Unsupported file type. Please upload one of: {allowed}.")

    max_bytes = int(max_mb) * 1024 * 1024
    size = getattr(uploaded_file, "size", None)
    if size is None:
        current_position = uploaded_file.tell()
        uploaded_file.seek(0, 2)
        size = uploaded_file.tell()
        uploaded_file.seek(current_position)

    if size > max_bytes:
        raise ValueError(f"File is too large. Maximum size is {max_mb} MB.")
