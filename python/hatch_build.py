import os
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class LiquidGlassFiles(BuildHookInterface):
    """Puts the shared GLSL shader (and, for the Windows wheel, lgwin.dll) inside the liquidglass package.

    The shader lives in core/shaders so the web, C++ and Python versions share one source; an sdist already carries a copy.
    LIQUIDGLASS_NATIVE: "1" requires win-native/lgwin.dll (win_amd64 wheel), "0" builds the pure py3-none-any wheel
    (OpenGL backend only), unset uses the DLL when it has been built.
    """

    def initialize(self, version, build_data):
        root = Path(self.root)
        if not (root / "liquidglass" / "liquidglass.frag").exists():
            build_data["force_include"][str(root.parent / "core" / "shaders" / "liquidglass.frag")] = "liquidglass/liquidglass.frag"
        mode = os.environ.get("LIQUIDGLASS_NATIVE", "")
        if self.target_name != "wheel" or mode == "0":
            return
        dll = root.parent / "win-native" / "lgwin.dll"
        if not dll.exists():
            if mode == "1":
                raise RuntimeError("win-native/lgwin.dll not found: run win-native\build_dll.bat first")
            return
        build_data["force_include"][str(dll)] = "liquidglass/lgwin.dll"
        build_data["pure_python"] = False
        build_data["tag"] = "py3-none-win_amd64"
