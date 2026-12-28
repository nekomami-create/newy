"""書き出したページを本物の Chrome で開いて確かめる。python check.py <ページのフォルダ> [絵の置き場所]   (playwright, Pillow が要る)"""
import functools, http.server, sys, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
D = Path(sys.argv[1]).resolve(); O = Path(sys.argv[2] if len(sys.argv) > 2 else D.parent / (D.name + '_check')); O.mkdir(parents=True, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
S = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(D))); threading.Thread(target=S.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False); g = b.new_page(viewport=dict(width=1000, height=1000)); bad = []; g.on('console', lambda m: bad.append(m.text) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: bad.append(str(e)))
    g.goto(f'http://127.0.0.1:{S.server_port}/'); g.wait_for_function('window.ready', timeout=60000); print('load s', round(g.evaluate('window.ready') / 1000, 1))
    print('fps', round(g.evaluate('new Promise(r=>{let n=0,t=performance.now();const f=()=>{n++;const d=performance.now()-t;d>2000?r(n/d*1000):requestAnimationFrame(f)};f()})')))
    for n, a in (('front', '.12'), ('side', '1.5708'), ('back', '3.1416')): g.click(f'[data-a="{a}"]'); g.wait_for_timeout(1500); g.screenshot(path=O / f'{n}.png')
    g.click('[data-f="1"]'); g.wait_for_timeout(2500); g.screenshot(path=O / 'close.png')
    g.click('[data-a=".12"]'); g.wait_for_timeout(2500); g.screenshot(path=O / 'again.png'); g.set_viewport_size(dict(width=375, height=720)); g.wait_for_timeout(800); g.screenshot(path=O / 'phone.png'); b.close()
im = Image.new('RGB', (2500, 1000), 'white'); [im.paste(Image.open(O / f'{n}.png').resize(s), xy) for n, s, xy in (('front', (800, 800), (0, 0)), ('side', (500, 500), (800, 0)), ('back', (500, 500), (800, 500)), ('close', (800, 800), (1300, 0)), ('phone', (375, 720), (2110, 0)))]; im.save(O / 'sheet.png'); print('console', bad or 'none'); print(O / 'sheet.png')
