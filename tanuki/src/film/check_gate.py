"""3Dが使えない端末のまねをして、動画ページへ送られるか確かめる。python check_gate.py フォルダかURL"""
import functools, http.server, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
U = sys.argv[1]
if not U.startswith('http'): s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=U)); threading.Thread(target=s.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{s.server_port}/'
CASE = {'普通の端末': '', '古いブラウザ': "HTMLScriptElement.supports=undefined", '3D(WebGL)なし': "{const g=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(t,...a){return /webgl/.test(t)?null:g.call(this,t,...a)}}", '部品の配布元が遮断': 'cdn', '途中で3Dが落ちた': 'lost'}
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False)
    for n, js in CASE.items():
        c = b.new_context(viewport=dict(width=390, height=780)); g = c.new_page(); bad = []; g.on('pageerror', lambda e: bad.append(str(e)[:90]))
        if js == 'cdn': g.route('**cdn.jsdelivr.net/**', lambda r: r.abort())
        elif js and js != 'lost': g.add_init_script(js)
        g.goto(U)
        if n in ('普通の端末', '途中で3Dが落ちた'): g.wait_for_function('window.ready', timeout=40000)
        if js == 'lost': g.evaluate("document.querySelector('canvas').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()")
        g.wait_for_timeout(1500); m = 'movie.html' in g.url; print(n, '→', '動画ページ' if m else '3Dページ', '| 案内', g.locator('#why').is_visible() if m else '-', '| 再生できる', g.evaluate("(async()=>{const v=document.querySelector('video');v.muted=true;await v.play();return v.videoWidth+'x'+v.videoHeight})()") if m else '-', '| 動画リンク残り', g.locator('#alt').count(), bad or '')
        if js == 'cdn': g.screenshot(path=str(Path(__file__).with_name('test') / 'gate.png'))
        c.close()
    b.close()
