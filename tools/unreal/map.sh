#!/bin/bash
source "$(dirname "$0")/engine.sh"
exec "$UE" "$UPROJECT" -run=pythonscript -script="$ROOT/tools/unreal/shrine.py" -nullrhi -nosound -unattended -nop4 -NoSplash -NoLiveCoding -stdout -FullStdOutLogOutput -abslog="$ROOT/.tools/logs/shrine.log" "$@"
