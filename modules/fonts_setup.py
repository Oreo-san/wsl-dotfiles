"""Download and install CodeNewRoman Nerd Font on Windows (per-user, no admin needed)."""

import io
import json
import os
import zipfile
import urllib.request
from pathlib import Path

FONT_PACKAGE_NAME = "CodeNewRoman"
GITHUB_API        = "https://api.github.com/repos/ryanoasis/nerd-fonts/releases/latest"

# Per-user fonts directory — no admin rights required
_LOCALAPPDATA = Path(os.environ.get("LOCALAPPDATA", ""))
FONTS_DIR      = _LOCALAPPDATA / "Microsoft" / "Windows" / "Fonts"
REGISTRY_KEY   = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"


class FontsSetup:
    def __init__(self, log):
        self.log = log

    def run(self) -> None:
        if self._fonts_already_installed():
            self.log.success("CodeNewRoman Nerd Font already installed")
            return
        self._download_and_install()

    # ── Detection ─────────────────────────────────────────────────────────────

    def _fonts_already_installed(self) -> bool:
        """Return True if any CodeNewRoman Nerd Font file exists in known font dirs."""
        check_dirs = [FONTS_DIR]
        sys_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        check_dirs.append(sys_fonts)

        for d in check_dirs:
            if d.is_dir():
                for f in d.iterdir():
                    if FONT_PACKAGE_NAME in f.name:
                        return True
        return False

    # ── Download + install ────────────────────────────────────────────────────

    def _download_and_install(self) -> None:
        self.log.step("Fetching latest nerd-fonts release info ...")
        try:
            with urllib.request.urlopen(GITHUB_API, timeout=15) as resp:
                release = json.loads(resp.read())
        except Exception as e:
            self.log.error(f"Could not reach GitHub API: {e}")
            return

        zip_url = self._find_font_zip(release)
        if not zip_url:
            self.log.error(f"{FONT_PACKAGE_NAME}.zip not found in latest nerd-fonts release.")
            self.log.info(f"Download manually: https://www.nerdfonts.com/font-downloads")
            return

        self.log.step(f"Downloading {FONT_PACKAGE_NAME}.zip ...")
        try:
            with urllib.request.urlopen(zip_url, timeout=60) as resp:
                zip_bytes = resp.read()
        except Exception as e:
            self.log.error(f"Download failed: {e}")
            return

        FONTS_DIR.mkdir(parents=True, exist_ok=True)
        installed = 0

        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            for name in zf.namelist():
                if name.lower().endswith((".ttf", ".otf")):
                    dest = FONTS_DIR / Path(name).name
                    if not dest.exists():
                        dest.write_bytes(zf.read(name))
                    self._register_font(dest)
                    installed += 1

        self.log.success(f"Installed {installed} font file(s) → {FONTS_DIR}")
        self.log.info("You may need to restart Alacritty for the font to take effect.")

    @staticmethod
    def _find_font_zip(release: dict) -> str:
        for asset in release.get("assets", []):
            if asset["name"] == f"{FONT_PACKAGE_NAME}.zip":
                return asset["browser_download_url"]
        return ""

    # ── Registry ──────────────────────────────────────────────────────────────

    def _register_font(self, font_path: Path) -> None:
        """Register a font in HKCU so Windows makes it available without admin rights."""
        try:
            import winreg  # Windows-only; not available on Linux

            ext     = font_path.suffix.lower()
            suffix  = "(TrueType)" if ext == ".ttf" else "(OpenType)"
            display = f"{font_path.stem} {suffix}"

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                REGISTRY_KEY,
                0,
                winreg.KEY_SET_VALUE,
            )
            winreg.SetValueEx(key, display, 0, winreg.REG_SZ, str(font_path))
            winreg.CloseKey(key)
        except ImportError:
            self.log.warn("winreg not available — skipping registry step (not on Windows?)")
        except OSError as e:
            self.log.warn(f"Could not register font {font_path.name}: {e}")
