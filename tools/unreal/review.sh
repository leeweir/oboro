#!/bin/bash
source "$(dirname "$0")/engine.sh"
LABEL=game
for arg in "$@"; do
    if [ "$arg" == "-OboroHold" ]; then LABEL=loss; fi
done
exec "$UE" "$UPROJECT" -game -OboroReview -RenderOffscreen -Windowed -ResX="${WIDTH:-1600}" -ResY="${HEIGHT:-1000}" -ForceRes -NoSound -NoVSync -NoSplash -NoLiveCoding -unattended -nop4 -stdout -FullStdOutLogOutput -abslog="$ROOT/.tools/logs/$LABEL.log" "$@"
