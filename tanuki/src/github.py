"""3d/ の中身を GitHub Pages 用のフォルダに書き出す。python github.py <newy の clone>/tanuki"""
import functools, http.server, shutil, sys, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; W = Path(sys.argv[1]); W.mkdir(exist_ok=True); U = 'https://nekomami-create.github.io/newy/tanuki/'; T = 'ホンドタヌキ'; D = '夏の草原と冬の雪原で暮らすホンドタヌキ。指やマウスでくるくる回せます。'
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(H / '3d'))); threading.Thread(target=s.serve_forever, daemon=True).start()
for f in ('model.json', 'shape.json'): shutil.copy(H / '3d' / f, W / f)
t = (H / '3d/index.html').read_text(encoding='utf8'); i = t.index('<meta name="claude:search"'); j = t.index('<meta name="viewport"'); t = t[:i] + f'''<meta name="description" content="{D}">
<meta property="og:type" content="website">
<meta property="og:title" content="{T}">
<meta property="og:description" content="{D}">
<meta property="og:url" content="{U}">
<meta property="og:image" content="{U}ogp.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
''' + t[j:]; a = '<link rel="icon" href="data:,">'; assert t.count(a) == 1
(W / 'index.html').write_text(t.replace(a, '<link rel="icon" type="image/png" href="favicon.png">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">'), encoding='utf8', newline='\n')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False); g = b.new_page(viewport=dict(width=1200, height=630)); g.goto(f'http://127.0.0.1:{s.server_port}/'); g.wait_for_function('window.ready', timeout=60000); g.click('#spin'); g.evaluate("act('tilt')"); g.click('[data-a=".58"]'); g.wait_for_timeout(1600)
    g.add_style_tag(content='nav,#coat{visibility:hidden}'); g.screenshot(path=W / 'f.png'); im = Image.open(W / 'f.png').convert('RGB'); q = im.crop((285, 0, 915, 630)); q.resize((180, 180), 3).save(W / 'apple-touch-icon.png'); q.resize((64, 64), 3).save(W / 'favicon.png')
    g.evaluate("""()=>{document.querySelector('[data-a=".12"]').dataset.a='.75';document.querySelector('[data-a=".75"]').click();act('look')}"""); g.wait_for_timeout(1800); g.screenshot(path=W / 'f.png'); Image.open(W / 'f.png').convert('RGB').save(W / 'ogp.jpg', quality=90); (W / 'f.png').unlink(); b.close()
