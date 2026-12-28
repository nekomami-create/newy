"""夏毛と冬毛を同じ向きで撮って並べる。python check_coat.py"""
import functools, http.server, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; O = H / '3d_check'; O.mkdir(exist_ok=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(H / '3d'))); threading.Thread(target=s.serve_forever, daemon=True).start()
FPS = 'new Promise(r=>{let n=0,t=performance.now();const f=()=>{n++;const d=performance.now()-t;d>2000?r(n/d*1000):requestAnimationFrame(f)};f()})'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False); g = b.new_page(viewport=dict(width=700, height=700)); bad = []; g.on('console', lambda m: bad.append(m.text) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: bad.append(str(e)))
    g.goto(f'http://127.0.0.1:{s.server_port}/'); g.wait_for_function('window.ready', timeout=60000); print('load s', round(g.evaluate('ready') / 1000, 2), 'lost', g.evaluate('lost')); g.click('#spin'); o = Image.new('RGB', (2800, 2100), 'white')
    for r, c in enumerate('01'):
        g.click(f'[data-c="{c}"]'); g.evaluate("act('look')")
        for i, a in enumerate(('1.5708', '.58', '.12')):
            g.evaluate("act('tilt')"); g.click(f'[data-a="{a}"]'); g.wait_for_timeout(1700); g.screenshot(path=O / 'c.png'); o.paste(Image.open(O / 'c.png'), (i * 700, r * 700))
        g.evaluate("act('tilt')"); g.click('[data-a="3.1416"]'); g.wait_for_timeout(1500); g.screenshot(path=O / 'c.png'); o.paste(Image.open(O / 'c.png'), (2100, r * 700)); print('coat', c, 'fps', round(g.evaluate(FPS)))
    g.click('[data-a="1.5708"]'); g.click('#walk'); g.wait_for_timeout(2200); g.screenshot(path=O / 'c.png'); o.paste(Image.open(O / 'c.png'), (0, 1400)); g.click('#curl'); g.click('[data-a=".58"]'); g.wait_for_timeout(4200); g.screenshot(path=O / 'c.png'); o.paste(Image.open(O / 'c.png'), (700, 1400))
    g.click('[data-a=".12"]'); g.wait_for_timeout(1500); g.screenshot(path=O / 'c.png'); o.paste(Image.open(O / 'c.png'), (1400, 1400)); g.set_viewport_size(dict(width=375, height=700)); g.evaluate("act('look')"); g.wait_for_timeout(2500); g.screenshot(path=O / 'c.png'); o.paste(Image.open(O / 'c.png'), (2100, 1400)); b.close()
o.resize((2000, 1500)).save(O / 'coat.png'); print('console', bad or 'none')
