#!/bin/bash
# Interpolate the intro clips 4x (24 -> 96 fps) with RIFE, for make_intro.swift (it reads <clips>/interp96/).
# Usage: tools/intro/interpolate.sh <clips dir> [clip name ...]   (no names = every .mp4 in the folder)
# Needs ffmpeg (brew install ffmpeg) and rife-ncnn-vulkan
# (https://github.com/nihui/rife-ncnn-vulkan/releases, macOS build); set RIFE to its folder.
# A clip that already has an interp96 copy is skipped: delete the copy after replacing the clip.
set -e
C=${1:?clips dir}; shift
R=${RIFE:-$HOME/tools/rife-ncnn-vulkan-20221029-macos}
W=$(mktemp -d)
trap 'rm -rf "$W"' EXIT
mkdir -p "$C/interp96"
names=("$@")
[ ${#names[@]} -eq 0 ] && for f in "$C"/*.mp4; do names+=("$(basename "$f" .mp4)"); done
for f in "${names[@]}"; do
  [ -f "$C/interp96/$f.mp4" ] && continue
  rm -rf "$W/in" "$W/out"; mkdir -p "$W/in" "$W/out"
  ffmpeg -v error -i "$C/$f.mp4" "$W/in/%06d.png"
  n=$(ls "$W/in" | wc -l | tr -d ' ')
  "$R/rife-ncnn-vulkan" -i "$W/in" -o "$W/out" -m "$R/rife-v4.6" -n $((n * 4)) >/dev/null 2>&1
  ffmpeg -v error -y -framerate 96 -i "$W/out/%08d.png" -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p "$C/interp96/$f.mp4"
  echo "$f: $n -> $((n * 4)) frames"
done
