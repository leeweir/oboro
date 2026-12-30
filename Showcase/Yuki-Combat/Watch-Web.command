#!/bin/bash
# Starts only the isolated local Wasm preview, on a loopback port. The replay
# is passed as a URL fragment and stays inside the browser.
set -euo pipefail
cd "$(dirname "$0")/../.."
export OBORO_WEB_ROOT="${OBORO_WEB_ROOT:-.tools/atelier-yuki/Web/Wasm}"
export OBORO_WEB_PORT="${OBORO_WEB_PORT:-0}"
if [ ! -s "$OBORO_WEB_ROOT/wasm-manifest.json" ]; then
    echo '没有找到雪女预览包，请参考 Art/Studies/Yuki-Combat/README.md 重新构建。'
    exit 1
fi
tape='Showcase/Yuki-Combat/Yuki-Web.oboro'
if [ -x '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' ]; then
    export BROWSER='/usr/bin/open -a "Google Chrome" %s'
fi
echo '进入后播放雪女试炼。按空格暂停，按 Esc 退出回放后亲自挑战。'
echo '结束试玩后，回到此窗口按 Control + C 关闭本地服务。'
if [ "${1:-}" = "--serve-only" ]; then exec bash tools/webgpu/serve.sh; fi
encoded="$(openssl base64 -A -in "$tape" | tr '/+' '_-' | tr -d '=')"
exec bash tools/webgpu/serve.sh --open "/#r=$encoded"
