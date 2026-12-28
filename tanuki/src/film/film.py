"""data/ の姿勢を1コマずつ Blender(Cycles) で描く。形の動かし方は viewer.html の pose() と同じ式。
  ..\\run.ps1 film.py '{"out":"...","gpu":1,"from":0,"to":960,"step":1}'   描いてあるコマは飛ばす"""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent))
from figkit import *
import base64
D = H / 'data'; FM = json.loads((D / 'film.json').read_text()); ST = FM['still']; J = json.loads((H.parent / '3d/model.json').read_text()); RAW = base64.b64decode(json.loads((H.parent / '3d/shape.json').read_text())['base64']); inv = 1 / J['q']; f4 = np.float32
arr = lambda t, r: np.frombuffer(RAW, t, r[1], r[0]); V = lambda *a: np.array(a, f4)
def s_(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
mix = lambda a, b, t: a + (b - a) * t
fract = lambda x: x - np.floor(x); h1 = lambda n: fract(sin(n * 12.9898) * 43758.5453).astype(f4)
def h3(p): p = fract(p * .3183099 + .1) * 17; return fract(p[:, 0] * p[:, 1] * p[:, 2] * p.sum(1))
def ns(x):
    i = np.floor(x); f = x - i; f = f * f * (3 - 2 * f); c = lambda *o: h3(i + np.array(o, float)); X, Y, Z = f.T
    return mix(mix(mix(c(0, 0, 0), c(1, 0, 0), X), mix(c(0, 1, 0), c(1, 1, 0), X), Y), mix(mix(c(0, 0, 1), c(1, 0, 1), X), mix(c(0, 1, 1), c(1, 1, 1), X), Y), Z)
# ---------- viewer.html の動き ----------
def puff(p, N):
    x, y, z = p[:, 0], p[:, 1] - 3.3, p[:, 2] - 1.95; X = np.abs(x * .8525 - z * .5227); Z = x * .5227 + z * .8525; h = s_(0, .5, Z) * s_(-.75, -.35, y); cheek = .55 * s_(.35, .75, X) * s_(1.15, .7, Z) * s_(.62, .3, y); body = np.maximum(s_(1.05, 1.9, p[:, 1]), s_(-2.2, -2.5, p[:, 2])); return (N * mix(body, cheek, h) * s_(1.05, .7, y)).astype(f4)
def hinge(y, z, cy, cz, a): c, s = cos(a), sin(a); return cy + (y - cy) * c - (z - cz) * s, cz + (y - cy) * s + (z - cz) * c
def rot(d, k, a):
    c, s = cos(a), sin(a); x, y, z = d; kx, ky, kz = k; q = (kx * x + ky * y + kz * z) * (1 - c); return x * c + (ky * z - kz * y) * s + kx * q, y * c + (kz * x - kx * z) * s + ky * q, z * c + (kx * y - ky * x) * s + kz * q
def pose(P, R, F):
    """P: 点(N,3)  R: その点が付いている根元(N,3)"""
    if F['M'] > .001 or F['E'] > .001:      # 笑顔とあご。口のまわりの点だけ
        dx, dz = R[:, 0], R[:, 2] - 1.95; sx = dx * .8525 - dz * .5227; zz = dx * .5227 + dz * .8525; m = np.nonzero((zz > .7) & (R[:, 1] > 2.9) & (R[:, 1] < 4.2))[0]; X, ry, zz, q = np.abs(sx[m]), R[m, 1], zz[m], P[m].astype(f4); f = s_(.75, 1.05, zz); si = V(.8525, 0, -.5227)
        c = s_(.07, .3, X) * s_(.62, .42, X) * exp(-((ry - 3.42) / .13) ** 2) * f; k = exp(-((X - .5) / .2) ** 2 - ((ry - 3.52) / .16) ** 2) * f; q[:, 1] += F['M'] * (.15 * c + .05 * k); q += si * (F['M'] * np.sign(sx[m]) * (.05 * c + .04 * k))[:, None]
        k = s_(3.43, 3.38, ry) * s_(2.95, 3.1, ry) * s_(1., 1.3, zz) * s_(.5, .34, X); o = V(.523, 3.38, 2.8); q = o + np.stack(rot(tuple((q - o).T), si, F['E'] * k), 1); P = P.copy(); P[m] = q
    x, y, z = (P[:, i].astype(f4) for i in range(3)); rx, ry, rz = R.T; g = V(*F['G']); j = np.array(ST['J'], f4); wx, wy, wz, ww = F['W']; C = F['C']; fb = s_(-.9, .9, z); side = cos(ww - mix(5.34, 6.35, fb)) * wz
    lo = ry < 3.1; m = np.nonzero(lo)[0]; X, Y, Z, a, b, c = x[m], y[m], z[m], rx[m], ry[m], rz[m]; fr = c > 0; i = np.where(a > 0, 1, 0) + np.where(fr, 0, 2); G_, Q = g[i], j[i]; hi = s_(1.5, 2.3, b)
    k = s_(.02, mix(.16, .75, hi), np.abs(a)) * np.where(fr, s_(.1, .6, c) * mix(1., s_(2.3, 1.8, c), s_(1.3, 1.7, b)), s_(0, -.4, c) * s_(-2.5, -2.15, c)); X = X - np.sign(a) * .18 * wz * k * s_(1.6, .4, b)
    Y, Z = hinge(Y, Z, Q[:, 3], Q[:, 2], G_[:, 2] * k * s_(Q[:, 3] + .2, Q[:, 3] - .16, b)); Y, Z = hinge(Y, Z, Q[:, 1], Q[:, 0], G_[:, 1] * k * s_(Q[:, 1] + .34, Q[:, 1] - .28, b)); Y, Z = hinge(Y, Z, np.where(fr, 2.4, 2.35), np.where(fr, 1.3, -1.22), G_[:, 0] * k * s_(3.1, 1.75, b)); x[m], y[m], z[m] = X, Y, Z
    w = s_(-.5, 1., (y - 2.85) * .6 + (z - 1.7) * .8); hx, hy, hz = F['H']; d = x, y - 3, z - 1.75; d = rot(d, (.523, 0, .853), hz * w); d = rot(d, (.853, 0, -.523), hy * w); d = rot(d, (0, 1, 0), hx * w); dn = max(0, hy - .3) * w
    qx, qy, qz = d[0] + .05 * dn, 3 + d[1] - 1.15 * dn - .8 * wz * w - .95 * C * w, 1.75 + d[2] + .3 * dn + .12 * wz * w
    a = (z >= .2) * s_(1.95, 1., y) * (F['P'][0] * s_(.04, .16, x) + F['P'][1] * s_(.04, .16, -x)); qy, qz = hinge(qy, qz, 1.75, 1.15, -a * .5); qy = qy + a * .2
    up = s_(.25, 2.3, y); bx, by, bz, bw = F['B']; e = bx * exp(-((z - .3) / 1.5) ** 2) * s_(1.3, 2.1, y); qx = qx + qx * e; qy = qy + (qy - 2.65) * e; qx = qx + (by + side * mix(.1, .05, fb) * (1 - .7 * w)) * up; qy = qy + mix(wx, wy, fb) + side * mix(.11, .06, fb) * qx * up * (1 - w)
    if abs(bz) > 1e-5: a = bz * sin(bw - z * 1.15) * up * (1 + .35 * w); c, s = cos(a), sin(a); qx, qy = qx * c - (qy - 2.55) * s, 2.55 + qx * s + (qy - 2.55) * c
    if C > .001:
        k1, k2 = max(.001, C * .77), max(.001, C * 1.12); s = np.minimum(qz, 1.5); n = np.clip(qz - 1.5, 0, 1); a = s * k1; b = a + n * k2; t = np.maximum(0, qz - 2.5); dx, dy = (1 - cos(n * k2)) / k2, sin(n * k2) / k2
        cx = (1 - cos(s * k1)) / k1 + dx * cos(a) + dy * sin(a) + t * sin(b); cy = sin(s * k1) / k1 + dy * cos(a) - dx * sin(a) + t * cos(b); lim = .92 / mix(k1, k2, s_(1.2, 1.8, qz) * s_(3.1, 2.5, qz)); X = np.where(qx < lim * .6, qx, lim * (1 - .4 * exp(-np.maximum(0, qx / lim - .6) / .4))); X = mix(qx, X, s_(3.3, 2.7, qz) * s_(0, .5, C))
        Y = qy * (1 - .1 * C); Y = mix(Y, .5 * (Y + .03 + np.sqrt((Y - .03) ** 2 + .03)), s_(0, .4, C)); cx = cx + X * cos(b) - 1.3 * C; cy = cy - X * sin(b); f = 1.05 * C; qx, qy, qz = cx * cos(f) - cy * sin(f), Y, cx * sin(f) + cy * cos(f)
    return np.stack([qx, qy, qz], 1).astype(f4)
gy = lambda x, z: np.minimum(.01, .34 * np.sqrt(np.maximum(0, 1 - x * x / 12.25 - z * z / 16)) - .3)
def slide(c, F):
    x, z = c[:, 0], c[:, 2]; z0 = z + .05; e = .94 - x * x / 12.25; ok = (e - z0 * z0 / 16 > 0) & (c[:, 1] >= -.32); h = 4 * np.sqrt(np.maximum(e, 1e-4)); q = np.mod(z0 - F['S'] + h, 2 * h) - h; o = np.zeros_like(c); o[:, 1] = gy(x, q) - gy(x, z0); o[:, 2] = q - z0; o[~ok] = 0; return o, np.where(ok, 1 - F['F'] * s_(.94, 1., np.abs(q) / h), 1).astype(f4)
MT = lambda F, r: np.array(F['rig'][r], f4).reshape(4, 4).T
app = lambda M, P: P @ M[:3, :3].T + M[:3, 3]
# ---------- 部品 ----------
def newmesh(name, P, T, m, col=None):
    me = bpy.data.meshes.new(name); me.from_pydata(W(P).tolist(), [], T.tolist()); me.shade_smooth(); me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); o = _add(name, me, m)
    if col is not None: paint(o, col)
    return o
from figkit import _add
def paint(o, c): o.data.color_attributes['col'].data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(f4).ravel())
def put(o, P): a = o.data.attributes['position'].data; a.foreach_set('vector', W(P).astype(f4).ravel()); o.data.update() if o.type == 'MESH' else o.data.update_tag()
S4 = np.array([0, .36, .7, 1], f4)
def hairs(name, n, m): c = bpy.data.hair_curves.new(name); c.add_curves([4] * n); c.attributes.new('radius', 'FLOAT', 'POINT'); c.attributes.new('col', 'FLOAT_COLOR', 'CURVE'); return _add(name, c, m)
def hset(o, A_, M_, Z_, rad, F=None, rig=None):
    s = S4[None, :, None]; e = 1 - s; P = (A_[:, None] * e * e + M_[:, None] * 2 * e * s + Z_[:, None] * s * s).reshape(-1, 3)
    if rig is not None: P = pose(app(rig, P), np.repeat(app(rig, A_), 4, 0), F)
    put(o, P); o.data.attributes['radius'].data.foreach_set('value', (rad[:, None] * (1 - .55 * S4 ** 2 - .25 * S4 ** 6)).astype(f4).ravel())
def hcol(o, c): o.data.attributes['col'].data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(f4).ravel())
def main():
    M = {k: mat(k, v['col'], v['rough'], v['metal'], attr=True if k != 'nose' else False, coat=v['coat'], bump=v['bump'] if k == 'nose' else None, spec=v['spec'], emit=v['emit'] if k == 'glint' else 0, both=v['both']) for k, v in J['par'].items()}
    for k in ('flower', 'snow'): M[k] = mat(k, attr=True, rough=.6, spec=.2)
    nt = M['snow'].node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (1, 1, 1, 1); b.inputs['Emission Strength'].default_value = .55
    nt = M['eye'].node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); coat = b.inputs['Coat Weight']; rough = b.inputs['Roughness']; spec = b.inputs['Specular IOR Level']
    nt = M['earth'].node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'at'; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5; n.inputs['Detail'].default_value = 5; bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Distance'].default_value = .05; nt.links.new(a.outputs['Vector'], n.inputs['Vector']); nt.links.new(n.outputs[0], bm.inputs['Height']); nt.links.new(bm.outputs[0], b.inputs['Normal'])
    ms = []
    for q in J['mesh']:
        if q['mat'] == 'leaf': continue
        P = arr(np.int16, q['pos']).reshape(-1, 4)[:, :3] * f4(inv); N = norm(arr(np.int8, q['nor']).reshape(-1, 4)[:, :3].astype(f4)); T = arr(np.uint32 if q['wide'] else np.uint16, q['idx']).reshape(-1, 3); p = J['par'][q['mat']]; c = lin(arr(np.uint8, q['col']).reshape(-1, 4)[:, :3]) if q.get('col') else np.tile(lin(p['col']), (len(P), 1))
        if q['mat'] == 'skin': c = c * p['under']
        o = newmesh(q['rig'] + q['mat'], P, T, M[q['mat']], c); ms.append((o, q['rig'], q['mat'], P, N, c))
        if q['mat'] == 'earth': o.data.attributes.new('at', 'FLOAT_VECTOR', 'POINT')
    log('meshes', sum(len(x[3]) for x in ms)); fs = []
    rd = lambda i, k, t, w: np.fromfile(D / f'fur{i}_{k}.bin', t).reshape(-1, w)
    for i, q in enumerate(ST['fur']):
        a, b, c, tint = rd(i, 'a', np.int16, 4), rd(i, 'b', np.int16, 4), rd(i, 'c', np.int16, 4), rd(i, 'tint', np.uint8, 4); ID = np.arange(len(a)); ok = b[:, 3] > 0; col = (tint[:, :3] / 255) ** 2.2; P = [x[:, :3] * f4(inv) for x in (a, b, c)]; wide = b[:, 3] * f4(inv)
        if q['rig'] == 'static': fs.append(dict(kind='ground', o=hairs('grass', ok.sum(), M['hair']), a=P[0][ok], b=P[1][ok], c=P[2][ok], w=wide[ok], col=col[ok], r=h1(ID)[ok], r2=h1(ID + 5.7)[ok], r3=h1(ID + 2.2)[ok])); continue
        n = norm(rd(i, 'nrm', np.int8, 4)[:, :3].astype(f4)); d = dict(kind='fur', rig=q['rig'], o=hairs('fur' + q['rig'], ok.sum(), M['hair']), a=P[0][ok], b=P[1][ok], c=P[2][ok], w=wide[ok], col=col[ok], n=n[ok]); fs.append(d)
        if q['rig'].startswith('ear'): continue
        u = ok & (ID < int(len(a) * .85)); fs.append(dict(kind='under', rig=q['rig'], o=hairs('under' + q['rig'], u.sum(), M['hair']), a=P[0][u], b=P[1][u], c=P[2][u], w=wide[u], col=col[u], n=n[u], h=[h1(ID + k)[u] for k in (0, 7.3, 3.1, 1.7)]))
    def fcol(d, soft, under): c = d['col']; g = c @ V(.3, .6, .1); pale = V(.52, .43, .32) * ((.55 + .9 * np.sqrt(g)) * s_(.015, .16, g))[:, None]; return mix(c * 1.12, pale, .3) if under else mix(c, pale, .06 * soft[:, None])
    fl = []
    for q in ST['flower']:
        G_, K = np.array(q['pos'], f4).reshape(-1, 3), np.array(q['kind']); I = np.array(q['idx']).reshape(-1, 3); n, k = q['n'], len(G_); r = np.hypot(G_[:, 0], G_[:, 2]); c = np.where((K < .5)[:, None], V(.12, .24, .05) * (.5 + .7 * G_[:, 1:2]), np.where((K < 1.5)[:, None], np.array(q['petal']) * (.62 + .38 * s_(.1, .8, r))[:, None], np.array(q['core']) * (.75 + 1.2 * G_[:, 1:2])))
        o = newmesh('flower', np.tile(G_, (n, 1)), (I[None] + np.arange(n)[:, None, None] * k).reshape(-1, 3), M['flower'], np.tile(c.clip(0, 1), (n, 1))); fl.append((o, G_, K, np.array(q['root'], f4).reshape(-1, 4), np.array(q['bend'], f4).reshape(-1, 4)))
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1); sv = np.array([v.co[:] for v in b.verts], f4); sf = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); sp = np.array(ST['snow'], f4).reshape(-1, 3); ns_ = len(sp); snow = newmesh('snow', np.tile(sv, (ns_, 1)), (sf[None] + np.arange(ns_)[:, None, None] * len(sv)).reshape(-1, 3), M['snow'], np.ones((ns_ * len(sv), 3))); snow.visible_shadow = False
    ec = np.array(ST['eyeC'], f4); er = ST['eyeR']
    # さつまいも、口もとのかけら、笑った口。形と色は viewer.html と同じ式
    for k, r in (('imo', .5), ('grin', .35)): M[k] = mat(k, attr=True, rough=r, spec=.4)
    def grid(U_, V_): i = np.arange(U_)[None] + np.arange(V_)[:, None] * (U_ + 1); i = i.ravel(); return np.concatenate([np.stack([i, i + 1, i + U_ + 1], 1), np.stack([i + 1, i + U_ + 2, i + U_ + 1], 1)])
    U_, V_ = 72, 300; ia, js = np.meshgrid(np.arange(U_ + 1) / U_ * 2 * pi, np.arange(V_ + 1) / V_); ia, js = ia.ravel(), js.ravel(); imo = newmesh('imo', np.zeros((len(ia), 3)), grid(U_, V_), M['imo'], np.ones((len(ia), 3)))
    def tone(q, f): a = sin(q[:, 0] * 37 + 3 * sin(q[:, 1] * 9)) * sin(q[:, 1] * 31 + q[:, 2] * 23); b = sin(q[:, 0] * 95 + q[:, 1] * 60) * sin(q[:, 2] * 88 - q[:, 0] * 40); return mix(mix(V(.24, .022, .05), V(.17, .016, .04), (.5 + .5 * a)[:, None]) * (1 + .2 * b)[:, None], mix(V(.86, .45, .045), V(.92, .60, .11), (.5 + .35 * a + .15 * b)[:, None]), f[:, None])
    def potato(cut):
        rad = lambda s: .29 * np.maximum(0, sin(pi * np.clip(s, 0, 1))) ** .8 * (1 + .07 * sin(s * 8 + 1)); c = np.full(len(ia), 2.) if cut >= 1 else cut + .022 * sin(ia * 3 + cut * 20) + .012 * sin(ia * 7 + 2); e = js - c; k = np.clip(e / .09, 0, 1); q = np.minimum(js, c); r = rad(q) * (1 - k); x = q - .05 * k * (1 + .5 * sin(ia * 4 + k * 9)); p = np.stack([x * 1.3, cos(ia) * r + .07 * sin(pi * x), sin(ia) * r], 1); return p, tone(p, s_(0, .012, e))
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=1); g_ = np.array([v.co[:] for v in b.verts]); gf = np.array([[v.index for v in f.verts] for f in b.faces]); b.free(); r = 1 + .14 * sin(g_[:, 0] * 5 + 1) * sin(g_[:, 1] * 4) + .1 * sin(g_[:, 2] * 7); g_ = (g_ * r[:, None] * V(1, .72, .8)).astype(f4); piece = newmesh('piece', g_, gf, M['imo'], tone(g_ * .3, s_(0, .012, .45 - g_[:, 1])))
    n_, m_ = 80, 30; gu, gv = np.meshgrid(np.arange(n_ + 1) / n_ * 2 - 1, np.arange(m_ + 1) / m_); gu, gv = gu.ravel(), gv.ravel(); au = np.abs(gu); GP = np.stack([gu * .25, 3.415 + .1 * au ** 1.7, np.interp(au * .25, [0, .04, .16, .29], [3.72, 3.7, 3.52, 3.28])], 1).astype(f4)
    tg = s_(0, .12, gv - .5 - 1.5 * gu * gu) * (1 - .45 * s_(.07, 0, au) * s_(1, .6, gv)); gc = mix(np.tile(V(.07, .008, .01), (len(gu), 1)), V(.5, .12, .115) * (.75 + .5 * gv)[:, None], tg[:, None]); gc = mix(V(.006, .006, .006), gc, (s_(.02, .12, np.minimum(gv, 1 - gv)) * s_(1, .86, au))[:, None]); grin = newmesh('grin', GP, grid(n_, m_), M['grin'], gc.clip(0, 1))
    # 光は model.py と同じ。背景だけ、カメラから直接見える所をページの夏・冬の色にする
    sky([(0, (120, 112, 96)), (.32, (232, 224, 204)), (.6, (198, 212, 214)), (1, (132, 164, 190))], .85); lamp((-3, 10, 11), (0, 2.4, .5), 5, 2300, (255, 240, 216)); lamp((11, 5, 5), (0, 2.4, 0), 6, 800, (222, 232, 255)); lamp((-5, 9, -11), (0, 2.8, 0), 4, 1700, (255, 226, 180))
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.visible_camera = False
    w = bpy.context.scene.world.node_tree; N_, L_ = w.nodes, w.links; bg = next(n for n in N_ if n.type == 'BACKGROUND'); out = next(n for n in N_ if n.type == 'OUTPUT_WORLD'); lp, mx, b2, tc, sx, mr, rp = [N_.new('ShaderNode' + k) for k in ('LightPath', 'MixShader', 'Background', 'TexCoord', 'SeparateXYZ', 'MapRange', 'ValToRGB')]
    L_.new(tc.outputs['Window'], sx.inputs[0]); L_.new(sx.outputs[1], mr.inputs[0]); L_.new(mr.outputs[0], rp.inputs[0]); L_.new(rp.outputs[0], b2.inputs[0]); L_.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L_.new(bg.outputs[0], mx.inputs[1]); L_.new(b2.outputs[0], mx.inputs[2]); L_.new(mx.outputs[0], out.inputs[0])
    BG = [np.array(x) for x in (((.20, .27, .15), (.42, .52, .50)), ((.30, .36, .45), (.50, .58, .68)))]
    A.setdefault('res', [1280, 720]); A.setdefault('spp', 12); setup(); s = bpy.context.scene; s.render.use_persistent_data = True; s.cycles.max_bounces = 4; s.cycles.denoising_use_gpu = True; s.cycles.adaptive_threshold = A.get('noise', .08); s.cycles_curves.subdivisions = A.get('sub', 1); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 96; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); s.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(28); cam.data.clip_end = 1000
    def step(F):
        N = F['N']; pr = np.array(F['prints'], f4)
        for o, rig, m, P, Nn, c in ms:
            if rig == 'static':
                r = P + 0; r[:, 1] += N * .1 * s_(-.33, -.1, P[:, 1]); sn = s_(0, .3, N * 1.35 - ns((P + V(0, 0, F['S'])).astype(float) * 1.7)); wc = V(.86, .9, .97) * (.93 + .12 * ns((P + V(0, 0, F['S'])).astype(float) * 1.1))[:, None]
                for px, pz in pr:
                    if abs(px) > 9 or abs(pz - F['S']) > 5: continue
                    d = np.hypot((P[:, 0] - px) / .2, (P[:, 2] - pz + F['S']) / .27); r[:, 1] -= N * .1 * s_(1.1, .5, d); wc = wc * (1 - V(.55, .46, .33) * s_(1, .5, d)[:, None] + .06 * (s_(1.5, 1.15, d) * s_(.95, 1.1, d))[:, None])
                put(o, r); paint(o, mix(c, wc, sn[:, None])); o.data.attributes['at'].data.foreach_set('vector', W(P + V(0, 0, F['S'])).astype(f4).ravel()); bm.inputs['Strength'].default_value = mix(.8, .2, N); continue
            p = app(MT(F, rig), P + Nn * .205 * puff(P, N)[:, None]); put(o, pose(p, p, F))
            if m == 'ink' and F['M'] > .35: e = np.where((np.linalg.norm(P - ec[0], axis=1) < np.linalg.norm(P - ec[1], axis=1))[:, None], ec[0], ec[1]); near = np.linalg.norm(P - e, axis=1) < .17; q = np.where(near[:, None], e, P); p = app(MT(F, rig), q + Nn * (.205 * puff(P, N) * ~near)[:, None]); put(o, pose(p, p, F))      # 笑って閉じた目には丸いふちを出さない
            if m == 'ink' and F['M'] > .02:      # 口が開いたら、閉じた口の線は奥へ引っこめる
                dx, dz = P[:, 0], P[:, 2] - 1.95; X = np.abs(dx * .8525 - dz * .5227); k = (X < .16) & (P[:, 1] > 3.3) & (P[:, 1] < 3.455) & (dx * .5227 + dz * .8525 > 1.4)
                q = pose(p, p, F); q[k] -= V(.5227, 0, .8525) * (.25 * min(1, F['M'] * 4)); put(o, q)
            if m == 'glint': o.hide_render = bool(F['L'] > .3 or F['M'] > .2)
            if m == 'eye': e = np.where((np.linalg.norm(P - ec[0], axis=1) < np.linalg.norm(P - ec[1], axis=1))[:, None], ec[0], ec[1]); lid = (P[:, 1] - e[:, 1]) / er > mix(1.05, -.85, F['L']); cc = np.where(lid[:, None], V(.012, .009, .008), c); k = max(s_(.3, .7, F['L']), s_(.1, .5, F['M']))
            if m == 'eye' and F['M'] > .02:      # 笑うと、まぶたが ⌒ に閉じる
                qx = ((P[:, 0] - e[:, 0]) * .8525 - (P[:, 2] - e[:, 2]) * .5227) / er - .42 * np.sign(e[:, 0] * .8525 - (e[:, 2] - 1.95) * .5227); qy = (P[:, 1] - e[:, 1]) / er; d_ = np.abs(qy - .38 + .95 * qx * qx); hc = V(.05, .037, .028) * ((.8 + .4 * ns(P.astype(float) * np.array([60, 22, 60]))) * (.95 + .3 * qy))[:, None]; cc = np.where((d_ > 1.5 * (1 - s_(0, .6, F['M'])))[:, None], mix(hc, V(.003, .003, .003), s_(.26, .15, d_)[:, None]), cc)
            if m == 'eye': paint(o, cc)
            if m == 'eye': coat.default_value = 1 - k; rough.default_value = .05 + .9 * k; spec.default_value = .5 * (1 - k)
        for d in fs:
            o = d['o']; a, b, c = d['a'], d['b'], d['c']
            if d['kind'] == 'ground':
                off, f = slide(a, F); r = d['r']; k = s_(0, .5, N - d['r2'] * .5) if N > 0 else 0 * r; f = f * mix(1.15 + 2 * r ** 3, np.where(r > .985, 2.1, 0), k); T = F['T']; wd = np.stack([sin(T * 1.7 + a[:, 0] * 1.1 + (a[:, 2] - F['S']) * .9), 0 * r, .6 * sin(T * 1.3 + a[:, 0] * .7 - (a[:, 2] - F['S']) * 1.2)], 1) * (.035 * f * f)[:, None]; u = np.zeros_like(a); u[:, 1] = np.linalg.norm(c - a, axis=1) * .35 * np.maximum(0, f - 1); f_ = f[:, None]
                no = f < .02; A_, B_, C_ = a + off, a + (b - a) * f_ + off + u * .5 + wd * .3, a + (c - a) * f_ + off + u + wd
                if no.any(): h = a[no] * V(.8, 0, .8) + V(0, -.12, 0); A_[no], B_[no], C_[no] = h, h + V(0, .01, 0), h + V(.002, .02, 0)      # 長さ0の線は描画を乱すので、短い線にして地面の中へ隠す
                hset(o, A_, B_, C_, np.maximum(d['w'] * np.minimum(1, f * 4), .0005)); r = d['r3'][:, None]; hcol(o, mix(d['col'] * mix(V(.75, 1.25, .6), V(1.35, 1.6, .65), r), V(.34, .25, .12) * (.7 + .6 * r), N)); continue
            if d['kind'] == 'under':
                o.hide_render = bool(N <= .02)
                if N <= .02: continue
            m = puff(a, N); m1 = m[:, None]; n = d['n']; D1, D2 = b - a, c - a; wd = d['w']
            if d['kind'] == 'under': h = d['h']; j = np.stack(h[:3], 1) - .5; j = j - n * (j * n).sum(1, keepdims=True); l = (np.linalg.norm(D2, axis=1) * (.7 + .5 * h[3]) * np.maximum(.03, s_(.05, .5, m)))[:, None]; dr = norm(norm(D2 + 1e-5) * .95 + n * .3 + j * .38); a = a + j * .12 + n * .195 * m1; b = a + dr * l * .5 + n * l * .1; c = a + dr * l + j * l * .08; wd = np.maximum(wd * .8 * s_(0, .05, m), .0004)
            else: a = a + n * .2 * m1; b = a + D1 * (1 + .42 * m1) + n * .11 * m1; c = a + D2 * (1 + .4 * m1) + n * .13 * m1
            hset(o, a, b, c, wd, F, MT(F, d['rig'])); hcol(o, fcol(d, m, d['kind'] == 'under'))
        g = 1 - s_(.05, .55, N)
        for o, G_, K, root, bend in fl:
            o.hide_render = bool(g <= .01)
            if g <= .01: continue
            off, f = slide(root[:, :3], F); f = f * g; b = root[:, :3] + off; h = root[:, 3] * f; a = F['T'] * 1.6 + bend[:, 2]; l = bend[:, :2] + np.stack([sin(a), .7 * cos(a * .8)], 1) * .13; lx = np.stack([l[:, 0], 0 * h, l[:, 1]], 1); top = b + lx * (h * .6)[:, None] + np.stack([0 * h, h, 0 * h], 1); n = norm(lx * 1.3 + V(0, 1, 0)); u = norm(np.cross(n, V(0, 0, 1))); v = np.cross(u, n)
            sy = G_[None, :, 1:2]; stem = b[:, None] * (1 - sy) + top[:, None] * sy + G_[None] * V(1, 0, 1) * (.016 * f)[:, None, None] - lx[:, None] * (h * .25)[:, None, None] * sy * (1 - sy); head = top[:, None] + (u[:, None] * G_[None, :, :1] + n[:, None] * sy + v[:, None] * G_[None, :, 2:]) * (bend[:, 3] * f)[:, None, None]; put(o, np.where((K < .5)[None, :, None], stem, head).reshape(-1, 3))
        imo.hide_render = not F['imo']; piece.hide_render = not F['piece']; grin.hide_render = bool(F['M'] < .02); MW = lambda q: np.array(q, f4).reshape(4, 4).T
        if F['imo']: p, c = potato(F['cut']); put(imo, app(MW(F['imo']), p.astype(f4))); paint(imo, c.clip(0, 1))
        if F['piece']: put(piece, app(MW(F['piece']), g_))
        if F['M'] >= .02:
            h = .19 * F['M'] * (1 - gu * gu); p = GP.copy(); p[:, 1] -= (gv - .12) * h; p += norm(np.stack([p[:, 0] * 2.6, 0 * h - .15, 0 * h + 1], 1)) * .085; p[:, 2] -= .35 * gv * h; d = p - V(0, 3.3, 1.95); x, y = d[:, 0] * .99875 + d[:, 1] * .04998, d[:, 1] * .99875 - d[:, 0] * .04998; z = d[:, 2]; p = np.stack([x * .8525 + z * .5227, y + 3.3, z * .8525 - x * .5227 + 1.95], 1).astype(f4)
            p = app(MT(F, 'body'), p); r = p.copy(); r[:, 1] = 9; put(grin, pose(p, r, F))
        snow.hide_render = bool(N <= .4)
        if N > .4: i = np.arange(ns_); p = sp.copy(); p[:, 1] = np.mod(p[:, 1] - F['T'] * (.55 + .5 * h1(i)), 8) - .15; p[:, 0] += .35 * sin(F['T'] * .7 + i); p[:, 2] += .3 * cos(F['T'] * .6 + i * 1.7); y = p[:, 1]; k = s_(.4, 1, N) * s_(8, 6.8, y) * s_(-.15, .2, y); put(snow, (p[:, None] + sv[None] * ((.018 + .02 * h1(i + 3)) * k)[:, None, None]).reshape(-1, 3))
        lo, hi = mix(BG[0], BG[1], N); e = rp.color_ramp.elements; e[0].color = (*lo, 1); e[1].color = (*hi, 1); c, t = np.array(F['cam']), np.array(F['at']); cam.location = Vector(W(c)); cam.rotation_euler = (Vector(W(t)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    log('ready')
    for i in A.get('list') or range(A.get('from', 0), min(A.get('to', 1 << 30), FM['n']), A.get('step', 1)):
        f = Path(A.get('img', OUT)) / f'f{i:04d}.jpg'      # img: 絵だけ別の場所へ。2つ同時に描く時、記録が混ざらない
        if f.exists() and not A.get('again'): continue
        t = time.time(); step(FM['frames'][i]); t1 = time.time(); s.render.filepath = str(f)[:-4]; bpy.ops.render.render(write_still=True); log('frame', i, 'S', round(FM['frames'][i]['S'], 2), 'prints', [[round(q, 1) for q in p] for p in FM['frames'][i]['prints'][:3]] if A.get('again') else '', round(t1 - t, 1), round(time.time() - t1, 1))
try: bpy.ops.wm.read_factory_settings(use_empty=True); main()
except Exception: log(traceback.format_exc())
log('END')
