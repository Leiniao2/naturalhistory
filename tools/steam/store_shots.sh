#!/bin/bash
# Store screenshots and key art from the built Mac game (see Assets/Scripts/UI/StoreShots.cs):
#   tools/steam/store_shots.sh <commands file> [out dir]
# Opens the game in a 1920×1080 window, plays the commands, waits for it to quit, and lists the
# PNGs. Screen shots (ui 1) come out at the window's pixel size (twice that on a Retina screen).
set -euo pipefail
cd "$(dirname "$0")/../.."
CMDS="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
OUT="${2:-$HOME/Downloads/steam_store_shots}"
mkdir -p "$OUT"; rm -f "$OUT/log.txt"
APP="Builds/Mac/Natural History.app"
# through LaunchServices, so the game doesn't belong to (and end with) the calling shell
open -n -W "$APP" --args -screen-fullscreen 0 -screen-width 1920 -screen-height 1080 \
    -storeshots "$CMDS" -storeshots-out "$OUT" -logFile "$OUT/player.log"
cat "$OUT/log.txt"
ls -la "$OUT"/*.png 2>/dev/null
