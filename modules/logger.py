"""Colored terminal output helper for setup scripts."""

import sys


class Logger:
    # ANSI codes
    _RED    = "\033[0;31m"
    _GREEN  = "\033[0;32m"
    _YELLOW = "\033[1;33m"
    _CYAN   = "\033[0;36m"
    _BLUE   = "\033[0;34m"
    _BOLD   = "\033[1m"
    _RESET  = "\033[0m"

    def _c(self, color: str, msg: str) -> str:
        return f"{color}{msg}{self._RESET}"

    def banner(self, msg: str) -> None:
        bar = "=" * 62
        print(f"\n{self._c(self._CYAN + self._BOLD, bar)}")
        print(f"{self._c(self._CYAN + self._BOLD, f'  {msg}')}")
        print(f"{self._c(self._CYAN + self._BOLD, bar)}\n")

    def section(self, msg: str) -> None:
        print(f"\n{self._c(self._BLUE + self._BOLD, f'── {msg} ──────────────────────────────────────────────────────────')[:70]}")

    def info(self, msg: str) -> None:
        print(f"  {msg}")

    def success(self, msg: str) -> None:
        print(f"  {self._c(self._GREEN, '✓')} {msg}")

    def warn(self, msg: str) -> None:
        print(f"  {self._c(self._YELLOW, '⚠')} {msg}")

    def error(self, msg: str) -> None:
        print(f"  {self._c(self._RED, '✗')} {msg}", file=sys.stderr)

    def step(self, msg: str) -> None:
        print(f"  {self._c(self._CYAN, '→')} {msg}")
