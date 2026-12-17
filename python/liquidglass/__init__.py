"""Liquid glass for PySide6 apps. On Windows the native Direct3D 11 backend (lgwin.dll) is used, elsewhere the OpenGL backend.

    from liquidglass import attach, Glass
    glass = attach(window)
"""
from liquidglass_qt import MATERIALS, Glass, GlassController, attach
from liquidglass_win import available as native_available

__version__ = "0.5.1"
__all__ = ["MATERIALS", "Glass", "GlassController", "attach", "native_available"]
