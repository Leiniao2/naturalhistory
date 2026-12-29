#!/bin/bash
# Build the Mac player and sign + notarize it for Steam in one go (the Unity Editor must be closed):
#   tools/mac/build_notarized.sh
# Unity's log goes to Builds/Mac/build.log, the notarization's to Builds/Mac/notarize.log.
set -euo pipefail
cd "$(dirname "$0")/../.."
VER=$(sed -n 's/^m_EditorVersion: //p' ProjectSettings/ProjectVersion.txt)
UNITY="/Applications/Unity/Hub/Editor/$VER/Unity.app/Contents/MacOS/Unity"
[ -x "$UNITY" ] || { echo "Unity $VER not found at $UNITY" >&2; exit 1; }
mkdir -p Builds/Mac
echo "Building and notarizing with Unity $VER (20-60 minutes)..."
if "$UNITY" -batchmode -quit -nographics -projectPath "$PWD" \
     -executeMethod NaturalHistory.Editor.BuildMenu.BuildMacNotarizedBatch -logFile Builds/Mac/build.log; then
    tail -n 6 Builds/Mac/notarize.log
    echo "Done: Builds/Mac/Natural History.app is signed, notarized and stapled."
else
    echo "Failed. See Builds/Mac/build.log and Builds/Mac/notarize.log" >&2
    [ -f Builds/Mac/notarize.log ] && tail -n 15 Builds/Mac/notarize.log >&2
    exit 1
fi
