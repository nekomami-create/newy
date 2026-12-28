"""しっぽの振りと鳴き声を確かめ、声の高さと強さの図を作る。python check_cry.py"""
import functools, http.server, threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; O = H / '3d_check'; O.mkdir(exist_ok=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(H / '3d'))); threading.Thread(target=s.serve_forever, daemon=True).start()
JS = """()=>{const {CRY,voice}=sound(),R=32000;return CRY.map(c=>{const t0=performance.now(),d=voice(c),ms=performance.now()-t0,pitch=[],spec=[];let pk=0;for(const v of d)pk=Math.max(pk,Math.abs(v));
for(let p=0;p+1024<d.length;p+=1600){let best=0,at=0;for(let l=24;l<90;l++){let a=0,e=0,g=0;for(let i=0;i<900;i++){a+=d[p+i]*d[p+i+l];e+=d[p+i]**2;g+=d[p+i+l]**2}a/=Math.sqrt(e*g)+1e-9;if(a>best){best=a;at=l}}pitch.push(Math.round(R/at))}
for(let p=0;p+1024<d.length;p+=320){const r=[];for(let k=1;k<=80;k++){let x=0,y=0;for(let i=0;i<1024;i+=1){const w=d[p+i]*(.5-.5*Math.cos(2*Math.PI*i/1024)),q=2*Math.PI*k*62.5*i/R;x+=w*Math.cos(q);y+=w*Math.sin(q)}r.push(20*Math.log10(Math.hypot(x,y)+1e-3))}spec.push(r)}return{ms,pk,pitch,spec,nan:d.some(v=>v!==v),end:Math.abs(d[d.length-1])}})}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=False, args=['--mute-audio']); g = b.new_page(viewport=dict(width=700, height=700)); bad = []; g.on('console', lambda m: bad.append(m.text) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: bad.append(str(e))); o = Image.new('RGB', (2800, 1400), 'white'); n = 0
    def shot():
        global n
        g.screenshot(path=O / 'p.png'); o.paste(Image.open(O / 'p.png'), (n % 4 * 700, n // 4 * 700)); n += 1
    g.goto(f'http://127.0.0.1:{s.server_port}/'); g.wait_for_function('window.ready', timeout=60000); g.click('#wag'); print('auto after wag', g.get_attribute('#auto', 'aria-pressed')); g.click('#spin'); g.click('[data-a="3.1416"]'); g.wait_for_timeout(2800); g.click('#wag'); g.wait_for_timeout(900); shot(); g.wait_for_timeout(310); shot(); g.click('[data-a="1.5708"]'); g.wait_for_timeout(2500); g.click('#cry'); g.wait_for_timeout(850); shot(); g.wait_for_timeout(2200); g.click('[data-f="1"]'); g.wait_for_timeout(1500); g.click('#cry'); g.click('#cry'); g.wait_for_timeout(700); shot()
    g.wait_for_timeout(2500); g.click('#curl'); g.wait_for_timeout(2500); g.click('#cry'); g.wait_for_timeout(2500); print('heard (3のはず)', g.evaluate('sound().heard.length'), g.evaluate('sound().state')); g.set_viewport_size(dict(width=375, height=700)); g.click('[data-a="1.5708"]'); g.wait_for_timeout(2000); shot()
    for i, v in enumerate(g.evaluate(JS)):
        print('声', i, '計算ms', round(v['ms']), '最大', round(v['pk'], 2), '終わり', round(v['end'], 4), '壊れ', v['nan'], '高さ', v['pitch']); im = Image.new('L', (len(v['spec']), 80)); im.putdata([max(0, min(255, int((v['spec'][x][79 - y] + 25) * 4))) for y in range(80) for x in range(len(v['spec']))]); o.paste(im.resize((650, 440)).convert('RGB'), (700 + i * 700, 830))
    b.close()
o.resize((2000, 1000)).save(O / 'cry.png'); print('console', bad or 'none')
