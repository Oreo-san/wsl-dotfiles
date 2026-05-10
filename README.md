# WSL Dev Environment Setup

> One-command bootstrap for a fully-configured Windows + WSL Ubuntu developer environment.

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%2B%20WSL2-informational)
![pre-commit](https://img.shields.io/badge/pre--commit-enabled-brightgreen)
![Semgrep](https://img.shields.io/badge/semgrep-enabled-blue)

---

## What You Get

| Layer | Tool | Notes |
|-------|------|-------|
| Terminal | **Alacritty** | GPU-accelerated, installed on Windows via winget |
| Font | **CodeNewRoman Nerd Font** | Per-user install, no admin required |
| Shell | **Fish** + Tide prompt | Dracula theme, smart plugins, custom greeting |
| Multiplexer | **Tmux** | Dracula theme, Dota 2 inspired keybindings |
| Greeting | Weather + Fortune + Calendar | Live AQI, `fortune | cowsay`, gcalcli agenda |
| CLI tools | ripgrep, bat, fd, fzf, jq, htop | Installed via apt, symlinked for standard names |
| Calendar | **gcalcli** | Google Calendar in the terminal |

---

## Prerequisites

| Requirement | Notes |
|-------------|-------|
| Windows 10/11 with WSL2 | Ubuntu 22.04+ recommended |
| Python 3.8+ (Windows) | For running `setup.py` |
| winget | Pre-installed on modern Windows; used for Alacritty |
| OpenWeatherMap API key | [Free tier](https://openweathermap.org/api) — 60 calls/min, no billing |
| Google Cloud project | For gcalcli calendar (free, 1M queries/day) |

---

## Quick Start

```bash
# 1. Clone the repo (on Windows)
git clone https://github.com/Oreo-san/wsl-dotfiles.git
cd wsl-dotfiles

# 2. Configure secrets
cp .env.example .env
# Edit .env and fill in OPENWEATHERMAP_API_KEY

# 3. Run the full setup
python setup.py

# 4. Open Alacritty — it launches WSL with fish + tmux automatically

# 5. Configure Google Calendar (one-time, inside WSL)
gcalcli --configure
```

---

## What Gets Installed

### Windows-side

**Alacritty** — installed via `winget install Alacritty.Alacritty`. Falls back to downloading the latest `.msi` from GitHub Releases if winget fails. Config deployed to `%APPDATA%\Roaming\alacritty\alacritty.toml`.

**CodeNewRoman Nerd Font** — downloaded from the latest `ryanoasis/nerd-fonts` release, installed per-user to `%LOCALAPPDATA%\Microsoft\Windows\Fonts\` (no admin required). Registered in `HKCU` registry.

### WSL-side (apt)

| Package | Purpose |
|---------|---------|
| `fish` | Default shell |
| `tmux` | Terminal multiplexer |
| `git`, `curl`, `wget`, `unzip` | Essentials |
| `fzf` | Fuzzy finder (powers fzf.fish) |
| `bat` (→ `batcat`) | Better `cat` with syntax highlighting |
| `fd-find` (→ `fd`) | Fast `find` replacement |
| `fortune-mod`, `cowsay` | Shell greeting |
| `python3`, `python3-pip` | Python runtime |
| `ripgrep` | Fast grep (`rg`) |
| `build-essential` | gcc, make, etc. |
| `jq` | JSON processor |
| `htop` | Interactive process viewer |

> **Ubuntu quirk**: `bat` is installed as `batcat` and `fd-find` as `fdfind`. Setup automatically creates `~/.local/bin/bat` and `~/.local/bin/fd` symlinks.

### WSL-side (pip)

| Package | Purpose |
|---------|---------|
| `gcalcli` | Google Calendar CLI |

---

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and fill in your values. The `.env` file is never committed.

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENWEATHERMAP_API_KEY` | Yes | Powers weather + AQI in the shell greeting |

The API key is deployed to `~/.config/fish/weather.env` with `chmod 600` permissions.

### Google Calendar

`gcalcli` uses Google OAuth 2.0 — no key goes in `.env`. After setup:

```bash
# Inside WSL
gcalcli --configure
```

A browser window opens. Sign in and grant calendar read access. Credentials are stored in `~/.config/gcalcli/`.

**Google Cloud setup (one-time, free):**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable the [Google Calendar API](https://console.cloud.google.com/apis/library/calendar-json.googleapis.com)
3. Create an OAuth 2.0 Client ID (type: Desktop app)
4. Run: `gcalcli --client-id YOUR_ID --client-secret YOUR_SECRET --configure`

---

## Selective Setup

Run individual steps to reconfigure or update a specific tool:

```bash
python setup.py --only alacritty   # reinstall/reconfigure Alacritty
python setup.py --only fonts       # reinstall Nerd Font
python setup.py --only timezone    # re-detect and set WSL timezone
python setup.py --only packages    # install/update apt + pip packages
python setup.py --only fish        # redeploy fish config + plugins
python setup.py --only tmux        # redeploy tmux config + plugins

# Skip flags (combine freely)
python setup.py --skip-alacritty
python setup.py --skip-fonts
python setup.py --skip-wsl         # skip all WSL-side steps
```

---

## Fish Shell

### Plugins (via [fisher](https://github.com/jorgebucaran/fisher))

| Plugin | Purpose |
|--------|---------|
| [`tide`](https://github.com/IlanCosman/tide) | Async, informative prompt |
| [`dracula/fish`](https://github.com/dracula/fish) | Dracula color theme |
| [`jethrokuan/z`](https://github.com/jethrokuan/z) | Frecency-based directory jumping |
| [`autopair.fish`](https://github.com/jorgebucaran/autopair.fish) | Auto-close brackets and quotes |
| [`fzf.fish`](https://github.com/PatrickF1/fzf.fish) | Fuzzy search for history, files, processes |
| [`nvm.fish`](https://github.com/jorgebucaran/nvm.fish) | Node version manager |
| [`done`](https://github.com/franciscolourenco/done) | Notifications for long-running commands |
| [`sponge`](https://github.com/meaningful-ooo/sponge) | Remove failed commands from history |

Add or remove plugins by editing `configs/fish/fish_plugins` and running `python setup.py --only fish`.

### Shell Greeting

The greeting (`configs/fish/functions/fish_greeting.fish`) only runs **outside tmux** — panes and windows stay clean. It shows:

1. **Weather + AQI** — current temperature, description, and air quality index for your auto-detected location (via [ip-api.com](http://ip-api.com) + OpenWeatherMap). Location is cached at `~/.cache/fish_location.json` for 1 hour.
2. **Fortune** — a short random quote piped through `cowsay` in magenta.
3. **Google Calendar agenda** — events in the next 2 hours via `gcalcli`.

### fzf.fish Keybindings

| Shortcut | Action |
|----------|--------|
| `Ctrl+R` | Search command history |
| `Ctrl+F` | Search files (with `bat` preview) |
| `Ctrl+Alt+P` | Search running processes |
| `Ctrl+V` | Search shell variables |
| `Ctrl+G` | Search git log |

---

## Tmux

Prefix key: **`Ctrl+Space`**

### Windows & Sessions

| Binding | Action |
|---------|--------|
| `prefix + q` | Previous window |
| `prefix + e` | Next window |
| `prefix + w` | Window tree picker |
| `prefix + r` | Reload config |
| `prefix + n` | New window (inherits current path) |
| `prefix + ,` | Rename window |
| `prefix + s` | New session |
| `prefix + S` | List/switch sessions |
| `prefix + D` | Detach |

### Panes

| Binding | Action |
|---------|--------|
| `prefix + d` | Split down (new pane below) |
| `prefix + f` | Split right (new pane to the right) |
| `prefix + Tab` | Next pane |
| `prefix + BTab` | Previous pane |
| `prefix + h/j/k/l` | Vim-style pane navigation |
| `prefix + z` | Toggle zoom (focus mode) |
| `prefix + x` | Kill pane |

### Alt Bindings (no prefix)

| Binding | Action |
|---------|--------|
| `Alt+Q` / `Alt+E` | Move window left / right |
| `Alt+W` | Window picker overlay |
| `Alt+A` / `Alt+D` | Swap pane up / down |
| `Alt+S` | Show pane numbers |

### Other

| Binding | Action |
|---------|--------|
| `prefix + /` | Floating cheatsheet popup (requires tmux ≥ 3.2) |
| `prefix + v` | Enter copy mode (vi keys) |

Status bar shows: git branch, CPU, RAM, current directory, time. Theme: Dracula.

---

## Alacritty

Config is deployed to `%APPDATA%\Roaming\alacritty\alacritty.toml`. Key settings:

- **Shell**: launches `wsl.exe ~` (starts WSL directly)
- **Font**: CodeNewRoman Nerd Font Propo, 12pt
- **Theme**: Dracula (`#282a36` background)
- **Ctrl+Space**: sends `\u0000` (Null byte) directly to tmux as prefix key

---

## Customization

### Add apt or pip packages

Edit the lists in `modules/packages_setup.py`, then re-run:

```bash
python setup.py --only packages
```

### Add a fish function

Create `configs/fish/functions/my_function.fish`, then re-run:

```bash
python setup.py --only fish
```

### Modify tmux config

Edit `configs/tmux.conf`. If you change keybindings, update `configs/cheatsheet.sh` too. Reload without re-running setup:

```bash
# Inside tmux
prefix + r
```

### Add a new setup step

1. Create `modules/my_step_setup.py` following the module pattern (class with `__init__` + `run()`)
2. Import and call it in `setup.py`, following the existing `if only in (None, "my_step"):` pattern
3. Add `"my_step"` to the `choices` list in `parse_args()`

---

## Security Scanning

This repo uses [pre-commit](https://pre-commit.com) for local scanning and Semgrep CI for post-push scanning.

### Setup (one-time)

```bash
# Install pre-commit (on your machine, not WSL)
pip install pre-commit detect-secrets

# Install hooks
pre-commit install

# Initialize the detect-secrets baseline (commit this file)
detect-secrets scan > .secrets.baseline
git add .secrets.baseline
git commit -m "chore: initialize secrets baseline"
```

### What runs on every commit

| Hook | Checks |
|------|--------|
| `detect-secrets` | Entropy-based secrets detection (API keys, tokens, passwords) |
| `semgrep` | Python security and correctness rules (`p/python`, `p/secrets`) |
| `check-added-large-files` | Blocks files > 500KB |
| `detect-private-key` | Catches accidentally staged private keys |
| `check-merge-conflict` | Catches unresolved merge markers |

Skip hooks for a specific commit (use sparingly):

```bash
git commit --no-verify -m "your message"
```

### GitHub Actions (post-push)

[Semgrep CI](https://semgrep.dev) runs on every push to `main` and every pull request.

**Setup**: Add your Semgrep App Token as a repository secret named `SEMGREP_APP_TOKEN`:

1. Log in at [semgrep.dev](https://semgrep.dev) with your free account
2. Go to **Settings → Tokens → Create new token**
3. In GitHub: **Repo → Settings → Secrets → Actions → New repository secret**
   - Name: `SEMGREP_APP_TOKEN`
   - Value: your token

---

## Troubleshooting

**`wsl` command not found when running `setup.py`**
: You must run `setup.py` from Windows (PowerShell, cmd, or Windows Terminal), not from inside WSL.

**Alacritty winget install fails**
: Setup falls back to downloading the `.msi` from GitHub Releases automatically.

**Weather shows "Sensor Offline"**
: Check that `OPENWEATHERMAP_API_KEY` is set in `.env` and re-run `python setup.py --only fish`. Verify the key works: `curl "https://api.openweathermap.org/data/2.5/weather?q=London&appid=YOUR_KEY"`.

**`bat` or `fd` not found in fish**
: The `~/.local/bin` symlinks may not be on PATH yet. Run `fish_add_path ~/.local/bin` in fish, or re-run `python setup.py --only fish`.

**fisher plugins fail to install**
: Open fish inside WSL and run `fisher update` manually. Requires internet access from WSL.

**Tmux plugins not applying (no Dracula theme)**
: Inside tmux, press `prefix + I` (capital i) to install plugins manually.

**`gcalcli` shows no events**
: Run `gcalcli --configure` inside WSL to complete the OAuth flow. Ensure the Google Calendar API is enabled for your project.

---

## API Billing Summary

| Service | Cost | Quota |
|---------|------|-------|
| OpenWeatherMap (Current Weather + Air Pollution) | Free | 60 calls/min, 1,000/day |
| ip-api.com (geolocation) | Free | 45 req/min |
| Google Calendar API | Free | 1,000,000 queries/day |

No credit card is required for any of the above at the usage levels of a personal terminal setup.
