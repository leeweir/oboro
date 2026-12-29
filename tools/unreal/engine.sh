#!/bin/bash
# Source this file from the project root.
set -e
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
UE_ROOT="${UE_ROOT:-/Users/Shared/Epic Games/UE_5.9}"
ENGINE="$UE_ROOT/Engine"
UPROJECT="$ROOT/Oboro.uproject"
UBT="$ENGINE/Build/BatchFiles/Mac/Build.sh"
UAT="$ENGINE/Build/BatchFiles/RunUAT.sh"
UE="$ENGINE/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"
export WASM_EMSDK_ROOT="${WASM_EMSDK_ROOT:-$ROOT/.tools/emsdk}"
if [ -e "$WASM_EMSDK_ROOT/emsdk_env.sh" ]; then
    export EMSDK_QUIET=1
    source "$WASM_EMSDK_ROOT/emsdk_env.sh" >/dev/null
fi
mkdir -p "$ROOT/.tools/logs"

