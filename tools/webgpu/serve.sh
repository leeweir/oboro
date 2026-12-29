#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
PY=${PYTHON:-python3}
if [ -x .tools/python/bin/python ]; then PY=${PYTHON:-.tools/python/bin/python}; fi
ENGINE="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}/Engine"
SERVER="Build/Web/serve.py"
if [ ! -s "$SERVER" ]; then SERVER="$ENGINE/Platforms/Wasm/Build/Tools/web/serve.py"; fi
STAGE="${OBORO_WEB_ROOT:-Build/Web/Wasm}"
if [ ! -s "$STAGE/wasm-manifest.json" ]; then
    echo "没有找到 UE 网页包，请先运行 npm run ue:web。"
    exit 1
fi
exec "$PY" -u "$SERVER" --root "$STAGE" --bind 127.0.0.1 --port "${OBORO_WEB_PORT:-8900}" "$@"
