#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
source tools/unreal/engine.sh
PY=${PYTHON:-python3}
if [ -x .tools/python/bin/python ]; then PY=${PYTHON:-.tools/python/bin/python}; fi
T="$ENGINE/Platforms/Wasm/Build/Tools"
STAGE="${OBORO_WEB_ROOT:-Build/Web/Wasm}"
REPORT="${REPORT:-.tools/check-webgpu}"
mkdir -p "$REPORT"
"$PY" "$T/deploy/check_stage.py" "$STAGE"
for tier in deferred forward; do
    "$PY" "$T/web/webrun.py" run --stage "$STAGE" --out "$REPORT/$tier" --fixture boot --headless --chrome-arg=--use-angle=metal --timeout 140 --query "tier=$tier" --expect-tier "$tier"
done
"$PY" "$T/deploy/deploy.py" --stage "$STAGE" --host static --prefix oboro-shrine --out "${OBORO_PLAN:-Build/Web/Plan}"
