"""Helper for running commands in WSL and transferring files via the \\wsl$ share."""

import subprocess
import shutil
from pathlib import Path
from typing import Optional


class WSLRunner:
    def __init__(self, log, distro: Optional[str] = None):
        self.log      = log
        self.distro   = distro or self._detect_distro()
        self.username = self._detect_username()
        self.wsl_home = Path(f"\\\\wsl$\\{self.distro}\\home\\{self.username}")
        log.success(f"WSL distro: {self.distro!r}  user: {self.username!r}")

    # ── Detection ─────────────────────────────────────────────────────────────

    def _detect_distro(self) -> str:
        """Return the default WSL distribution name."""
        # wsl --list --quiet outputs UTF-16-LE on Windows
        for encoding in ("utf-16-le", "utf-8", "utf-8-sig"):
            try:
                result = subprocess.run(
                    ["wsl", "--list", "--quiet"],
                    capture_output=True,
                    encoding=encoding,
                )
                lines = [l.strip() for l in result.stdout.splitlines() if l.strip()]
                if lines:
                    # Prefer a Ubuntu variant
                    for name in lines:
                        if "ubuntu" in name.lower():
                            return name
                    return lines[0]
            except (UnicodeDecodeError, ValueError):
                continue

        self.log.warn("Could not detect WSL distro; defaulting to 'Ubuntu'")
        return "Ubuntu"

    def _detect_username(self) -> str:
        result = subprocess.run(
            ["wsl", "-d", self.distro, "--", "whoami"],
            capture_output=True,
            text=True,
        )
        name = result.stdout.strip()
        if not name:
            self.log.warn("Could not detect WSL username; defaulting to 'user'")
            return "user"
        return name

    # ── Command execution ─────────────────────────────────────────────────────

    def run(
        self,
        cmd: str,
        check: bool = False,
        capture: bool = False,
    ) -> subprocess.CompletedProcess:
        """Run a bash command inside WSL and return the CompletedProcess."""
        proc = subprocess.run(
            ["wsl", "-d", self.distro, "--", "bash", "-c", cmd],
            capture_output=capture,
            text=True,
        )
        if check and proc.returncode != 0:
            raise RuntimeError(
                f"WSL command failed (exit {proc.returncode}):\n"
                f"  CMD : {cmd}\n"
                f"  ERR : {proc.stderr or '(no stderr)'}"
            )
        return proc

    def check_output(self, cmd: str) -> str:
        """Run a command and return stripped stdout (empty string on failure)."""
        result = self.run(cmd, capture=True)
        return result.stdout.strip()

    # ── File operations via \\wsl$ share ──────────────────────────────────────

    def _win_path(self, wsl_path: str) -> Path:
        """Convert a WSL path (~/... or /home/user/...) to a Windows UNC path."""
        abs_path = wsl_path.replace("~", f"/home/{self.username}")
        return Path(f"\\\\wsl$\\{self.distro}{abs_path}")

    def write_text(self, wsl_path: str, content: str) -> None:
        """Write a text file directly into WSL via the \\wsl$ share."""
        win_path = self._win_path(wsl_path)
        win_path.parent.mkdir(parents=True, exist_ok=True)
        win_path.write_text(content, encoding="utf-8")

    def copy_file(self, src: Path, wsl_dest: str) -> None:
        """Copy a host file into WSL via the \\wsl$ share."""
        win_path = self._win_path(wsl_dest)
        win_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, win_path)

    def copy_dir(self, src: Path, wsl_dest: str) -> None:
        """Recursively copy a host directory into WSL (merges if dest exists)."""
        win_path = self._win_path(wsl_dest)
        win_path.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, win_path, dirs_exist_ok=True)

    def path_exists(self, wsl_path: str) -> bool:
        result = self.run(f"test -e {wsl_path!r} && echo yes || echo no", capture=True)
        return result.stdout.strip() == "yes"

    def mkdir(self, wsl_path: str) -> None:
        self.run(f"mkdir -p {wsl_path!r}")
