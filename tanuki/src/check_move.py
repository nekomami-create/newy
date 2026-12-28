"""しぐさを1つずつ出して撮り、並べる。python check_move.py"""
import functools, http.server, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; O = H / '3d_check'; O.mkdir(exist_ok=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(H / '3d'))); threading.Thread(target=s.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False); g = b.new_page(viewport=dict(width=700, height=700)); bad = []; g.on('console', lambda m: bad.append(m.text) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: bad.append(str(e)))
    g.goto(f'http://127.0.0.1:{s.server_port}/'); g.wait_for_function('window.ready', timeout=60000); g.click('#spin'); g.click('[data-a="1.5708"]'); g.wait_for_timeout(1200); f = []
    for i, (n, ms) in enumerate((('look', 1500), ('tilt', 1500), ('sniff', 1900), ('paw', 1200), ('shake', 800), ('shake', 1000))): g.evaluate(f"act('{n}')"); g.wait_for_timeout(ms); g.screenshot(path=O / f'm{i}.png'); f.append(O / f'm{i}.png'); g.wait_for_timeout(300)
    print('fps', round(g.evaluate('new Promise(r=>{let n=0,t=performance.now();const f=()=>{n++;const d=performance.now()-t;d>2000?r(n/d*1000):requestAnimationFrame(f)};f()})')))
    g.click('[data-f="1"]'); g.evaluate("act('walk')"); g.wait_for_timeout(2000); g.mouse.click(350, 300); g.wait_for_timeout(1500); g.screenshot(path=O / 'm6.png'); g.set_viewport_size(dict(width=375, height=700)); g.wait_for_timeout(500); g.screenshot(path=O / 'm7.png'); b.close()
o = Image.new('RGB', (2000, 1000), 'white')
for i in range(8): x = Image.open(O / f'm{i}.png'); x.thumbnail((500, 500)); o.paste(x, (i % 4 * 500, i // 4 * 500))
o.save(O / 'move.png'); print('console', bad or 'none')
