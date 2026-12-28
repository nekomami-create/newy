"""オートの視点と季節の切り替わりを撮る。python check_auto.py"""
import functools, http.server, math, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; O = H / '3d_check'; O.mkdir(exist_ok=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(H / '3d'))); threading.Thread(target=s.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False); g = b.new_page(viewport=dict(width=700, height=700)); bad = []; g.on('console', lambda m: bad.append(m.text) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: bad.append(str(e))); o = Image.new('RGB', (2800, 1400), 'white'); n = 0
    def shot():
        global n
        g.screenshot(path=O / 'p.png'); o.paste(Image.open(O / 'p.png'), (n % 4 * 700, n // 4 * 700)); n += 1
    g.goto(f'http://127.0.0.1:{s.server_port}/'); g.wait_for_function('window.ready', timeout=60000)
    g.wait_for_timeout(5000); shot()
    for u, k in ((.42, 8), (.5, 8), (.7, 9), (.95, 11)):
        g.evaluate(f"tourAt({u}, {k})"); g.evaluate("act('look')") if k != 8 else g.evaluate("act('curl')"); g.wait_for_timeout(5500); shot()
    print('season', g.get_attribute('[data-c="0"]', 'aria-pressed')); g.mouse.move(350, 300); g.mouse.down(); g.mouse.move(500, 300, steps=8); g.mouse.up(); g.wait_for_timeout(500); shot(); g.wait_for_timeout(5000); shot(); print('auto after drag', g.get_attribute('#auto', 'aria-pressed'))
    g.mouse.click(350, 250); g.wait_for_timeout(1200); g.click('#jump'); g.wait_for_timeout(300); print('auto after jump', g.get_attribute('#auto', 'aria-pressed')); g.click('#curl'); g.wait_for_timeout(300); print('auto after curl', g.get_attribute('#auto', 'aria-pressed')); g.click('#auto'); g.set_viewport_size(dict(width=375, height=700)); g.wait_for_timeout(2500); shot(); b.close()
o.resize((2000, 1000)).save(O / 'auto.png'); print('console', bad or 'none')
