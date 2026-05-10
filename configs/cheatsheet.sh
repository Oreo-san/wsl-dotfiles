#!/usr/bin/env bash
# ============================================================
#  ~/.tmux_cheatsheet.sh
#  Tmux Invoker/Meepo Edition — In-Tmux Cheatsheet
#
#  Opened by:  prefix + /   (inside tmux)
#  Navigate:   j/k or arrow keys (you're in less -R)
#  Close:      q
# ============================================================

# ANSI color codes — Tokyo Night palette (matches status bar)
BOLD="\e[1m"
RESET="\e[0m"
BLUE="\e[38;5;111m"       # #7aa2f7 arcane blue  — key names
CYAN="\e[38;5;73m"        # section headers
YELLOW="\e[38;5;179m"     # Dota 2 mnemonic
DIM="\e[38;5;102m"        # dim grey — descriptions
WHITE="\e[38;5;188m"      # normal text
GREEN="\e[38;5;114m"      # action descriptions
SEP="\e[38;5;61m"         # separator lines

prefix="${BLUE}${BOLD}Ctrl+Space${RESET}"

line() {
    echo -e "${SEP}──────────────────────────────────────────────────────────────────────────────${RESET}"
}

header() {
    echo ""
    echo -e "${CYAN}${BOLD}  $1${RESET}"
    line
}

row() {
    # row "KEY" "Dota mnemonic" "What it does"
    printf "  ${BLUE}${BOLD}%-28s${RESET}  ${YELLOW}%-22s${RESET}  ${GREEN}%s${RESET}\n" "$1" "$2" "$3"
}

altrow() {
    printf "  ${BLUE}${BOLD}%-28s${RESET}  ${YELLOW}%-22s${RESET}  ${GREEN}%s${RESET}\n" "$1" "$2" "$3"
}

note() {
    echo -e "  ${DIM}$1${RESET}"
}

# ── Title ────────────────────────────────────────────────────────────────────

echo ""
echo -e "${CYAN}${BOLD}  ╔══════════════════════════════════════════════════════════════════╗${RESET}"
echo -e "${CYAN}${BOLD}  ║     TMUX — INVOKER / MEEPO EDITION   Cheatsheet v3              ║${RESET}"
echo -e "${CYAN}${BOLD}  ║     Prefix = Ctrl+Space   │   Theme = Dracula                   ║${RESET}"
echo -e "${CYAN}${BOLD}  ╚══════════════════════════════════════════════════════════════════╝${RESET}"

# ── WINDOWS ──────────────────────────────────────────────────────────────────

header "WINDOWS  (Invoker's Three Orbs: Q W E)"
row "prefix + q" "Quas = cold = retreat"   "Previous window"
row "prefix + w" "Wex  = utility = see all" "Window & session tree (pick with arrows)"
row "prefix + e" "Exort = fire = advance"  "Next window"
row "prefix + r" "R = Invoke! Execute!"    "Reload config (apply edits)"
row "prefix + n" "New unit"                "Open new window (same path)"
row "prefix + ," "Rename your spell"       "Rename current window"
row "prefix + g" "go left (vim: gg)"       "Move window one slot left in tab bar"
row "prefix + G" "Go right (vim: G)"       "Move window one slot right in tab bar"
row "prefix + 1..9" "Pick spell by number" "Jump directly to window 1, 2, 3..."
row "prefix + X" "Wipe out"               "Kill current window (closes all its panes)"

# ── PANES ────────────────────────────────────────────────────────────────────

header "PANES  (Meepo Clones: split, navigate, swap, resize)"
row "prefix + f" "F slot = cast sideways"  "Split pane to the RIGHT (vertical split)"
row "prefix + d" "D slot = cast downward"  "Split pane BELOW (horizontal split)"
echo ""
row "prefix + Tab"       "Meepo Tab: next clone"    "Jump to next pane"
row "prefix + Shift+Tab" "Meepo Tab: prev clone"    "Jump to previous pane"
row "prefix + h/j/k/l"   "Minimap movement (vim)"   "Focus pane: left / down / up / right"
row "prefix + Arrow keys" "Minimap movement"         "Focus pane in that direction"
echo ""
row "prefix + y" "Yank/swap backward"     "Swap current pane with the previous pane"
row "prefix + a" "Advance swap forward"   "Swap current pane with the next pane"
echo ""
row "prefix + z" "Zoom in on your hero"   "Maximize current pane (press again to unzoom)"
row "prefix + t" "Title this clone"       "Rename current pane (shows in border)"
row "prefix + x" "Remove a unit"          "Kill current pane (no confirmation)"

# ── RESIZE ───────────────────────────────────────────────────────────────────

header "RESIZE PANES  (hold prefix, keep pressing — repeatable)"
row "prefix + Shift+Up"    "Camera up"    "Make pane taller (+5 rows)"
row "prefix + Shift+Down"  "Camera down"  "Make pane shorter (-5 rows)"
row "prefix + Shift+Left"  "Camera left"  "Make pane narrower (-5 cols)"
row "prefix + Shift+Right" "Camera right" "Make pane wider (+5 cols)"

# ── SESSIONS ─────────────────────────────────────────────────────────────────

header "SESSIONS  (Matches: one per project)"
row "prefix + s" "Start a new match"         "Create a new session"
row "prefix + S" "See all matches"           "List sessions and switch between them"
row "prefix + \$" "Name your hero"            "Rename current session"
row "prefix + D" "Leave the match running"   "Detach (session stays alive in background)"
row "prefix + c" "Surrender / end match"     "Kill current session (asks for confirmation)"
note "From shell:  tmux attach          → re-attach to last session"
note "From shell:  tmux ls              → list all running sessions"
note "From shell:  tmux new -s name     → start a session with a name"
note "From shell:  tmux kill-server     → nuclear option, kills everything"

# ── ALT ITEM SLOTS ────────────────────────────────────────────────────────────

header "ALT BINDINGS — Item Actives  (no prefix, instant like casting an item)"
echo -e "  ${DIM}Item layout:  [ Alt+Q ] [ Alt+W ] [ Alt+E ]  /  [ Alt+A ] [ Alt+S ] [ Alt+D ]  [ Alt+T ]${RESET}"
echo ""
altrow "Alt+Q" "Item slot 1 → cast left"  "Move current window one slot LEFT in tab bar"
altrow "Alt+W" "Item slot 2 → overview"   "Quick window picker (choose-tree)"
altrow "Alt+E" "Item slot 3 → cast right" "Move current window one slot RIGHT in tab bar"
altrow "Alt+A" "Item slot 4 → swap back"  "Swap current pane with the previous pane"
altrow "Alt+S" "Item slot 5 → show IDs"   "Show pane numbers — press the number to jump"
altrow "Alt+D" "Item slot 6 → swap fwd"   "Swap current pane with the next pane"
altrow "Alt+T" "T slot → TP = time"       "Clock mode (press any key to exit)"

# ── COPY MODE ────────────────────────────────────────────────────────────────

header "COPY MODE  (Reading the Replay)"
row "prefix + v"        "Visual / replay"    "Enter copy mode (scroll up through output)"
row "v  (in copy mode)" "Visual select"      "Start text selection"
row "y  (in copy mode)" "Yank / copy"        "Copy selected text and exit"
row "q  (in copy mode)" "Quit"               "Exit copy mode without copying"
note "In copy mode: j/k scroll one line, Ctrl+D/U scroll half page, g/G go to top/bottom"

# ── MISC ─────────────────────────────────────────────────────────────────────

header "MISC"
row "prefix + /"   "Help menu"            "This cheatsheet popup (you are here)"
row "prefix + ?"   "Raw binding list"     "Show ALL tmux bindings (q to close)"
row "prefix + :"   "Vim command mode"     "Open tmux command prompt (like vim's :)"
row "prefix + r"   "Reload / Invoke!"     "Apply edits to ~/.tmux.conf without restart"

# ── EDITING CONFIG ───────────────────────────────────────────────────────────

header "EDITING CONFIG  (when you get lost or want to change something)"
note "Config file:   nano ~/.tmux.conf"
note "Apply changes: prefix + r   (or: tmux source-file ~/.tmux.conf)"
note "Add binding:   bind KEY command"
note "Remove binding: unbind KEY"
note "Check a key:   prefix + ?   then search for it"
note "Restart clean: tmux kill-server && tmux"
echo ""
note "bind syntax:   bind KEY command args"
note "  -r            repeatable (keep pressing without re-pressing prefix)"
note "  -n            no prefix required (fires directly on Alt+KEY etc.)"
note "  -T table      bind in a specific key table (e.g. copy-mode-vi)"
note ""
note "Key name syntax in config:"
note "  Ctrl+X → C-x   |   Alt+X → M-x   |   Shift+Tab → BTab"
note "  Shift+Up → S-Up   |   F1..F12 → F1..F12"

echo ""
line
echo -e "  ${DIM}Press  q  to close this cheatsheet${RESET}"
echo ""
