#!/bin/bash
set -e
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
if [ -s Wasm/wasm-manifest.json ]; then
    root="Wasm"
    server="serve.py"
else
    root="Build/Web/Wasm"
    server="Build/Web/serve.py"
fi
if [ ! -s "$root/wasm-manifest.json" ] || [ ! -s "$server" ]; then
    echo "未找到完整网页包，请将整个压缩包解压再启动。"
    exit 1
fi
py=python3
if [ -x .tools/python/bin/python ]; then py=.tools/python/bin/python; fi
if ! "$py" -c 'import sys; sys.exit(sys.version_info < (3,8))' >/dev/null 2>&1; then
    if [ -f play-oboro.sh ]; then exec sh ./play-oboro.sh;fi
    echo '本地服务器需要 Python 3.8 或更高版本。'
    exit 1
fi
port="${OBORO_WEB_PORT:-8900}"
url="http://127.0.0.1:$port/"
active() { curl -fsS --max-time 2 "${url}wasm-manifest.json" 2>/dev/null | cmp -s "$root/wasm-manifest.json" -; }
enter() {
    if [ -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" ]; then
        open -a "Google Chrome" "$url"
    else open "$url";fi
}
if active; then enter;exit;fi
echo "胧月 · 月影神社  /  Unreal Engine 5.9"
echo "请保留这个窗口。关闭游戏后按 Control + C 可停止本地网页服务。"
"$py" -I -B -u "$server" --root "$root" --bind 127.0.0.1 --port "$port" &
pid=$!
trap 'kill -TERM "$pid" 2>/dev/null || true; wait "$pid" || true; exit' HUP INT TERM
while kill -0 "$pid" 2>/dev/null; do
    if active; then enter;break;fi
    sleep 0.4
done
wait "$pid"
