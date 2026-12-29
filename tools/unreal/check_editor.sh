#!/bin/bash
set -eu
source "$(dirname "$0")/engine.sh"
# Set a repeatable locale just for this offscreen run. The map and HUD stay Chinese.
culture="${OBORO_EDITOR_CULTURE:-en}"
"$UE" "$UPROJECT" -culture="$culture" -language="$culture" -ExecutePythonScript="$ROOT/tools/unreal/check_editor.py" -RenderOffScreen -NoSound -NoSplash -NoLiveCoding -Unattended -NoPause -nop4 -stdout -FullStdOutLogOutput -abslog="$ROOT/.tools/logs/editor.log"
grep -F 'OBORO_EDITOR_VERIFIED' .tools/logs/editor.log
