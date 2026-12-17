#!/bin/bash
# Sign the Mac build with the Developer ID certificate, send it to Apple's notary service and
# staple the ticket, so macOS opens it without the "can't be checked for malware" block.
# Run after the Mac build, before uploading to Steam (SteamPipe):
#   tools/mac/notarize.sh ["Builds/Mac/Natural History.app"]
# Needs once (see steam/steamworks-setup.md, section 5):
#   - a "Developer ID Application" certificate in the login keychain (Apple Developer Program)
#   - notarytool credentials saved under the profile name below:
#       xcrun notarytool store-credentials NH_NOTARY --apple-id <id> --team-id <team> --password <app-specific>
set -euo pipefail
cd "$(dirname "$0")/../.."
APP="${1:-Builds/Mac/Natural History.app}"
PROFILE="${NH_NOTARY_PROFILE:-NH_NOTARY}"
ENT="tools/mac/entitlements.plist"

IDENTITY=$(security find-identity -v -p codesigning | grep -o '"Developer ID Application: [^"]*"' | head -1 | tr -d '"')
if [ -z "$IDENTITY" ]; then
    echo "No 'Developer ID Application' certificate in the keychain (only Apple Development ones?)." >&2
    exit 1
fi
[ -d "$APP" ] || { echo "No app at $APP" >&2; exit 1; }
echo "Signing with: $IDENTITY"

# Inside out: every library and plugin bundle first, then the app itself
find "$APP/Contents" -depth \( -name "*.dylib" -o -name "*.bundle" -o -name "*.so" \) -print0 |
    while IFS= read -r -d '' f; do
        codesign --force --timestamp --options runtime --entitlements "$ENT" --sign "$IDENTITY" "$f"
    done
codesign --force --timestamp --options runtime --entitlements "$ENT" --sign "$IDENTITY" "$APP"
codesign --verify --deep --strict --verbose=2 "$APP"

ZIP="$(mktemp -d)/notarize.zip"
ditto -c -k --keepParent "$APP" "$ZIP"
xcrun notarytool submit "$ZIP" --keychain-profile "$PROFILE" --wait
xcrun stapler staple "$APP"
spctl --assess --type execute --verbose "$APP"
echo "Notarized: $APP"
