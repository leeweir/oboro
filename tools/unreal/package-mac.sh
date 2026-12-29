#!/bin/bash
source "$(dirname "$0")/engine.sh"
# Running a standalone game allows the browser to open without loading editor-only modules.
exec "$UAT" BuildCookRun -project="$UPROJECT" -platform=Mac -clientconfig="${BUILD_FLAVOUR:-Shipping}" -build -cook -stage -pak -iostore -package -archive -archivedirectory="${OBORO_MAC_ARCHIVE:-$ROOT/Build/Mac}" -unattended -nop4 -utf8output -AdditionalUBTOptions="-NoUBA -MaxParallelActions=5" "$@"
