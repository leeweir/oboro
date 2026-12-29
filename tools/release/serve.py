"""Loopback-only file server for local game packages. Only the selected package is visible."""
import argparse
import os
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

class Game(SimpleHTTPRequestHandler):
    extensions_map={**SimpleHTTPRequestHandler.extensions_map,
        '.wasm':'application/wasm','.js':'text/javascript','.mjs':'text/javascript',
        '.woff2':'font/woff2','.gz':'application/octet-stream','.mp3':'audio/mpeg'}
    def end_headers(self):
        self.send_header('Cross-Origin-Opener-Policy','same-origin')
        self.send_header('Cross-Origin-Embedder-Policy','require-corp')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('Cache-Control','no-cache')
        super().end_headers()
    def list_directory(self,path):
        self.send_error(404)
        return None
    def log_message(self,fmt,*args):
        if len(args)>1 and str(args[1]).startswith(('4','5')):super().log_message(fmt,*args)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path('dist'))
    parser.add_argument('--port',type=int,default=4173)
    parser.add_argument('--open',action='store_true')
    a=parser.parse_args()
    folder=a.root.resolve()
    if not (folder/'index.html').is_file():parser.error('没有找到已构建的游戏页面')
    try:
        http=ThreadingHTTPServer(('127.0.0.1',a.port),partial(Game,directory=str(folder)))
    except OSError:
        if not a.open:raise
        http=ThreadingHTTPServer(('127.0.0.1',0),partial(Game,directory=str(folder)))
    url='http://127.0.0.1:%d/' % http.server_port
    print('胧月 · 月影神社  '+url,flush=True)
    print('本地运行中，按 Control + C 关闭。',flush=True)
    if a.open:webbrowser.open(url)
    try:http.serve_forever()
    except KeyboardInterrupt:pass
    finally:http.server_close()
if __name__=='__main__':main()
