"""
Root Streamlit entry point for Streamlit Cloud, Render, and Docker.

Configure main file path as `streamlit_app.py` in deployment dashboards.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"

for path in (str(ROOT), str(SRC)):
    if path not in sys.path:
        sys.path.insert(0, path)


def _drop_stale_app_modules() -> None:
    """Drop cached app code only when a prior hot-reload left an incomplete module."""
    session_mod = sys.modules.get("business_data_formatter.app.session_manager")
    if session_mod is not None and not hasattr(session_mod, "get_upload_error"):
        for name in list(sys.modules):
            if name == "business_data_formatter" or name.startswith("business_data_formatter."):
                del sys.modules[name]


_drop_stale_app_modules()

from business_data_formatter.app.main import main

if __name__ == "__main__":
    main()
