#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if ! command -v node >/dev/null; then echo '需要 Node.js 22 或更高版本。';exit 1;fi
if [ ! -d tools/stream/node_modules/esbuild ] || [ ! -d tools/stream/node_modules/@epicgames-ps ]; then npm ci --prefix tools/stream --no-fund --no-audit; fi
if [ -z "$GAME_BIN" ] && [ -d Build/Mac ]; then
    export GAME_BIN="$(find "$PWD/Build/Mac" -type f -path '*/Oboro*.app/Contents/MacOS/Oboro*' -perm -100 -print -quit)"
fi
if [ -z "$GAME_BIN" ] || [ -n "$USE_EDITOR" ]; then
    source tools/unreal/engine.sh
    if [ ! -x "$UE" ]; then echo "未找到 UE 5.9，请检查 UE_ROOT。";exit 1;fi
    if [ ! -e Binaries/Mac/libUnrealEditor-Oboro.dylib ]; then bash tools/unreal/build.sh;fi
    if [ ! -e Content/Oboro/Materials/M_Glow.uasset ] || [ ! -e Content/Oboro/Sculpts/DA_Spirit.uasset ]; then bash tools/unreal/import.sh;fi
fi
exec node tools/stream/server.mjs
