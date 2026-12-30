#!/bin/bash
# Regenerate the packaged Blender scenes and the meshes from the same C++ pose stream.
set -euo pipefail
cd "$(dirname "$0")/../.."
BLENDER="${BLENDER:-blender}"
if ! command -v "$BLENDER" >/dev/null && [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; then
  BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
fi
mkdir -p .tools Art/Sculpt Content/Stage
node tools/wasm.mjs
node tools/pose.mjs
node tools/fox.mjs
for lord in Tengu Yuki Raijin; do
  node tools/pose.mjs "$lord"
  "$BLENDER" --factory-startup --background --python-exit-code 1 --python tools/forge/night.py -- "$lord"
done
for job in draw_people sanctuary spirit ruins assemble check_scene cover; do
  "$BLENDER" --factory-startup --background --python-exit-code 1 --python "tools/forge/$job.py"
done
"$BLENDER" --factory-startup --background --python-exit-code 1 --python tools/forge/portrait.py -- Akaki Tengu Yuki Raijin
"$BLENDER" --factory-startup --background --python-exit-code 1 --python tools/forge/turnaround.py -- Sakuya Akaki Tengu Yuki Raijin
node --test tests/art.test.mjs
