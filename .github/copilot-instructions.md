# Copilot Instructions

## What This Repo Is

A Python setup script that provisions a Windows + WSL Ubuntu dev environment from scratch. It runs **on Windows** (not inside WSL) and configures two sides:

- **Windows-side**: Installs Alacritty (terminal) via winget or GitHub release MSI, installs CodeNewRoman Nerd Font
- **WSL-side**: Sets timezone, installs apt/pip packages, deploys fish shell config (with greeting, weather, gcalcli), deploys tmux config

## Running the Setup

```bash
# Full setup — run from Windows, from the repo root
python setup.py

# Run a single step only
python setup.py --only alacritty
python setup.py --only fonts
python setup.py --only timezone
python setup.py --only packages
python setup.py --only fish
python setup.py --only tmux

# Skip flags
python setup.py --skip-alacritty
python setup.py --skip-fonts
python setup.py --skip-wsl
```

Requires Python 3.8+. Before running, copy `.env.example` → `.env` and fill in `OPENWEATHERMAP_API_KEY`.

## Repo Layout

```
setup.py              # entry point
modules/              # one class per setup concern
configs/
  alacritty.toml      # deployed to %APPDATA%\Roaming\alacritty\
  tmux.conf           # deployed to ~/.tmux.conf in WSL
  cheatsheet.sh       # deployed to ~/.tmux_cheatsheet.sh in WSL
  fish/               # mirrors ~/.config/fish/ — deployed verbatim
    config.fish
    fish_plugins
    fish_variables    # contains /home/om paths — rewritten at deploy time
    get_weather.py    # IP-geolocated weather + AQI (ip-api.com + OpenWeatherMap)
    functions/
      fish_greeting.fish
    completions/
      copilot.fish
    themes/
      Dracula Official.theme
.env.example          # copy to .env; never commit .env
```

## Module Pattern

Every module in `modules/` is a class with:
- `__init__(self, log, [wsl], [script_dir], [env])` — receives shared deps injected by `setup.py`
- `run(self) -> None` — executes the full setup for that concern, calling private `_` methods

```python
class FooSetup:
    def __init__(self, log, wsl, script_dir: Path):
        self.log = log
        self.wsl = wsl

    def run(self) -> None:
        self._step_one()
        self._step_two()
```

## Key Shared Dependencies

**`Logger`** (`modules/logger.py`) — colored terminal output. Always use these instead of `print()`:
| Method | Output |
|--------|--------|
| `log.banner(msg)` | cyan bold section header |
| `log.section(msg)` | blue bold step divider |
| `log.step(msg)` | cyan `→` in progress |
| `log.success(msg)` | green `✓` done |
| `log.warn(msg)` | yellow `⚠` non-fatal |
| `log.error(msg)` | red `✗` to stderr |
| `log.info(msg)` | plain text |

**`WSLRunner`** (`modules/wsl_runner.py`) — all Windows↔WSL interaction goes through this:
| Method | Purpose |
|--------|---------|
| `wsl.run(cmd, check, capture)` | run bash in WSL via `wsl -d <distro> -- bash -c` |
| `wsl.check_output(cmd)` | run and return stripped stdout |
| `wsl.write_text(wsl_path, content)` | write file into WSL via `\\wsl$` share |
| `wsl.copy_file(src, wsl_dest)` | copy Windows file into WSL via `\\wsl$` |
| `wsl.copy_dir(src, wsl_dest)` | recursively copy directory into WSL |
| `wsl.path_exists(wsl_path)` | check if path exists in WSL |
| `wsl.mkdir(wsl_path)` | create directory in WSL |
| `wsl.username` / `wsl.distro` | auto-detected at construction |

**`env_loader`** — reads `.env` into a plain `dict`. Does **not** mutate `os.environ`. Access values with `env.get("KEY", "")`. Never log the values, only counts.

## Key Conventions

### Adding Packages
Edit the module-level lists at the top of `modules/packages_setup.py` — `run()` picks them up automatically:
```python
APT_PACKAGES = ["fish", "tmux", ...]   # apt-get packages
PIP_PACKAGES = ["gcalcli", ...]        # pip3 --user packages
```

### Fish Config Files
`configs/fish/` mirrors `~/.config/fish/`. `FishSetup` copies each subdirectory in order:
- `functions/*.fish` → custom fish functions (e.g. `fish_greeting.fish`)
- `completions/*.fish` → tab completions (e.g. `copilot.fish`)
- `themes/` → color themes
- `get_weather.py` → deployed to `~/.config/fish/get_weather.py`; called by the fish greeting; caches IP geolocation at `~/.cache/fish_location.json` for 1 hour

`fish_variables` contains hardcoded `/home/om` paths — `FishSetup._deploy_configs()` rewrites them to the real username before copying.

### Fish Greeting
`fish_greeting.fish` runs only outside tmux (`set -q TMUX`). It calls `get_weather.py`, pipes output through `cowsay`, then shows `gcalcli agenda` for the next 2 hours. Do not add startup side-effects inside tmux — check `set -q TMUX` first.

### fish_plugins
One plugin per line in `configs/fish/fish_plugins`. `FishSetup` runs `fisher update` to install all of them. Current plugins: `tide` (prompt), `dracula/fish`, `jethrokuan/z`, `autopair.fish`, `fzf.fish`, `nvm.fish`, `done`, `sponge`.

### Tmux Keybindings
Prefix is `Ctrl+Space`. Layout is Dota 2 themed — do not change bindings without updating `configs/cheatsheet.sh`. TPM installs headlessly via `env -u TMUX ~/.tmux/plugins/tpm/bin/install_plugins`. Requires tmux ≥ 3.2 for the popup cheatsheet (`prefix + /`).

### Ubuntu Binary Name Quirks
Ubuntu ships `bat` as `batcat` and `fd` as `fdfind`. `PackagesSetup` creates `~/.local/bin/bat` and `~/.local/bin/fd` symlinks so fzf.fish and other tools find them under standard names.

### Platform Assumptions
Runs on Windows. All Windows-only APIs (`winreg`, `winget`, `msiexec`, `powershell`, `\\wsl$` UNC paths) handle `ImportError` and subprocess failures gracefully with `log.warn`. Never refactor `env_loader` to set `os.environ` — it intentionally returns a dict to avoid polluting the process environment.
