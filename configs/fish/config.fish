if status is-interactive
    # Commands to run in interactive sessions can go here
end

# ── Node version manager (nvm) ─────────────────────────────────────────────
# Auto-activate the LTS version of node on every shell start.
# If no LTS is installed yet, install it automatically.
if type -q nvm
    set _nvm_lts (nvm list 2>/dev/null | grep -i "lts" | head -n 1 | string trim)
    if test -n "$_nvm_lts"
        nvm use lts >/dev/null 2>&1
    else
        echo "nvm: no LTS node found — installing latest LTS..."
        nvm install lts
        nvm use lts >/dev/null 2>&1
    end
    set -e _nvm_lts
end
