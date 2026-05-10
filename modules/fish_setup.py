"""Deploy fish config files, install fisher, and install all plugins."""

from pathlib import Path

FISH_CFG = "~/.config/fish"


class FishSetup:
    def __init__(self, log, wsl, script_dir: Path, env: dict):
        self.log        = log
        self.wsl        = wsl
        self.env        = env
        self.fish_src   = script_dir / "configs" / "fish"

    def run(self) -> None:
        self._create_config_dirs()
        self._deploy_configs()
        self._deploy_weather_env()
        self._ensure_local_bin_in_path()
        self._install_fisher()
        self._install_plugins()
        self._set_fish_as_default_shell()

    # ── Directories ───────────────────────────────────────────────────────────

    def _create_config_dirs(self) -> None:
        for sub in ("", "functions", "completions", "conf.d", "themes"):
            path = f"{FISH_CFG}/{sub}" if sub else FISH_CFG
            self.wsl.mkdir(path)

    # ── Config deployment ─────────────────────────────────────────────────────

    def _deploy_configs(self) -> None:
        self.log.step("Deploying fish config files ...")
        username = self.wsl.username

        # ── Root-level files ──────────────────────────────────────────────────
        for name in ("config.fish", "fish_plugins"):
            src = self.fish_src / name
            if src.exists():
                self.wsl.copy_file(src, f"{FISH_CFG}/{name}")

        # ── fish_variables: replace hardcoded /home/om paths ─────────────────
        fv_src = self.fish_src / "fish_variables"
        if fv_src.exists():
            content = fv_src.read_text(encoding="utf-8")
            # Replace old username path with actual username on this machine
            content = content.replace("/home/om", f"/home/{username}")
            self.wsl.write_text(f"{FISH_CFG}/fish_variables", content)

        # ── get_weather.py ────────────────────────────────────────────────────
        gw_src = self.fish_src / "get_weather.py"
        if gw_src.exists():
            self.wsl.copy_file(gw_src, f"{FISH_CFG}/get_weather.py")
            self.wsl.run("chmod +x ~/.config/fish/get_weather.py")

        # ── functions/ ────────────────────────────────────────────────────────
        funcs_dir = self.fish_src / "functions"
        if funcs_dir.exists():
            for f in funcs_dir.iterdir():
                if f.is_file() and f.suffix == ".fish":
                    self.wsl.copy_file(f, f"{FISH_CFG}/functions/{f.name}")

        # ── completions/ ──────────────────────────────────────────────────────
        completions_dir = self.fish_src / "completions"
        if completions_dir.exists():
            for f in completions_dir.iterdir():
                if f.is_file() and f.suffix == ".fish":
                    self.wsl.copy_file(f, f"{FISH_CFG}/completions/{f.name}")

        # ── themes/ ───────────────────────────────────────────────────────────
        themes_dir = self.fish_src / "themes"
        if themes_dir.exists():
            for f in themes_dir.iterdir():
                if f.is_file():
                    self.wsl.copy_file(f, f"{FISH_CFG}/themes/{f.name}")

        self.log.success("Fish config files deployed")

    # ── Weather env file ──────────────────────────────────────────────────────

    def _deploy_weather_env(self) -> None:
        """Write ~/.config/fish/weather.env with the OpenWeatherMap key."""
        api_key = self.env.get("OPENWEATHERMAP_API_KEY", "")
        if not api_key:
            self.log.warn(
                "OPENWEATHERMAP_API_KEY not set in .env\n"
                "  Weather in the fish greeting will show 'Sensor Offline'.\n"
                "  Add the key to .env and re-run:  python setup.py --only fish"
            )

        self.wsl.write_text(
            f"{FISH_CFG}/weather.env",
            f"OPENWEATHERMAP_API_KEY={api_key}\n",
        )
        # Restrict permissions — it's a credential file
        self.wsl.run("chmod 600 ~/.config/fish/weather.env")
        self.log.success("weather.env deployed")

    # ── PATH ──────────────────────────────────────────────────────────────────

    def _ensure_local_bin_in_path(self) -> None:
        """Append fish_add_path to config.fish if ~/.local/bin isn't already there."""
        existing = self.wsl.check_output("cat ~/.config/fish/config.fish 2>/dev/null || echo ''")
        if "local/bin" not in existing:
            addition = (
                "\n"
                "# Local binaries (bat, fd symlinks, gcalcli, pip-installed tools)\n"
                "fish_add_path ~/.local/bin\n"
            )
            self.wsl.run(f"printf %s {addition!r} >> ~/.config/fish/config.fish")
        self.log.success("~/.local/bin added to fish PATH")

    # ── Fisher ────────────────────────────────────────────────────────────────

    def _install_fisher(self) -> None:
        self.log.step("Installing fisher (plugin manager) ...")
        result = self.wsl.run(
            "fish -c '"
            "curl -sL https://raw.githubusercontent.com/jorgebucaran/fisher/main/functions/fisher.fish"
            " | source && fisher install jorgebucaran/fisher"
            "'"
        )
        if result.returncode == 0:
            self.log.success("fisher installed")
        else:
            self.log.error("fisher installation failed — plugins will not be installed")

    def _install_plugins(self) -> None:
        self.log.step("Installing fish plugins via fisher (may take a minute) ...")
        # 'fisher update' reads fish_plugins and installs / updates everything
        result = self.wsl.run("fish -c 'fisher update'")
        if result.returncode == 0:
            self.log.success("Fish plugins installed")
        else:
            self.log.warn(
                "Some fish plugins may have failed.\n"
                "  Open fish and run:  fisher update"
            )

    # ── Default shell ─────────────────────────────────────────────────────────

    def _set_fish_as_default_shell(self) -> None:
        self.log.step("Setting fish as the default login shell ...")
        # Register fish in /etc/shells if not already there
        self.wsl.run(
            "grep -qxF \"$(command -v fish)\" /etc/shells || "
            "echo \"$(command -v fish)\" | sudo tee -a /etc/shells > /dev/null"
        )
        self.wsl.run(f"sudo chsh -s \"$(command -v fish)\" {self.wsl.username}")
        self.log.success("fish is now the default shell")
