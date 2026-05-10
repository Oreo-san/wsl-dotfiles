"""Install Alacritty on Windows and deploy the config file."""

import os
import json
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

# Alacritty stores its config under %APPDATA%\Roaming\alacritty\ on Windows
_APPDATA          = Path(os.environ.get("APPDATA", ""))
ALACRITTY_CFG_DIR  = _APPDATA / "alacritty"
ALACRITTY_CFG_FILE = ALACRITTY_CFG_DIR / "alacritty.toml"

GITHUB_API = "https://api.github.com/repos/alacritty/alacritty/releases/latest"


class AlacrittySetup:
    def __init__(self, log, script_dir: Path):
        self.log        = log
        self.config_src = script_dir / "configs" / "alacritty.toml"

    def run(self) -> None:
        self._install_alacritty()
        self._deploy_config()

    # ── Installation ──────────────────────────────────────────────────────────

    def _install_alacritty(self) -> None:
        if self._is_installed():
            self.log.success("Alacritty is already installed")
            return

        self.log.step("Installing Alacritty...")

        if self._try_winget():
            return

        self.log.warn("winget failed — falling back to GitHub release download")
        self._download_and_install()

    def _is_installed(self) -> bool:
        return shutil.which("alacritty") is not None

    def _try_winget(self) -> bool:
        result = subprocess.run(
            [
                "winget", "install",
                "--id", "Alacritty.Alacritty",
                "--silent",
                "--accept-package-agreements",
                "--accept-source-agreements",
            ],
            capture_output=False,
        )
        if result.returncode == 0:
            self.log.success("Alacritty installed via winget")
            return True
        return False

    def _download_and_install(self) -> None:
        """Download the latest Alacritty .msi from GitHub and run it silently."""
        self.log.step("Fetching latest Alacritty release info from GitHub...")
        try:
            with urllib.request.urlopen(GITHUB_API, timeout=15) as resp:
                release = json.loads(resp.read())
        except Exception as e:
            self.log.error(f"GitHub API request failed: {e}")
            return

        msi_url = self._find_msi_asset(release)
        if not msi_url:
            self.log.error("No .msi asset found in the latest Alacritty release.")
            self.log.info("Download manually: https://github.com/alacritty/alacritty/releases")
            return

        self.log.step(f"Downloading {msi_url.split('/')[-1]} ...")
        with tempfile.NamedTemporaryFile(suffix=".msi", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            urllib.request.urlretrieve(msi_url, tmp_path)
            self.log.step("Running silent installer ...")
            result = subprocess.run(
                ["msiexec", "/i", tmp_path, "/quiet", "/norestart"],
            )
            if result.returncode == 0:
                self.log.success("Alacritty installed")
            else:
                self.log.error(f"Installer exited with code {result.returncode}")
        finally:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

    @staticmethod
    def _find_msi_asset(release: dict) -> str:
        """Return the browser_download_url of the first .msi asset."""
        assets = release.get("assets", [])
        # Prefer named windows installer first
        for asset in assets:
            name = asset["name"].lower()
            if name.endswith(".msi") and "windows" in name:
                return asset["browser_download_url"]
        # Any .msi
        for asset in assets:
            if asset["name"].lower().endswith(".msi"):
                return asset["browser_download_url"]
        return ""

    # ── Config deployment ─────────────────────────────────────────────────────

    def _deploy_config(self) -> None:
        ALACRITTY_CFG_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.config_src, ALACRITTY_CFG_FILE)
        self.log.success(f"Config written → {ALACRITTY_CFG_FILE}")
