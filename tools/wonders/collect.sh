#!/bin/sh
# Moves downloaded wonder paintings (~/Downloads/nhw_<id>.<ext>, from tools/portraits/fetch.js with
# the prefix changed to nhw_) into tools/wonders/raw/<id>.<ext>.
RAW="$(dirname "$0")/raw"
mkdir -p "$RAW"
for f in "$HOME"/Downloads/nhw_*; do
  [ -e "$f" ] || continue
  b=$(basename "$f"); ext=${b##*.}; id=${b%.*}; id=${id#nhw_}
  case "$id" in *" ("*) rm -f "$f"; continue ;; esac
  mv "$f" "$RAW/$id.$ext"
done
ls "$RAW" | wc -l
