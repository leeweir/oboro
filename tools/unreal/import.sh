#!/bin/bash
source "$(dirname "$0")/engine.sh"
export OBORO_PROJECT="$ROOT"
exec "$UE" "$UPROJECT" -run=pythonscript -script="$ROOT/tools/unreal/materials.py" -AllowCommandletRendering -RenderOffScreen -nosound -unattended -nop4 -NoSplash -NoLiveCoding -stdout -FullStdOutLogOutput -abslog="$ROOT/.tools/logs/author.log" "$@"

