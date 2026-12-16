#!/bin/bash
# Copies the content pack (tools/mobile/pack, from generate.js) into both apps, with each used
# species' portrait scaled down to 256 px, the 3D models (pack/models, pack/flora: ASSETS.md) and the
# pack's text in the other 8 languages (pack/i18n, rebuilt here by i18n.js from the game's Localization).
#   tools/mobile/sync.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PACK="$ROOT/tools/mobile/pack"
[ -f "$PACK/pack.json" ] || { echo "run node tools/mobile/generate.js first"; exit 1; }
node "$ROOT/tools/mobile/i18n.js" --pack "$PACK"
TMP="$(mktemp -d)"
node -e "const p=require('$PACK/pack.json');console.log(Object.keys(p.species).join('\n'))" > "$TMP/ids"
mkdir -p "$TMP/portraits"
while read -r id; do
  sips -s format jpeg -s formatOptions 70 -Z 256 "$ROOT/Assets/Resources/Portraits/$id.jpg" --out "$TMP/portraits/$id.jpg" >/dev/null
done < "$TMP/ids"
for DEST in "$ROOT/mobile/android/app/src/main/assets/pack" "$ROOT/mobile/ios/NaturalHistory/Resources/pack"; do
  rm -rf "$DEST"; mkdir -p "$DEST"
  cp "$PACK/pack.json" "$DEST/"
  cp -R "$TMP/portraits" "$DEST/"
  for d in models flora i18n; do [ -d "$PACK/$d" ] && cp -R "$PACK/$d" "$DEST/"; done
done
# the recorded games are for the tests only
mkdir -p "$ROOT/mobile/android/app/src/test/resources" "$ROOT/mobile/ios/Tests/NHCoreTests/Resources"
cp "$PACK/vectors.json" "$PACK/pack.json" "$ROOT/mobile/android/app/src/test/resources/"
cp "$PACK/vectors.json" "$PACK/pack.json" "$ROOT/mobile/ios/Tests/NHCoreTests/Resources/"
echo "synced $(wc -l < "$TMP/ids" | tr -d ' ') species, $(du -sh "$TMP/portraits" | cut -f1) of portraits"
rm -rf "$TMP"
