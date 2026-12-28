"""歩きを撮って並べ、足のずれを測る。python check_walk.py"""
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
    g.goto(f'http://127.0.0.1:{s.server_port}/'); g.wait_for_function('window.ready', timeout=60000); g.click('#spin'); g.click('[data-a="1.5708"]'); g.click('#walk'); g.wait_for_timeout(2500); n = 0
    def shot():
        global n; g.screenshot(path=O / f'w{n}.png'); n += 1
    for u in (.05, .3, .55, .8): g.wait_for_function(f'Math.abs(feet[2].u - {u}) < .03', timeout=9000); shot()
    print('fps/ik', g.evaluate('new Promise(r=>{let n=0,e=0,t=performance.now();const f=()=>{n++;e=Math.max(e,...feet.map(x=>x.err));const d=performance.now()-t;d>2500?r([Math.round(n/d*1000),e]):requestAnimationFrame(f)};f()})'))
    g.click('[data-a=".12"]'); g.wait_for_timeout(1500); shot(); g.click('[data-a="3.1416"]'); g.wait_for_timeout(1500); shot()
    g.click('[data-a="1.5708"]'); g.click('#walk'); g.wait_for_timeout(1600); shot(); g.set_viewport_size(dict(width=375, height=700)); g.click('#walk'); g.click('[data-f="1"]'); g.wait_for_timeout(1500); shot(); b.close()
o = Image.new('RGB', (2800, 1400), 'white')
for i in range(n): x = Image.open(O / f'w{i}.png'); o.paste(x, (i % 4 * 700, i // 4 * 700))
o.save(O / 'walk.png'); print('console', bad or 'none')
