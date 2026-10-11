from __future__ import annotations

import hmac
import os
from typing import Optional, Tuple


def get_default_users() -> dict[str, Tuple[str, str, str]]:
    """
    Returns mapping: username -> (password, role, display_name)
    """
    admin_user = os.getenv("LOGISAI_ADMIN_USERNAME", "admin")
    admin_pwd = os.getenv("LOGISAI_ADMIN_PASSWORD", "password123")

    courier_user = os.getenv("LOGISAI_COURIER_USERNAME", "kurir01")
    courier_pwd = os.getenv("LOGISAI_COURIER_PASSWORD", "courier123")

    return {
        admin_user: (admin_pwd, "admin", "Admin Dispatcher"),
        courier_user: (courier_pwd, "courier", "Kurir 01 (Lapangan)"),
        "kurir02": ("courier123", "courier", "Kurir 02 (Lapangan)"),
        "kurir03": ("courier123", "courier", "Kurir 03 (Lapangan)"),
    }


def authenticate_user(username: str, password: str) -> Optional[dict[str, str]]:
    users = get_default_users()
    user_info = users.get(username)
    if not user_info:
        return None

    expected_pwd, role, display_name = user_info
    if hmac.compare_digest(expected_pwd, password):
        return {
            "username": username,
            "role": role,
            "display_name": display_name,
        }
    return None
