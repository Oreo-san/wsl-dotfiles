"""Install apt packages and pip packages in WSL."""

# ── Package lists ─────────────────────────────────────────────────────────────
# To extend this setup with more tools, add entries to either list below.

APT_PACKAGES = [
    # ── Shell ─────────────────────────────────────────────────────────────────
    "fish",                 # main shell
    "tmux",                 # terminal multiplexer
    "git",                  # version control
    "curl",
    "wget",
    "unzip",

    # ── Fuzzy finder + preview tools (required by fzf.fish plugin) ───────────
    "fzf",
    "bat",                  # better cat; Ubuntu installs as 'batcat'
    "fd-find",              # fast find; Ubuntu installs as 'fdfind'

    # ── Greeting tools ────────────────────────────────────────────────────────
    "fortune-mod",          # random quotes
    "cowsay",               # ASCII cow

    # ── Python ────────────────────────────────────────────────────────────────
    "python3",
    "python3-pip",

    # ── Developer tools ───────────────────────────────────────────────────────
    "ripgrep",              # fast grep (rg)
    "build-essential",      # gcc, make, etc.
    "jq",                   # JSON processor
    "htop",                 # process viewer

    # ── Add more apt packages here ─────────────────────────────────────────────
]

PIP_PACKAGES = [
    "gcalcli",              # Google Calendar CLI

    # ── Add more pip packages here ─────────────────────────────────────────────
]


class PackagesSetup:
    def __init__(self, log, wsl):
        self.log = log
        self.wsl = wsl

    def run(self) -> None:
        self._apt_install()
        self._create_bat_symlink()
        self._create_fd_symlink()
        self._pip_install()

    # ── apt ───────────────────────────────────────────────────────────────────

    def _apt_install(self) -> None:
        self.log.step("Updating apt package lists ...")
        self.wsl.run("sudo apt-get update -qq")

        pkgs = " ".join(APT_PACKAGES)
        self.log.step(f"Installing {len(APT_PACKAGES)} apt packages ...")
        result = self.wsl.run(
            f"DEBIAN_FRONTEND=noninteractive sudo apt-get install -y -qq {pkgs}"
        )
        if result.returncode == 0:
            self.log.success("apt packages installed")
        else:
            self.log.error("Some apt packages may have failed — check the output above")

    def _create_bat_symlink(self) -> None:
        """Ubuntu names the binary 'batcat'; create a 'bat' symlink for fzf.fish."""
        self.wsl.run(
            "command -v bat  >/dev/null 2>&1 || "
            "{ mkdir -p ~/.local/bin && ln -sf \"$(which batcat)\" ~/.local/bin/bat; }"
        )
        self.log.success("bat symlink ready")

    def _create_fd_symlink(self) -> None:
        """Ubuntu names the binary 'fdfind'; create a 'fd' symlink for fzf.fish."""
        self.wsl.run(
            "command -v fd   >/dev/null 2>&1 || "
            "{ mkdir -p ~/.local/bin && ln -sf \"$(which fdfind)\" ~/.local/bin/fd; }"
        )
        self.log.success("fd symlink ready")

    # ── pip ───────────────────────────────────────────────────────────────────

    def _pip_install(self) -> None:
        if not PIP_PACKAGES:
            return

        pkgs = " ".join(PIP_PACKAGES)
        self.log.step(f"Installing pip packages: {pkgs} ...")
        result = self.wsl.run(f"pip3 install --user --quiet {pkgs}")
        if result.returncode == 0:
            self.log.success("pip packages installed")
        else:
            self.log.warn("Some pip packages may have failed — run 'pip3 install --user gcalcli' manually")
