from __future__ import annotations

import os
from typing import Optional

import streamlit.components.v1 as components


_COMPONENT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geolocation_component")
_geolocation_component = components.declare_component(
    "logisai_geolocation",
    path=_COMPONENT_DIR,
)


def geolocation_watch(
    key: str = "logisai_geolocation",
    default: Optional[dict] = None,
) -> Optional[dict]:
    """Komponen GPS berbasis navigator.geolocation.watchPosition.

    Nilai dikirim ke Streamlit setiap ada posisi baru (dibatasi ±5 detik) dan
    memicu rerun pada fragment pemanggil. Komponen ini memakai protocol
    Streamlit Component v1 sehingga tidak memerlukan build frontend.
    """
    return _geolocation_component(key=key, default=default)
