"""
ImageForge entry point.

Android (Buildozer) loads the Kivy UI.
Desktop uses the Tkinter gallery unless FORCE_KIVY=1.
"""
from __future__ import annotations

import os
import sys


def _is_android() -> bool:
    if os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_ROOT"):
        return True
    try:
        from kivy.utils import platform as kv_platform  # type: ignore

        return kv_platform == "android"
    except Exception:
        return False


def main() -> None:
    force_kivy = os.environ.get("FORCE_KIVY") == "1"
    if force_kivy or _is_android():
        from app.android_ui import ImageForgeApp

        ImageForgeApp().run()
        return
    from app.desktop_ui import run

    run()


if __name__ == "__main__":
    main()
