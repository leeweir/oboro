#!/bin/bash
source "$(dirname "$0")/engine.sh"
node tools/webgpu/prepare.mjs
exec "$UAT" BuildCookRun -project="$UPROJECT" -platform=Wasm -clientconfig="${BUILD_FLAVOUR:-Shipping}" -build -cook -stage -pak -iostore -package -archive -archivedirectory="${OBORO_ARCHIVE:-$ROOT/Build/Web}" -unattended -nop4 -utf8output -AdditionalCookerOptions="-unattended -nopause -nosplash -nullrhi" -AdditionalUBTOptions="-NoUBA -MaxParallelActions=5" "$@"

