"""
Utilitas hashing file untuk Semantic Cache.

Menggunakan SHA-256 dengan chunked reading agar RAM tidak jebol
saat melakukan hashing pada file video berukuran besar (misalnya 1GB).
"""

import hashlib


def calculate_file_hash(file_path: str, chunk_size: int = 8192) -> str | None:
    """
    Menghasilkan hash SHA-256 dari sebuah file tanpa membebani RAM.

    Args:
        file_path: Path ke file yang akan di-hash.
        chunk_size: Ukuran chunk dalam bytes (default 8KB).

    Returns:
        Hex digest SHA-256 atau None jika file tidak ditemukan.
    """
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(chunk_size), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except FileNotFoundError:
        return None


def get_file_hash(file_path: str) -> str:
    """Legacy function - backward compatible, sekarang menggunakan SHA-256."""
    result = calculate_file_hash(file_path)
    if result is None:
        raise FileNotFoundError(f"File not found: {file_path}")
    return result