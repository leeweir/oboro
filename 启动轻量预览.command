#!/bin/bash
set -e
cd "$(dirname "$0")"
exec python3 tools/release/serve.py --root dist --port 4173 --open
