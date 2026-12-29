#!/bin/sh
# Resizes tools/portraits/raw_plants/<id>.jpg (1024 px) to 512 px JPEGs in Assets/Resources/Portraits/Plants/<id>.jpg
# (the Encyclopedia's Plants tab loads them, see EncyclopediaPictures.Plant). Skips ones already imported.
HERE="$(dirname "$0")"
OUT="$HERE/../../Assets/Resources/Portraits/Plants"
mkdir -p "$OUT"
for f in "$HERE"/raw_plants/*.jpg; do
  [ -e "$f" ] || continue
  o="$OUT/$(basename "$f")"
  [ -e "$o" ] || sips -s format jpeg -s formatOptions 85 -Z 512 "$f" --out "$o" >/dev/null
done
ls "$OUT"/*.jpg | wc -l
