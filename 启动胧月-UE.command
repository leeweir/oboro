#!/bin/bash
cd "$(dirname "$0")" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
URL=http://127.0.0.1:${WEB_PORT:-8808}/
active() { curl -fsS --max-time 2 "${URL}state" 2>/dev/null | grep -q '"renderWidth"'; }
if active; then
    open "$URL"
    exit
fi
echo "胧月 · 修罗试炼"
echo "本机浏览器将自动打开，游戏时请保留此窗口。按 Control + C 退出。"
bash tools/unreal/stream.sh &
pid=$!
trap 'kill -TERM "$pid" 2>/dev/null; wait "$pid"; exit' HUP INT TERM
while kill -0 "$pid" 2>/dev/null; do
    if active; then open "$URL";break;fi
    sleep 0.5
done
wait "$pid"
