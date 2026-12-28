"""歩きの1周期を12コマに分け、脚を大きく並べる。python check_gait.py"""
import functools, http.server, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; O = H / '3d_check'; O.mkdir(exist_ok=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(H / '3d'))); threading.Thread(target=s.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False); g = b.new_page(viewport=dict(width=1100, height=1000)); bad = []; g.on('console', lambda m: bad.append(m.text) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: bad.append(str(e)))
    g.goto(f'http://127.0.0.1:{s.server_port}/'); g.wait_for_function('window.ready', timeout=60000); g.click('#spin'); g.click('[data-a="1.5708"]'); g.click('#walk'); g.wait_for_timeout(2500)
    o = Image.new('RGB', (2400, 1770), 'white')
    for i in range(12): g.evaluate(f'hold = {i / 12}'); g.wait_for_timeout(120); g.screenshot(path=O / 'g.png'); x = Image.open(O / 'g.png').crop((90, 180, 1010, 860)).resize((800, 590)) if i < 0 else Image.open(O / 'g.png').crop((60, 180, 1040, 903)).resize((600, 443)); o.paste(x, (i % 4 * 600, i // 4 * 443))
    b.close()
o.crop((0, 0, 2400, 1329)).save(O / 'gait.png'); print('console', bad or 'none')
