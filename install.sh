#!/bin/sh
# Install the niimbot CUPS backend, PPD and glabels templates.
#   sudo ./install.sh                 install files and restart cups
#   sudo ./install.sh --add-queue     also create a queue for the first USB/paired printer
# glabels templates go to the invoking user's ~/.config/libglabels/templates.
set -e
cd "$(dirname "$0")"

BACKEND_DIR=$(cups-config --serverbin 2>/dev/null || echo /usr/lib/cups)/backend
MODEL_DIR=/usr/share/ppd/niimbot

install -d "$BACKEND_DIR" "$MODEL_DIR"
# 0700 root: cupsd runs the backend as root, so it can open /dev/ttyACM* and RFCOMM
install -m 0700 -o root -g root niimbot "$BACKEND_DIR/niimbot"
install -m 0644 ppd/niimbot-d110.ppd "$MODEL_DIR/niimbot-d110.ppd"
install -m 0755 niimbot /usr/local/bin/niimbot

user=${SUDO_USER:-$(id -un)}
home=$(getent passwd "$user" | cut -d: -f6)
if [ -n "$home" ] && [ "$user" != root ]; then
    install -d -o "$user" "$home/.config/libglabels/templates"
    install -m 0644 -o "$user" glabels/niimbot-d110.template "$home/.config/libglabels/templates/"
fi

if command -v systemctl >/dev/null && systemctl is-active -q cups; then
    systemctl restart cups
fi

if [ "$1" = "--add-queue" ]; then
    uri=$("$BACKEND_DIR/niimbot" | awk '$2 ~ /^niimbot:\/\/|^niimbot:\// {print $2; exit}')
    [ -n "$uri" ] || { echo "no printer found; add one with: lpadmin -p D110 -E -v niimbot://bt/AA:BB:.. -P $MODEL_DIR/niimbot-d110.ppd" >&2; exit 1; }
    lpadmin -p D110 -E -v "$uri" -P "$MODEL_DIR/niimbot-d110.ppd" -D "Niimbot D110" \
        -o printer-error-policy=retry-current-job
    echo "queue D110 -> $uri"
fi
