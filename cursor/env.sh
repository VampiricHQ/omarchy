# UWSM login setup. Leave other themes and cursor sizes alone.
if [ "$(cat "$HOME/.local/state/omarchy/current/theme.name" 2>/dev/null)" = vampiric ] &&
   [ -s "$HOME/.local/share/icons/Vampiric-Cursors/manifest.hl" ]; then
    export HYPRCURSOR_THEME=Vampiric-Cursors
    export XCURSOR_THEME=Vampiric-Cursors
fi
