from __future__ import annotations

import hashlib
import hmac
import os
import secrets
from functools import lru_cache
from typing import Dict, Optional, Tuple


PASSWORD_SCHEME = "pbkdf2_sha256"
DEFAULT_ITERATIONS = 120_000
DEFAULT_COURIER_COUNT = 50


def hash_password(
    password: str,
    *,
    iterations: int = DEFAULT_ITERATIONS,
    salt: Optional[bytes] = None,
) -> str:
    """Hash password dengan PBKDF2-HMAC-SHA256 dan salt acak.

    Format: pbkdf2_sha256$<iterations>$<salt_hex>$<hash_hex>
    """
    if not isinstance(password, str):
        raise TypeError("Password harus berupa string.")
    if iterations < 1:
        raise ValueError("Iterations harus lebih besar dari 0.")

    salt_bytes = salt if salt is not None else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_bytes,
        iterations,
    )
    return f"{PASSWORD_SCHEME}${iterations}${salt_bytes.hex()}${digest.hex()}"


def verify_password(password: str, stored_password: str) -> bool:
    """Verifikasi password terhadap hash PBKDF2.

    Nilai plaintext lama tetap didukung agar deployment lama tidak langsung
    terkunci, tetapi password baru selalu disimpan sebagai hash.
    """
    if not stored_password:
        return False

    if stored_password.startswith(f"{PASSWORD_SCHEME}$"):
        try:
            _scheme, iterations_text, salt_hex, expected_hex = stored_password.split("$", 3)
            iterations = int(iterations_text)
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(expected_hex)
        except (ValueError, TypeError):
            return False

        actual = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            iterations,
        )
        return hmac.compare_digest(actual, expected)

    # Backward compatibility untuk password plaintext dari env lama.
    return hmac.compare_digest(stored_password, password)


@lru_cache(maxsize=8)
def _build_default_users(
    admin_username: str,
    admin_password: str,
    courier_password: str,
    courier_count: int,
) -> Dict[str, Tuple[str, str, str]]:
    """Bangun akun demo dengan password yang sudah di-hash.

    Semua akun kurir memakai password demo yang sama, sehingga hash-nya cukup
    dihitung sekali. Hash admin dihitung terpisah.
    """
    admin_hash = hash_password(admin_password)
    courier_hash = hash_password(courier_password)

    users: Dict[str, Tuple[str, str, str]] = {
        admin_username: (admin_hash, "admin", "Admin Dispatcher"),
    }

    safe_count = max(1, min(int(courier_count), 99))
    for idx in range(1, safe_count + 1):
        username = f"kurir{idx:02d}"
        users[username] = (
            courier_hash,
            "courier",
            f"Kurir {idx:02d} (Lapangan)",
        )

    return users


def get_default_users() -> Dict[str, Tuple[str, str, str]]:
    """Mapping username -> (password_hash, role, display_name)."""
    admin_username = os.getenv("LOGISAI_ADMIN_USERNAME", "admin")
    admin_password = os.getenv("LOGISAI_ADMIN_PASSWORD", "password123")
    courier_password = os.getenv("LOGISAI_COURIER_PASSWORD", "courier123")

    try:
        courier_count = int(os.getenv("LOGISAI_COURIER_COUNT", str(DEFAULT_COURIER_COUNT)))
    except ValueError:
        courier_count = DEFAULT_COURIER_COUNT

    return _build_default_users(
        admin_username,
        admin_password,
        courier_password,
        courier_count,
    )


def authenticate_user(username: str, password: str) -> Optional[dict[str, str]]:
    users = get_default_users()
    user_info = users.get(username)
    if not user_info:
        return None

    stored_password, role, display_name = user_info
    if verify_password(password, stored_password):
        return {
            "username": username,
            "role": role,
            "display_name": display_name,
        }
    return None
