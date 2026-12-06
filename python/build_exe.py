"""Build a portable Windows exe: dist/MediaStego-<version>.exe

Run from the project root with the venv (needs PyInstaller):
    .venv\\Scripts\\python.exe python\\build_exe.py
The version is read from android/app/build.gradle(.kts), so both apps match.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = ROOT / "build"
DIST = ROOT / "dist"
ICON = BUILD / "icon.ico"


def app_version() -> str:
    for name in ("build.gradle.kts", "build.gradle"):
        gradle = ROOT / "android" / "app" / name
        if gradle.exists():
            match = re.search(r'versionName\s*=?\s*"([^"]+)"', gradle.read_text(encoding="utf-8"))
            if match:
                return match.group(1)
    return "dev"


def draw_icon(size: int = 256) -> Image.Image:
    """Same picture as the Android launcher icon (ic_launcher_fg.xml on ic_bg)."""
    big = 1080
    k = big / 108
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((4 * k, 4 * k, big - 4 * k, big - 4 * k), radius=20 * k, fill="#1C2116")
    # Scale the 108dp foreground up a little: the adaptive icon crops its edges.
    s, off = 1.25, -13.5

    def rect(x, y, w, h, color):
        d.rectangle(((x * s + off) * k, (y * s + off) * k, ((x + w) * s + off) * k, ((y + h) * s + off) * k), fill=color)

    rect(28, 46, 7, 16, "#E4A04A")
    rect(39, 36, 7, 36, "#E4A04A")
    rect(50, 26, 7, 56, "#F4F1E6")
    rect(61, 34, 7, 40, "#E4A04A")
    rect(72, 44, 7, 20, "#E4A04A")
    rect(39, 86, 30, 4, "#9CB089")
    return img.resize((size, size), Image.LANCZOS)


def main() -> int:
    BUILD.mkdir(exist_ok=True)
    draw_icon(256).save(ICON, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    name = f"MediaStego-{app_version()}"
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onefile", "--windowed",
        "--name", name,
        "--icon", str(ICON),
        "--paths", str(HERE),
        "--distpath", str(DIST),
        "--workpath", str(BUILD),
        "--specpath", str(BUILD),
        "--exclude-module", "matplotlib",
        "--exclude-module", "scipy",
        "--exclude-module", "pandas",
        "--exclude-module", "IPython",
        "--exclude-module", "pytest",
        str(HERE / "app.py"),
    ]
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode:
        return result.returncode
    exe = DIST / f"{name}.exe"
    print("built:", exe, f"{exe.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
