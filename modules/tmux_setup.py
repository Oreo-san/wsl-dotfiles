"""Deploy tmux config + cheatsheet and install TPM + Dracula plugin."""

from pathlib import Path


class TmuxSetup:
    def __init__(self, log, wsl, script_dir: Path):
        self.log     = log
        self.wsl     = wsl
        self.configs = script_dir / "configs"

    def run(self) -> None:
        self._backup_existing_config()
        self._deploy_tmux_conf()
        self._deploy_cheatsheet()
        self._install_tpm()
        self._install_plugins()

    # ── Backup ────────────────────────────────────────────────────────────────

    def _backup_existing_config(self) -> None:
        if self.wsl.path_exists("~/.tmux.conf"):
            self.wsl.run(
                "cp ~/.tmux.conf ~/.tmux.conf.backup.$(date +%Y%m%d_%H%M%S)"
            )
            self.log.warn("Existing ~/.tmux.conf backed up")

    # ── Config files ─────────────────────────────────────────────────────────

    def _deploy_tmux_conf(self) -> None:
        self.log.step("Deploying tmux.conf ...")
        self.wsl.copy_file(self.configs / "tmux.conf", "~/.tmux.conf")
        self.log.success("~/.tmux.conf deployed")

    def _deploy_cheatsheet(self) -> None:
        self.wsl.copy_file(self.configs / "cheatsheet.sh", "~/.tmux_cheatsheet.sh")
        self.wsl.run("chmod +x ~/.tmux_cheatsheet.sh")
        self.log.success("~/.tmux_cheatsheet.sh deployed")

    # ── TPM ──────────────────────────────────────────────────────────────────

    def _install_tpm(self) -> None:
        tpm_dir = "~/.tmux/plugins/tpm"
        if self.wsl.path_exists(f"{tpm_dir}/.git"):
            self.log.success("TPM already installed")
            return

        self.log.step("Installing TPM (Tmux Plugin Manager) ...")
        result = self.wsl.run(
            "mkdir -p ~/.tmux/plugins && "
            "git clone --depth=1 https://github.com/tmux-plugins/tpm ~/.tmux/plugins/tpm"
        )
        if result.returncode == 0:
            self.log.success("TPM installed")
        else:
            self.log.error("TPM clone failed — tmux Dracula theme will not be applied automatically")

    def _install_plugins(self) -> None:
        self.log.step("Installing tmux plugins (Dracula theme) ...")
        # Run TPM's headless install — must unset TMUX env var
        result = self.wsl.run(
            "env -u TMUX ~/.tmux/plugins/tpm/bin/install_plugins 2>&1"
        )
        if result.returncode == 0:
            self.log.success("Dracula theme installed")
        else:
            self.log.warn(
                "TPM plugin install may have failed.\n"
                "  Open tmux and press Ctrl+Space then I to install manually."
            )
