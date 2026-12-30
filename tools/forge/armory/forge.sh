#!/bin/bash
# Rebuild game meshes, solver layout and editable action assets from the four
# approved Duel / Atelier sets. No writes to the original studies.
set -euo pipefail
cd "$(dirname "$0")/../../.."
src=tools/forge/armory
stage=Intermediate/Guardians
blender="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ ! -x "$blender" ]]; then blender="${BLENDER:-blender}"; fi
run_blender() {
    "$blender" --background --factory-startup --disable-autoexec \
        --threads "${THREADS:-7}" --python-exit-code 1 --python "$src/$1.py" --
}
mkdir -p "$stage"
run_blender remesh
run_blender bind
"${CXX:-clang++}" -std=c++20 -O2 -Wall -Wextra -Werror -I Source/Oboro "$src/takes.cpp" -o "$stage/takes"
"$stage/takes" "$stage"
run_blender wardrobe
echo "Validated all four battle cuts. To import the meshes, run bash tools/unreal/build.sh and bash tools/unreal/guardians.sh."
