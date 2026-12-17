"""Tashqi oyna (Windows Terminal) ORQASIGA suyuq shisha qo'yadi: oynaning fon rangi shaffof bo'lsa, ostida orqadagi hamma narsa xira va sinib ko'rinadi.
Matn terminalning o'zida qoladi. Foydalanish:
    python glass_window.py                # "Glass" profilli yangi Windows Terminal oynasini ochadi va shisha ulaydi (oyna yopilsa skript tugaydi)
    python glass_window.py --hwnd 0x1234  # mavjud oynaga ulaydi (oyna fon rangi shaffof bo'lishi kerak)
    python glass_window.py --undo         # "Glass" profilini o'chiradi (sozlamalar zaxirasi qoladi)
"""
import argparse
import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
import time
from ctypes import wintypes as w
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import liquidglass_win as lw

GLASS_GUID = "{c0a5e5a0-6f1a-4c52-9a0e-5b1a5f6c1a01}"
PROFILE = {
    "guid": GLASS_GUID, "name": "Glass", "hidden": False,
    "commandline": "%SystemRoot%\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
    "useAcrylic": False, "opacity": 18, "padding": "10",
}
user32 = ctypes.windll.user32


def settings_path() -> Path:
    base = Path(os.environ["LOCALAPPDATA"]) / "Packages"
    for d in base.glob("Microsoft.WindowsTerminal_*"):
        p = d / "LocalState" / "settings.json"
        if p.exists():
            return p
    raise SystemExit("Windows Terminal settings.json topilmadi")


def load_settings(p: Path) -> dict:
    txt = p.read_text(encoding="utf-8-sig")
    txt = re.sub(r"^\s*//.*$", "", txt, flags=re.M)   # Windows Terminal izohlarga ruxsat beradi
    return json.loads(txt)


def ensure_profile(opacity: int):
    p = settings_path()
    bak = p.with_name(p.name + ".bak-liquidglass")
    if not bak.exists():
        shutil.copy2(p, bak)   # birinchi o'zgartirishdan oldingi asl nusxa
    data = load_settings(p)
    lst = data["profiles"]["list"]
    prof = dict(PROFILE, opacity=opacity)
    for i, e in enumerate(lst):
        if e.get("guid") == GLASS_GUID:
            lst[i] = prof
            break
    else:
        lst.append(prof)
    p.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")


def remove_profile():
    p = settings_path()
    data = load_settings(p)
    data["profiles"]["list"] = [e for e in data["profiles"]["list"] if e.get("guid") != GLASS_GUID]
    p.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")


def windows_of_class(cls: str) -> set[int]:
    out = set()

    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def cb(h, _):
        buf = ctypes.create_unicode_buffer(128)
        user32.GetClassNameW(h, buf, 128)
        if buf.value == cls and user32.IsWindowVisible(h):
            out.add(int(h))
        return True
    user32.EnumWindows(cb, 0)
    return out


def attach(hwnd: int, frost: float, edge: float, radius: float, tint):
    dll = lw._dll
    dll.lg_create_wgc.restype = ctypes.c_void_p
    dll.lg_create_wgc.argtypes = [ctypes.c_void_p, ctypes.c_int]
    dll.lg_set_autofill.argtypes = [ctypes.c_void_p] + [ctypes.c_float] * 7
    dll.lg_set.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
    dpr = user32.GetDpiForWindow(w.HWND(hwnd)) / 96.0
    h = dll.lg_create_wgc(hwnd, 1)
    q = lw.DEFAULT_PARAMS
    prm = (ctypes.c_float * 12)(q["ior"], q["thick"], q["bevel"], q["disp"], q["blur"], q["spec"], q["absorb"], q["merge"] * dpr, q["shadow"], q.get("shadow_off", 0.0), q.get("lod", 5.0), dpr)
    dll.lg_set(h, prm, 12, None, 0)
    dll.lg_set_hold.argtypes = [ctypes.c_void_p, ctypes.c_int]
    dll.lg_set_frost(h, ctypes.c_float(frost * dpr))
    dll.lg_set_edge(h, ctypes.c_float(edge * dpr))
    dll.lg_set_autofill(h, radius * dpr, lw.POPUP_BEVEL, lw.POPUP_THICK, *tint)
    return h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hwnd", type=lambda s: int(s, 0))
    ap.add_argument("--opacity", type=int, default=18, help="terminal fon shaffofligi (0-100, 100 = shaffof emas)")
    ap.add_argument("--frost", type=float, default=lw.POPUP_FROST)
    ap.add_argument("--edge", type=float, default=2.5)
    ap.add_argument("--radius", type=float, default=8.0)
    ap.add_argument("--tint", type=float, nargs=4, default=(0.02, 0.03, 0.06, 0.50), help="r g b a: matn o'qilishi uchun qorong'ilashtirish")
    ap.add_argument("--undo", action="store_true")
    a = ap.parse_args()
    if a.undo:
        remove_profile()
        print("Glass profili o'chirildi")
        return
    if not lw.available():
        raise SystemExit("lgwin.dll topilmadi (win-native\\build_dll.bat)")
    hwnd = a.hwnd
    if hwnd is None:
        ensure_profile(a.opacity)
        time.sleep(2.0)   # Windows Terminal sozlamalar faylini qayta yuklab olishi uchun
        cls = "CASCADIA_HOSTING_WINDOW_CLASS"
        before = windows_of_class(cls)
        subprocess.Popen(["wt.exe", "-w", "-1", "-p", "Glass"])
        t0 = time.time()
        while hwnd is None and time.time() - t0 < 15:
            time.sleep(0.2)
            new = windows_of_class(cls) - before
            if new:
                hwnd = next(iter(new))
        if hwnd is None:
            raise SystemExit("yangi Terminal oynasi topilmadi")
        time.sleep(0.5)
    h = attach(hwnd, a.frost, a.edge, a.radius, a.tint)
    print("shisha ulandi: hwnd=0x%x" % hwnd)
    while user32.IsWindow(w.HWND(hwnd)):
        time.sleep(0.5)
    lw._dll.lg_destroy(ctypes.c_void_p(h))


if __name__ == "__main__":
    main()
