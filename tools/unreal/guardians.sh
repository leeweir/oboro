#!/bin/bash
# Run after tools/unreal/build.sh and tools/forge/armory/forge.sh.
source "$(dirname "$0")/engine.sh"
export OBORO_PROJECT="$ROOT"
exec "$UE" "$UPROJECT" -run=pythonscript -script="$ROOT/tools/unreal/guardians.py" \
   -AllowCommandletRendering -RenderOffScreen -nosound -unattended -nop4 -NoSplash -NoLiveCoding \
   -stdout -FullStdOutLogOutput -abslog="$ROOT/.tools/logs/guardians.log" "$@"
