#!/bin/bash
# Angles 0..5 share one fixed-step duel. The sixth alternate is a player
# defeat. Keep the two performances in separate movies and event stems.
set -euo pipefail
cd "$(dirname "$0")/../../.."
export WIDTH="${WIDTH:-2560}" HEIGHT="${HEIGHT:-1440}"
base="${FROST_BASE:-220}"
capture_frost_view() {
    local slot="$((base+$1))" frames="$2" lens="$3"
    shift 3
    echo "SLOT $slot / $frames frames / lens $lens"
    SLOT="$slot" FRAMES="$frames" bash tools/forge/hoarfrost/preview.sh "-OboroFrostLens=$lens" -OboroFrostCheck "$@"
    test -s "Saved/Film-$slot/frost.f32"
    grep -q "^end,$frames,60" "Saved/Film-$slot/sound.csv"
}
if [ "$#" -eq 0 ]; then set -- game; fi
for take in "$@"; do
    case "$take" in
      detail)
        capture_frost_view 1 299 2
        capture_frost_view 2 299 3
        ;;
      game) capture_frost_view 0 3432 0 ;;
      chase) capture_frost_view 3 1578 1 ;;
      reverse) capture_frost_view 4 1578 4 ;;
      back) capture_frost_view 5 1578 5 ;;
      challenge) capture_frost_view 6 1080 4 -OboroHold ;;
      *) echo "use game, detail, chase, reverse, back or challenge" >&2; exit 2 ;;
    esac
done
