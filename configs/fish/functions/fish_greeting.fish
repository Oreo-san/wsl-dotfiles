function fish_greeting
    # ── Don't show greeting inside tmux (too noisy on new pane/window) ───────
    if set -q TMUX
        return
    end

    clear

    # ── Weather + AQI (auto-detects your city from IP, key in weather.env) ───
    set weather (python3 ~/.config/fish/get_weather.py)

    # ── Pink cow: weather line + a short fortune ──────────────────────────────
    set_color -o magenta
    begin
        echo $weather
        echo ""
        fortune -n 300 -s
    end | cowsay
    set_color normal

    # ── Google Calendar: events in the next 2 hours ───────────────────────────
    echo ""
    set_color cyan
    echo "  Agenda (Next 2 Hours):"
    set_color normal

    set start_time (date +"%Y-%m-%d %H:%M")
    set end_time   (date -d "+2 hours" +"%Y-%m-%d %H:%M")

    # gcalcli will prompt for OAuth on first run; suppress its warnings otherwise
    gcalcli agenda "$start_time" "$end_time" --nocolor 2>/dev/null
    echo ""
end
