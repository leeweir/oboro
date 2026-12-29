#!/bin/bash
source "$(dirname "$0")/engine.sh"
exec "$UBT" OboroEditor Mac Development -Project="$UPROJECT" -WaitMutex -NoUBA -MaxParallelActions=5 -NoHotReloadFromIDE "$@"

