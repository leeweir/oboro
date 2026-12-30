#!/bin/bash
# Local-only. Optional UE build and reimport, then replay Trial 6 into Saved/Film-N.
set -euo pipefail
cd "$(dirname "$0")/../../.."
if [ "${COMPILE:-0}" = 1 ]; then bash tools/unreal/build.sh; fi
if [ -n "${OBORO_FROST:-}" ]; then bash tools/unreal/frost.sh; fi
if [ "${FRAMES:-0}" -gt 0 ]; then
  bash tools/unreal/review.sh -OboroTrial="${TRIAL:-6}" -OboroFilm -OboroFilmSlot="${SLOT:-206}" \
      -OboroFrames="$FRAMES" -NoScreenMessages "$@"
fi
