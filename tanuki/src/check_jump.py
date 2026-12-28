"""ジャンプと丸くなる動きを撮って並べる。python check_jump.py"""
import functools, http.server, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; O = H / '3d_check'; O.mkdir(exist_ok=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(H / '3d'))); threading.Thread(target=s.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False); g = b.new_page(viewport=dict(width=700, height=700)); bad = []; g.on('console', lambda m: bad.append(m.text) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: bad.append(str(e))); n = 0
    def shot():
        global n; g.screenshot(path=O / f'j{n}.png'); n += 1
    g.goto(f'http://127.0.0.1:{s.server_port}/'); g.wait_for_function('window.ready', timeout=60000); g.click('#spin'); g.click('[data-a="1.5708"]'); g.wait_for_timeout(1200)
    for t in (.32, .47, .6, .76, .92, 1.04, 1.18): g.evaluate(f"act('jump'); window.freeze = {t}"); g.wait_for_timeout(700); shot(); g.evaluate('window.freeze = null'); g.wait_for_timeout(1700)
    g.click('#curl')
    for ms in (450, 450, 2600): g.wait_for_timeout(ms); shot()
    for a in ('.58', '.12', '3.1416'): g.click(f'[data-a="{a}"]'); g.wait_for_timeout(1500); shot()
    print('fps', round(g.evaluate('new Promise(r=>{let n=0,t=performance.now();const f=()=>{n++;const d=performance.now()-t;d>2000?r(n/d*1000):requestAnimationFrame(f)};f()})')))
    g.click('[data-a=".12"]'); g.click('#walk'); g.wait_for_timeout(3500); shot(); g.click('#jump'); g.wait_for_timeout(3000); print('gait back', g.evaluate('live_gait()')); g.click('#curl'); g.set_viewport_size(dict(width=375, height=700)); g.wait_for_timeout(4000); shot(); print('walk off', g.get_attribute('#walk', 'aria-pressed')); b.close()
o = Image.new('RGB', (2000, 1500), 'white')
for i in range(n): x = Image.open(O / f'j{i}.png'); x.thumbnail((400, 400) if x.width == x.height else (400, 500)); o.paste(x, (i % 5 * 400, i // 5 * 500))
o.save(O / 'jump.png'); print('console', bad or 'none')
