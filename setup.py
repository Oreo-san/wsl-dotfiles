#!/usr/bin/env python3
"""
WSL Dev Environment Setup
==========================
Run this on a fresh Windows machine with WSL Ubuntu installed.
Fill in your API keys in a .env file (copy from .env.example first).

Usage:
    python setup.py                         # Full setup
    python setup.py --skip-alacritty        # Skip Alacritty install
    python setup.py --skip-fonts            # Skip Nerd Font install
    python setup.py --skip-wsl              # Skip all WSL setup
    python setup.py --only STEP             # Run one step only

Available steps for --only:
    alacritty  fonts  timezone  packages  fish  tmux
"""

import sys
import argparse
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()

_MIN_PYTHON = (3, 8)
if sys.version_info < _MIN_PYTHON:
    sys.exit(f"Python {'.'.join(str(n) for n in _MIN_PYTHON)}+ is required.")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="WSL Dev Environment Setup",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--skip-alacritty", action="store_true", help="Skip Alacritty installation")
    p.add_argument("--skip-fonts",     action="store_true", help="Skip Nerd Font installation")
    p.add_argument("--skip-wsl",       action="store_true", help="Skip all WSL setup")
    p.add_argument(
        "--only",
        choices=["alacritty", "fonts", "timezone", "packages", "fish", "tmux"],
        metavar="STEP",
        help="Only run a specific step",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()

    from modules.logger       import Logger
    from modules.env_loader   import load_env
    from modules.wsl_runner   import WSLRunner
    from modules.alacritty_setup import AlacrittySetup
    from modules.fonts_setup     import FontsSetup
    from modules.packages_setup  import PackagesSetup
    from modules.fish_setup      import FishSetup
    from modules.tmux_setup      import TmuxSetup
    from modules.timezone_setup  import TimezoneSetup

    log = Logger()
    log.banner("WSL Dev Environment Setup")

    # Load API keys from .env (warn but continue if missing)
    env = load_env(SCRIPT_DIR / ".env", log)

    # Detect WSL distro and username once — shared across all WSL modules
    wsl = None
    if not args.skip_wsl:
        wsl = WSLRunner(log)

    only = args.only  # None means run everything

    # ── Windows-side setup ────────────────────────────────────────────────────
    if only in (None, "alacritty") and not args.skip_alacritty:
        log.section("Alacritty  (Windows)")
        AlacrittySetup(log, SCRIPT_DIR).run()

    if only in (None, "fonts") and not args.skip_fonts:
        log.section("Nerd Fonts  (Windows)")
        FontsSetup(log).run()

    # ── WSL-side setup ────────────────────────────────────────────────────────
    if not args.skip_wsl and wsl is not None:
        if only in (None, "timezone"):
            log.section("Timezone  (WSL)")
            TimezoneSetup(log, wsl).run()

        if only in (None, "packages"):
            log.section("Packages  (WSL)")
            PackagesSetup(log, wsl).run()

        if only in (None, "fish"):
            log.section("Fish Shell  (WSL)")
            FishSetup(log, wsl, SCRIPT_DIR, env).run()

        if only in (None, "tmux"):
            log.section("Tmux  (WSL)")
            TmuxSetup(log, wsl, SCRIPT_DIR).run()

    # ── Done ──────────────────────────────────────────────────────────────────
    log.banner("Setup Complete!")
    log.info("Next steps:")
    log.info("  1. Open Alacritty — it launches WSL with fish + tmux automatically")
    log.info("  2. Inside WSL, run:  gcalcli --configure")
    log.info("     Follow the browser OAuth flow to link your Google Calendar.")
    log.info("")
    log.info("API billing notes:")
    log.info("  • OpenWeatherMap — Current Weather + Air Pollution are FREE tier")
    log.info("    (60 calls/min, no credit card required for personal use)")
    log.info("  • Google Calendar API — FREE (1,000,000 queries/day quota)")
    log.info("    Enable it at: https://console.cloud.google.com/apis/library/calendar-json.googleapis.com")
    log.info("")
    log.info("Enjoy your terminal 🎉")


if __name__ == "__main__":
    main()
