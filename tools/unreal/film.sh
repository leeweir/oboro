#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
export WIDTH=${WIDTH:-1920}
export HEIGHT=${HEIGHT:-1080}
if [ -x .tools/python/bin/python ]; then PY=${PYTHON:-.tools/python/bin/python}; else PY=${PYTHON:-python3}; fi
mkdir -p .tools/logs
bash tools/unreal/review.sh -OboroFilm -OboroFilmSlot="${OBORO_FILM_SLOT:-0}" -OboroFrames="${FRAMES:-3480}" -NoScreenMessages "$@" >.tools/logs/capture.log 2>&1
grep -F "OBORO FILM complete ${FRAMES:-3480}/${FRAMES:-3480}" .tools/logs/capture.log
"$PY" tools/unreal/film.py
