#!/bin/bash
# Standalone local asset build. Does not cook or publish the browser game.
set -euo pipefail
cd "$(dirname "$0")/../../.."
studio=tools/forge/hoarfrost
app="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
run_blender_pass() {
    "$app" --background --factory-startup --disable-autoexec -t 8 --python-exit-code 1 -P "$studio/$1.py" -- "${@:2}"
}
case "${1:-all}" in
    study)
        shift
        run_blender_pass study "$@"
        exit 0 ;;
    from-blender|check)
        task="$1"
        shift
        if [ "$task" = check ]; then set -- --check "$@"; fi
        run_blender_pass from_blender "$@"
        exit 0 ;;
    all|motion) ;;
    *) echo 'use all, motion, from-blender, check or study' >&2; exit 2 ;;
esac
if [ "${1:-all}" != motion ]; then
    run_blender_pass tailor
    run_blender_pass bind
fi
run_blender_pass moves --library
run_blender_pass inspect_rig
run_blender_pass from_blender --check
