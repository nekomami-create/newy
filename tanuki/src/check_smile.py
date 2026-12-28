"""さつまいもを食べる動きを時刻ごとに撮る -> 3d_check/eat.png。python check_eat.py [夏0/冬1]"""
import functools, http.server, io, sys, threading
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; N = sys.argv[1] if len(sys.argv) > 1 else '0'; Z = len(sys.argv) > 2      # 2つ目に何か書くと、口もとへ寄る
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(H / '3d'))); threading.Thread(target=s.serve_forever, daemon=True).start()
t = (H / '3d/index.html').read_text(encoding='utf8'); a = "gl.setAnimationLoop(() => { const raw = clock.getDelta(), dt = min(.05, raw); pace(raw);"; assert t.count(a) == 1
t = t.replace(a, "gl.setAnimationLoop(() => { if (window.ready && !window.go) return; const n = window.go || 0; window.go = 0; for (let i = 1; i < n; i++) { T += 1 / 60; move(1 / 60) } const raw = 1 / 60, dt = raw; window.nose = () => mouthAt(live.uH.value.x, live.uH.value.y).toArray().map(v => +v.toFixed(2)); if (window.zoomed) { const m = mouthAt(live.uH.value.x, live.uH.value.y); orb.minDistance = 1; orb.target.copy(m); cam.position.set(m.x + (window.sx ?? 1.2), m.y + .5, m.z + 2.7) } window.quiet = () => { next = 1e9; auto = false }; ")
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False); g = b.new_page(viewport=dict(width=640, height=480)); bad = []; g.on('pageerror', lambda e: bad.append(str(e))); g.on('console', lambda m: bad.append(m.text) if m.type in ('error', 'warning') else None); U = f'http://127.0.0.1:{s.server_port}/'
    g.route(U, lambda r: r.fulfill(body=t, content_type='text/html; charset=utf-8')); g.goto(U); g.wait_for_function('window.ready', timeout=60000); g.add_style_tag(content='nav,#coat{visibility:hidden}')
    go = lambda n: (g.evaluate(f'window.go={n}'), g.wait_for_function('!window.go'), g.wait_for_timeout(60))
    g.evaluate(f"document.querySelector('[data-c=\"{N}\"]').click()"); go(5); g.evaluate(f'window.zoomed={str(Z).lower()}'); g.evaluate("quiet()"); go(120); g.evaluate("act('eat');quiet()"); o = Image.new('RGB', (1920, 1440)); last = 0
    for k, x in enumerate((9.25, 10.4, 11.2, 12.2)):
        go(round((x - last) * 60)); last = x; im = Image.open(io.BytesIO(g.screenshot())).convert('RGB').resize((960, 720)); ImageDraw.Draw(im).text((6, 4), f'{x}s {g.evaluate("nose()")}', fill='black'); o.paste(im, (k % 2 * 960, k // 2 * 720))
    o.save(H / f'3d_check/smile{N}{"z" if Z else ""}.png'); b.close(); print('console', bad or 'none')
