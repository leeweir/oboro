#!/bin/bash
# Direct native game preview for this Mac. No test inputs or film camera.
set -e
cd "$(dirname "$0")/../.."
source tools/unreal/engine.sh
exec "$UE" "$UPROJECT" -game -OboroTrial=6 -Windowed -ResX=1600 -ResY=900 \
    -NoSplash -NoLiveCoding -NoScreenMessages "$@"
