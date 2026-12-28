"""動画の流れを決め、ページと同じ計算で1コマごとの姿勢を書き出す。
  python plan.py -> data/ (毛・花・姿勢・鳴き声) と preview.png"""
import base64, functools, http.server, io, json, threading, wave
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent; D = H / 'data'; D.mkdir(exist_ok=True); FPS = 24; DUR = 52
# 時刻, しぐさ, 目標の姿勢の上書き
ACTS = [(0, 'look', dict(yaw=-.2, pitch=0, roll=0)), (1.7, 'tilt', dict(yaw=.05, roll=.3)), (3.8, 'walk', dict(yaw=-.45, pitch=.4)), (9.3, 'look', dict(yaw=-.45, pitch=.05, roll=0, sway=0)), (10.2, 'shake', {}), (12.6, 'wag', dict(yaw=-.2)),
        (16.0, 'sniff', dict(yaw=-.35)), (19.0, 'walk', dict(yaw=-.45, pitch=.42)), (23.6, 'look', dict(yaw=-.4, pitch=-.02, roll=0, sway=0)), (24.9, 'jump', {}), (27.1, 'paw', dict(yaw=-.2, sway=-.12, pa=1, pb=0)), (29.6, 'cry', dict(yaw=-.25)), (32.2, 'eat', {}), (44.1, 'curl', {})]
SEASON = [(0, 1), (14.2, 0)]; CRY = (29.6, 0)
# 時刻, 回り込み(度 0=正面 90=体の左側), 見下ろし(度), 距離, 見る所(x, y, z)
CAM = [(0, 30, 6, 15.5, 0, 1.9, 0), (2.6, 24, 4, 9.6, .3, 3.0, 1.6), (4.6, 62, 5, 13.6, 0, 1.9, 0), (8.6, 92, 5, 13.2, 0, 1.8, 0), (10.6, 48, 7, 11.5, .1, 2.3, .8), (12.4, 62, 7, 12.5, 0, 2.1, 0), (14.6, 128, 9, 13.5, 0, 1.9, -.4), (17.4, 66, 13, 11.5, .3, 1.7, 1.0),
       (20.0, 40, 9, 13.2, 0, 1.8, .3), (23.4, 82, 5, 13.4, 0, 1.9, 0), (24.8, 76, 4, 17, 0, 2.7, 0), (26.4, 66, 5, 16.6, 0, 2.6, 0), (28.2, 22, 6, 12.2, .1, 2.55, .8), (30.2, 26, 3, 8.2, .4, 3.3, 1.7), (31.6, 30, 5, 9.4, .3, 2.9, 1.4), (33.0, 44, 9, 11.8, .2, 2.1, 1.2), (34.6, 50, 11, 10.2, .3, 1.95, 1.8), (37.0, 44, 9, 10.0, .3, 2.0, 1.8),
       (39.6, 38, 10, 10.2, .2, 2.0, 1.8), (41.4, 30, 4, 7.6, .5, 3.2, 2.2), (43.6, 27, 3, 6.9, .55, 3.35, 2.3), (46.6, 34, 20, 13.0, 0, 1.3, .3), (52, 14, 17, 9.6, .1, 1.1, .7)]
JS = """
const S_ = u => u * u * (3 - 2 * u), b64 = a => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s) };
window.film = { t: 0, ai: 0, si: 0, setup(P) { this.P = P; setAuto(false); spin(false); turn = null; aim = near = 0; next = 1e9; shakeAt = 1e9 },
  cam(t) { const K = this.P.cam, i = Math.max(0, K.findLastIndex(k => k[0] <= t)), a = K[i], b = K[i + 1] ?? a, z = K[i - 1] ?? a, y = K[i + 2] ?? b, h = b[0] - a[0] || 1, u = min(1, (t - a[0]) / h);      // 行きすぎないなめらかな線
    return a.map((v, k) => { const d = (b[k] - v) / h, d0 = i ? (v - z[k]) / (a[0] - z[0]) : 0, d1 = K[i + 2] ? (y[k] - b[k]) / (y[0] - b[0]) : 0, m = (p, q) => p * q <= 0 ? 0 : 2 * p * q / (p + q), m0 = i ? m(d0, d) : 0, m1 = m(d, d1); return (2 * u ** 3 - 3 * u * u + 1) * v + (u ** 3 - 2 * u * u + u) * h * m0 + (3 * u * u - 2 * u ** 3) * b[k] + (u ** 3 - u * u) * h * m1 }) },
  step(fps) { for (let k = 0; k < 2; k++) { const P = this.P; while (this.si < P.season.length && P.season[this.si][0] <= this.t + 1e-6) { season(P.season[this.si][1]); this.si++ }
      while (this.ai < P.acts.length && P.acts[this.ai][0] <= this.t + 1e-6) { const [, n, o] = P.acts[this.ai++]; act(n); Object.assign(goal, o); if (n === 'cry') cry = CRY[P.cry]; next = 1e9; shakeAt = 1e9 } if (this.ai === 1 && this.t === 0) { Object.assign(now, goal); live.uN.value = coat } tick(1 / fps / 2); this.t += 1 / fps / 2 }
    const c = this.cam(this.t), a = c[1] * PI / 180, e = c[2] * PI / 180; cam.position.set(c[4] + c[3] * sin(a) * cos(e), c[5] + c[3] * sin(e), c[6] + c[3] * cos(a) * cos(e)); cam.up.set(0, 1, 0); cam.lookAt(c[4], c[5], c[6]); cam.updateMatrixWorld(); gl.render(scene, cam);
    const v = k => live[k].value, l = k => v(k).toArray(); return { G: v('uG').map(x => x.toArray()), W: l('uW'), C: v('uC'), N: v('uN'), T: v('uT'), S: v('uS'), F: v('uF'), H: l('uH'), B: l('uB'), P: l('uP'), L: v('uL'), prints: v('prints').map(p => [p.x, p.y]), rig: Object.fromEntries(Object.entries(rigs).map(([k, r]) => (r.updateWorldMatrix(true, true), [k, r.k.matrixWorld.toArray()]))), E: v('uE'), M: v('uM'), cut: cut.value, imo: imo.visible ? (imo.updateMatrixWorld(true), imo.matrixWorld.toArray()) : null, piece: piece.visible ? (piece.updateMatrixWorld(true), piece.matrixWorld.toArray()) : null, cam: cam.position.toArray(), at: c.slice(4) } },
  still() { const o = { J: v4(), fur: [], flower: [], eyeR: live.eyeR.value, eyeC: live.eyeC.value.map(c => c.toArray()) }; function v4() { return live.uJ.value.map(x => x.toArray()) }
    J.fur.forEach(q => { const m = Object.values(rigs).flatMap(r => r.k.children).find(c => c.geometry?.attributes.a?.array.byteOffset === B_(q)); o.fur.push({ rig: q.rig, n: q.n, ...Object.fromEntries(['a', 'b', 'c', 'tint', 'nrm'].filter(k => m.geometry.attributes[k]).map(k => [k, b64(m.geometry.attributes[k].array)])) }) });
    for (const c of rigs.static.k.children) { const g = c.geometry; if (g?.attributes.kind) o.flower.push({ n: g.instanceCount, pos: [...g.attributes.position.array], kind: [...g.attributes.kind.array], idx: [...g.index.array], root: [...g.attributes.root.array], bend: [...g.attributes.bend.array], petal: c.material.uniforms.petal.value.toArray(), core: c.material.uniforms.core.value.toArray() }) }
    o.snow = [...scene.children.find(c => c.isPoints).geometry.attributes.position.array]; return o },
  sound(i) { return b64(voice(CRY[i])) } }; const B_ = q => arr(Int16Array, q.a).byteOffset; tick(0);
"""
html = (H.parent / '3d/index.html').read_text(encoding='utf8')
def rep(a, b):
    global html; assert html.count(a) == 1, a; html = html.replace(a, b)
rep("gl.setAnimationLoop(() => { const raw = clock.getDelta(), dt = min(.05, raw); pace(raw); T += dt; move(dt);", "const tick = (dt => { T += dt; move(dt);"); i = html.rindex('</script>'); html = html[:i] + JS + html[i:]
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
if __name__ == '__main__':
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(S, directory=str(H.parent / '3d'))); threading.Thread(target=s.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{s.server_port}/'
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=False); g = b.new_page(viewport=dict(width=640, height=360)); bad = []; g.on('pageerror', lambda e: bad.append(str(e))); g.on('console', lambda m: bad.append(m.text) if m.type == 'error' else None)
        g.add_init_script("{let s=7;Math.random=()=>(s=s*16807%2147483647)/2147483647}"); g.route(U, lambda r: r.fulfill(body=html, content_type='text/html; charset=utf-8')); g.goto(U); g.wait_for_function('window.film && window.ready', timeout=60000)
        st = g.evaluate('film.still()'); g.evaluate('P=>film.setup(P)', dict(acts=ACTS, season=SEASON, cry=CRY[1], cam=CAM))
        for i, q in enumerate(st['fur']):
            for k in ('a', 'b', 'c', 'tint', 'nrm'):
                if k in q: (D / f'fur{i}_{k}.bin').write_bytes(base64.b64decode(q.pop(k)))
        x = memoryview(base64.b64decode(g.evaluate('i=>film.sound(i)', CRY[1]))).cast('f'); w = wave.open(str(D / 'cry.wav'), 'wb'); w.setparams((1, 2, 32000, 0, 'NONE', '')); w.writeframes(memoryview(__import__('array').array('h', [int(max(-1, min(1, v)) * 32767) for v in x])).tobytes()); w.close()
        g.add_style_tag(content='nav,#coat{visibility:hidden}'); F = []; T = []
        for i in range(FPS * DUR):
            F.append(g.evaluate('f=>film.step(f)', FPS))
            if i % 24 == 12: T.append((i, Image.open(io.BytesIO(g.screenshot())).convert('RGB')))
        b.close()
    (D / 'film.json').write_text(json.dumps(dict(fps=FPS, n=len(F), cry=CRY[0] + .3, still=st, frames=F)))
    im = Image.new('RGB', (8 * 320, -(-len(T) // 8) * 180))
    for k, (i, t) in enumerate(T): t = t.resize((320, 180)); ImageDraw.Draw(t).text((5, 4), f'{i / FPS:.1f}s', fill='black'); im.paste(t, (k % 8 * 320, k // 8 * 180))
    im.save(H / 'preview.png'); print(len(F), 'frames', bad or 'no errors')
