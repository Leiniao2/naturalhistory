#!/bin/bash
# Renders the logo SVGs in steam/logo (made by build_logo.py) to transparent PNGs with headless
# Chrome, and copies the ones the game and Steam use to their places. Run from the repo root.
set -e
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TMP=$(mktemp -d)

# render <svg> <width px> <png>: transparent background, height kept in proportion
render() {
  local vb W H
  vb=$(sed -E 's/.*viewBox="0 0 ([0-9.]+) ([0-9.]+)".*/\1 \2/;q' "$1")
  W=$2; H=$(python3 -c "w,h=map(float,'$vb'.split());print(round($W*h/w))")
  cat > "$TMP/r.html" <<EOF
<html><body style="margin:0;background:transparent"><img src="file://$PWD/$1" style="display:block;width:${W}px;height:${H}px"></body></html>
EOF
  "$CH" --headless=new --disable-gpu --hide-scrollbars --default-background-color=00000000 \
    --force-device-scale-factor=1 --window-size="$W,$H" --screenshot="$PWD/$3" "file://$TMP/r.html" >/dev/null 2>&1
  echo "$3  ${W}x${H}"
}

L=steam/logo
render $L/logo_primary_src.svg          3200 $L/logo_primary.png
render $L/logo_wordmark_src.svg         3200 $L/logo_wordmark.png
render $L/logo_horizontal_src.svg       2166 $L/logo_horizontal.png
render $L/logo_horizontal_ink_src.svg   2166 $L/logo_horizontal_ink.png
render $L/logo_horizontal_notag_src.svg 2160 $L/logo_horizontal_notag.png
render $L/logo_emblem_src.svg           1024 $L/logo_emblem.png
render $L/logo_wordmark_src.svg         1280 steam/library/library_logo.png
render $L/app_icon_src.svg              1024 steam/icons/app_icon_1024.png
# the title screen: emblem and wordmark only (the tagline is a translated label under it)
render $L/logo_horizontal_notag_src.svg 1080 Assets/Resources/UI/Logo/main_menu_logo.png
# and in the other languages, as tall (340 px); MainMenu picks main_menu_logo_<code> by the language
for svg in $L/title_*_src.svg; do
  code=$(basename "$svg" _src.svg); code=${code#title_}
  W=$(python3 -c "import re;w,h=map(float,re.search(r'viewBox=\"0 0 (\S+) (\S+)\"',open('$svg').read()).groups());print(round(340*w/h))")
  render "$svg" "$W" Assets/Resources/UI/Logo/main_menu_logo_$code.png
done
rm -rf "$TMP"
