#!/bin/bash
# Interpolate the intro clips 5x (24 -> 120 fps, shown at 60 fps) with RIFE, for make_intro.swift (it reads <clips>/interp120/).
# Usage: tools/intro/interpolate.sh <clips dir> [clip name ...]   (no names = every .mp4 in the folder)
# Needs ffmpeg (brew install ffmpeg) and rife-ncnn-vulkan
# (https://github.com/nihui/rife-ncnn-vulkan/releases, macOS build); set RIFE to its folder.
# Frames go through JPEG (quality 1) to keep the temporary files small.
# A clip that already has an interp120 copy is skipped: delete the copy after replacing the clip.
set -e
C=${1:?clips dir}; shift
R=${RIFE:-$HOME/tools/rife-ncnn-vulkan-20221029-macos}
W=$(mktemp -d)
trap 'rm -rf "$W"' EXIT
mkdir -p "$C/interp120"
names=("$@")
[ ${#names[@]} -eq 0 ] && for f in "$C"/*.mp4; do names+=("$(basename "$f" .mp4)"); done
for f in "${names[@]}"; do
  [ -f "$C/interp120/$f.mp4" ] && continue
  rm -rf "$W/in" "$W/out"; mkdir -p "$W/in" "$W/out"
  ffmpeg -v error -i "$C/$f.mp4" -q:v 1 "$W/in/%06d.jpg"
  n=$(ls "$W/in" | wc -l | tr -d ' ')
  "$R/rife-ncnn-vulkan" -i "$W/in" -o "$W/out" -m "$R/rife-v4.6" -n $((n * 5)) -f jpg >/dev/null 2>&1
  ffmpeg -v error -y -framerate 120 -i "$W/out/%08d.jpg" -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p "$C/interp120/$f.mp4"
  echo "$f: $n -> $((n * 5)) frames"
done
