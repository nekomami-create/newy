"""リアル系の4つ脚のたぬき。1単位=約10cm、鼻先が z の正。描く: run.ps1 model.py '{"shots":{"q":[0.8]}}'"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from figkit import *
# ---------- 体: 太さの変わる棒をなめらかにつないだ1枚の皮 ----------
STEP = {(-1, 1): .28, (1, 1): -.3, (-1, -1): -.25, (1, -1): .3}      # (左右, 前後)ごとの足の前後ずれ。歩きかけの形
HIND = .88      # 後ろ脚としっぽを前へ寄せる量。大きいほど胴が短い
TOE = (-.165, -.055, .055, .165)
def bones():
    B = [((0, 2.62, -1.4), (0, 2.76, -.5), .92, 1.08), ((0, 2.76, -.5), (0, 2.6, .6), 1.08, 1.1), ((0, 2.6, .6), (0, 2.66, 1.45), 1.1, .88), ((0, 2.8, 1.35), (0, 3.55, 2.4), .92, .7),
         ((0, 3.78, 2.5), (0, 3.8, 2.85), .66, .6), ((0, 3.68, 3.0), (0, 3.53, 3.64), .37, .17), ((0, 3.5, 2.9), (0, 3.39, 3.46), .32, .12)]
    for s in (-1, 1):
        B += [((s * .32, 3.62, 2.62), (s * .34, 3.62, 2.9), .47, .38)]
        d = STEP[s, 1]; B += [((s * .5, 2.4, 1.3), (s * .56, 1.55, 1.1 + d * .25), .5, .24), ((s * .56, 1.55, 1.1 + d * .25), (s * .5, .55, 1.3 + d), .23, .135), ((s * .5, .55, 1.3 + d), (s * .5, .19, 1.42 + d), .135, .15)]
        B += [((s * (.5 + x), .17, 1.5 + d), (s * (.5 + x * 1.5), .12, 1.72 + d - abs(x) * .7), .085, .078) for x in TOE]
        d = STEP[s, -1] + HIND; B += [((s * .45, 2.35, -2.1 + HIND), (s * .6, 1.45, -1.75 + HIND + (d - HIND) * .3), .74, .34), ((s * .6, 1.45, -1.75 + HIND + (d - HIND) * .3), (s * .54, .8, -2.5 + d), .3, .14), ((s * .54, .8, -2.5 + d), (s * .5, .19, -2.3 + d), .135, .14)]
        B += [((s * (.5 + x), .17, -2.2 + d), (s * (.5 + x * 1.5), .12, -1.93 + d - abs(x) * .7), .085, .078) for x in TOE]
    return [tuple(np.array(q, float) for q in b) for b in B]
BONE = bones()
def dist(P, k=.07):
    s = np.zeros(len(P))
    for a, b, r, q in BONE: d = b - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); s += exp(-np.clip((np.linalg.norm(P - a - t[:, None] * d, axis=1) - r - (q - r) * t) / k, -40, 60))
    return -k * np.log(np.maximum(s, 1e-30))
def grad(P, e=.004): return np.stack([dist(P + d) - dist(P - d) for d in np.eye(3) * e], 1) / (2 * e)
def snap(P, up=0., n=8):
    """近くの皮の上へ寄せる"""
    P = np.atleast_2d(np.array(P, float))
    for _ in range(n): g = grad(P); P = P - (g / np.maximum((g * g).sum(1, keepdims=True), .25)) * (dist(P) - up)[:, None] * .85
    return P
def hide(m, col):
    b = bmesh.new()
    for a, e, r, q in BONE:
        for t in np.linspace(0, 1, max(2, int(np.linalg.norm(e - a) / .12))): bmesh.ops.create_icosphere(b, subdivisions=3, radius=float(r + (q - r) * t), matrix=__import__('mathutils').Matrix.Translation(Vector(W(a + (e - a) * t))))
    me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .04
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); x = e.to_mesh(); V = np.empty(len(x.vertices) * 3, np.float32); x.vertices.foreach_get('co', V); V = U(V.reshape(-1, 3)).astype(float); F = [list(p.vertices) for p in x.polygons]; e.to_mesh_clear(); bpy.data.objects.remove(o)
    V = snap(V); log('skin', len(V)); return mesh('body', V, F, m, col=col(V))
# ---------- 模様 ----------
C = {k: np.array(v, float) for k, v in dict(buff=(188, 138, 84), rust=(166, 98, 50), pale=(226, 204, 166), white=(238, 228, 208), ash=(178, 164, 144), grey=(112, 88, 64), chest=(74, 50, 35), dark=(48, 36, 30), black=(26, 20, 18)).items()}
def seg(P, a, b): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1), t
EY = [None]
def zones(P):
    if EY[0] is None: EY[0] = snap(EYE)[0]
    e = EY[0]; p = P.copy(); p[:, 0] = np.abs(p[:, 0]); n = .05 * noise(P, 3.2, 5) + .03 * noise(P, 8, 6); x, y, z = p.T
    head = ss(2.0, 2.45, z + .5 * (y - 3.2)) * ss(2.75, 3.15, y + .25 * (z - 2.6)); leg = ss(1.7, 1.25, y + 2 * n)
    d, t = seg(p, e + np.array([.03, -.05, 0]), (.5, 3.36, 3.0)); patch = ss(.09, -.05, d - .15 - .13 * t + n * .9)          # 黒は目の下と外側が中心。目の上へは広げない
    d2, _ = seg(p, (.46, 3.34, 3.0), (.2, 3.14, 3.15)); d3, _ = seg(p, (.2, 3.12, 3.15), (0, 3.14, 3.3)); patch = np.maximum(patch, np.maximum(ss(.06, -.05, d2 - .2 + n), ss(.05, -.04, d3 - .17 + n)))   # 口の横からあごの下へ
    side, _ = seg(p, e + np.array([-.1, -.12, .08]), (.24, 3.44, 3.4)); patch = np.maximum(patch, .95 * ss(.06, -.04, side - .13 + n * .6))
    ruff = ss(.55, .15, seg(p, (.74, 3.95, 2.5), (.8, 3.4, 2.4))[0] + n) * head * (1 - patch)
    return dict(head=head, leg=leg, patch=patch * head, muz=ss(3.42, 3.56, z + n * .6 + .35 * (3.55 - y)) * head * ss(.05, .11, x + n * .3 + .3 * ss(3.52, 3.44, y)), chin=ss(3.36, 3.5, z) * ss(3.42, 3.34, y) * head, n=n, x=x, y=y, z=z, e=e,
                brow=ss(.27, .1, np.hypot((x - .42) / 1.5, y - e[1] - .2) + n * .8) * head * ss(2.45, 2.75, z), ruff=ruff)
def tone(P, Q=None):
    q = zones(P); x, y, z, n = q['x'], q['y'], q['z'], q['n']; mix = lambda c, k, w: c + (C[k] - c) * np.clip(w, 0, 1)[:, None]
    c = np.broadcast_to(C['buff'], P.shape).copy(); b = 1 - q['head']
    c = mix(c, 'grey', .6 * ss(.75, .15, x + n * 2) * ss(2.9, 3.4, y + n) * b); c = mix(c, 'rust', .75 * ss(1.0, 1.9, z + n * 2) * b); c = mix(c, 'pale', .55 * ss(.5, .15, np.hypot((z - .75) * .9, (y - 2.75) * .5) + n * 2) * b); c = mix(c, 'pale', .35 * ss(2.4, 1.8, y + n * 2) * ss(1, .4, z) * b)
    band = ss(.42, .16, np.abs(z - 1.3 + .3 * (y - 2.4)) + 2.4 * n) * ss(3.2, 2.35, y + 2 * n); c = mix(c, 'dark', .93 * band * b); c = mix(c, 'ash', .55 * ss(1.7, 2.3, z + n * 3) * ss(2.9, 3.4, y + n * 2) * b); c = mix(c, 'chest', .85 * ss(2.95, 2.3, y + n * 2) * ss(1.45, 1.9, z + n) * b); c = mix(c, 'dark', ss(1.75, 1.35, y + n * 2) * b * .9); c = mix(c, 'dark', q['leg'])
    h = q['head']; c = mix(c, 'ash', .62 * h * (.75 + .25 * ss(2.2, 2.8, z + n * 2))); c = mix(c, 'grey', .55 * h * ss(.2, .06, x + n) * ss(3.0, 3.3, z)); c = mix(c, 'dark', h * .62 * ss(4.05, 4.4, y + n) * ss(.62, .3, x)); c = mix(c, 'pale', q['brow'] * .75); c = mix(c, 'ash', q['ruff'] * .9); c = mix(c, 'pale', q['ruff'] * .55 * ss(3.2, 3.7, y + n * 2)); c = mix(c, 'chest', .85 * h * ss(3.45, 3.05, y + n * 2) * ss(3.1, 2.8, z))
    c = mix(c, 'white', q['muz'] * .72); return mix(mix(c, 'black', q['patch'] * .94), 'pale', q['chin'] * .6)
def coat(P, Q=None):
    """毛1本ずつの色: 差し毛(黒い毛と明るい毛)をまぜる"""
    c = tone(P); q = zones(P); r = rng.random(len(P)); k = (1 - q['head'] * .35) * (1 - q['leg']); c[r < .16 * k] *= .4; b = r > 1 - .3 * k * (1 - q['head'] * .6) * (c.mean(1) > 85); c[b] = c[b] * .3 + C['white'] * .7; return c
def flow(P, Q=None):
    q = zones(P); b = np.stack([.25 * np.sign(P[:, 0]) * 0 + 0 * P[:, 0], -.42 - .5 * ss(2.9, 1.9, P[:, 1]), 0 * P[:, 0] - 1], 1); l = np.array([0, -1, -.12]); h = norm(P - np.array([0, 3.62, 3.95])) + np.array([0, -.12, -.25]); R = q['ruff'][:, None]; h = h * (1 - R) + np.stack([np.sign(P[:, 0]) * 1.2, -.25 + .8 * (P[:, 1] - 3.7), 0 * P[:, 0] - .75], 1) * R; H, L = q['head'][:, None], q['leg'][:, None]; paw = ss(.32, .2, P[:, 1])[:, None]
    return (b * (1 - L) + (l * (1 - paw) + np.array([0, -.3, 1]) * paw) * L) * (1 - H) + h * H
def length(P, Q=None):
    q = zones(P); y, z = q['y'], q['z']; b = .5 + .1 * ss(1.0, 2.0, z) + .08 * ss(2.4, 1.8, y); b = b * (1 - q['leg']) + q['leg'] * (.055 + .2 * ss(.8, 1.7, y)); h = .07 + .17 * ss(3.25, 2.8, z) + .3 * ss(2.95, 2.4, z) * ss(4.15, 3.6, y) + .2 * q['ruff']; return (b * (1 - q['head']) + h * q['head']) * (1 - .45 * ss(.35, .15, y))
# ---------- 組み立て ----------
EYE = np.array([.31, 3.86, 3.2]); NOSE = np.array([0, 3.6, 3.79])
def build():
    skin = mat('skin', attr=True, rough=.75, under=.6); hair = mat('hair', attr=True, rough=.48, spec=.35); ink = mat('ink', (17, 13, 13), .4); eye = mat('eye', attr=True, rough=.05, coat=1.); nose = mat('nose', (40, 32, 30), .4, coat=.35, bump=(38, .5)); glint = mat('glint', (255, 255, 255), .2, emit=2.)
    earth = mat('earth', (92, 74, 54), .95, bump=(5, .8)); leaf = mat('leaf', attr=True, rough=.55, both=True); claw = mat('claw', (58, 48, 42), .35)
    with part('body'):
        b = hide(skin, lambda V: tone(V) * .7)
        E = [snap(EYE * np.array([s, 1, 1]))[0] for s in (-1, 1)]; N = [norm(grad(e[None]))[0] for e in E]
        lip = [snap(p, .012)[0] for p in ((.42, 3.42, 3.08), (.29, 3.38, 3.28), (.16, 3.4, 3.52), (.04, 3.43, 3.7))]; lip = lip + [q * np.array([-1, 1, 1]) for q in lip[::-1]]; LP = crom(lip, np.linspace(0, 1, 60))
        def keep(P, Q):
            k = np.ones(len(P), bool)
            for e in E: k &= np.linalg.norm((P - e) / np.array([1.15, .84, 1.]), axis=1) > .098
            f = P[:, 2] > 2.9; k[f] &= np.linalg.norm(P[f] - NOSE + np.array([0, 0, .03]), axis=1) > .108; k[f] &= np.linalg.norm(P[f][:, None] - LP[None], axis=2).min(1) > .026; return k & (P[:, 1] > .06)
        hd = lambda P: zones(P)['head'] > .5
        fur(b, 330000, length, flow, coat, hair, lambda P, Q: keep(P, Q) & ~hd(P), lift=.42, rad=.0062, clump=.5, per=16, web=.3)
        fur(b, 1500000, length, flow, coat, hair, lambda P, Q: hd(P) & keep(P, Q), lift=.38, rad=.0036, clump=.45, per=12, web=.42).name = 'face'
        fur(b, 26000, lambda P, Q: length(P) * 1.38, flow, lambda P, Q: tone(P) * .55, hair, lambda P, Q: (zones(P)['head'] < .3) & (zones(P)['leg'] < .4), lift=.5, rad=.0075, clump=.35, web=.4).name = 'guard'
        for s, e, n in zip((-1, 1), E, N):      # 目: 黒に近い茶色の玉と、黒いふち
            n = norm(n + np.array([s * -.06, .02, .35])); c = e - n * .068; r = .112; u = norm(np.cross([0, 1., 0], n)); v = np.cross(n, u)
            def ecol(P, c=c, n=n): a = np.arccos(np.clip(norm(P - c) @ n, -1, 1)); k = ss(.6, .48, a)[:, None]; return np.array([20, 13, 11.]) * (1 - ss(.98, .9, a))[:, None] * 1 + ss(.98, .9, a)[:, None] * (np.array([112, 68, 34.]) * (1 - k) + np.array([7, 5, 6.]) * k)
            ico(f'eye{s}', lambda w: c + w * r, 5, eye, col=ecol); t = np.linspace(0, 2.12 * pi, 27); al = lambda t: u * (.117 * cos(t))[:, None] + v * (.076 * sin(t) + .012 * s * cos(t))[:, None]
            tube(f'rim{s}', e + n * (.034 - .04 * (cos(t) ** 2))[:, None] + al(t), .013, ink, 80, 10); ball(f'glint{s}', c + norm(n + np.array([-.28, .42, 0])) * r * .985, (.012,) * 3, glint, 3)
        def nz(w): x, y, z = w.T; return np.stack([x * .15 * (1 - .28 * ss(.1, -1, y)), y * .108 - .02 * G(x, .25) * (y > 0), z * .12 + .02 * G(np.abs(x) - .5, .3)], 1) + NOSE - np.stack([0 * x, 0 * x, .045 * (np.hypot(G(np.abs(x) - .55, .2) * G(y + .1, .28), 0) * (z > 0))], 1)
        ico('nose', nz, 5, nose); [ball(f'nost{s}', NOSE + np.array([s * .075, -.022, .085]), (.026, .02, .02), ink, 3) for s in (-1, 1)]; tube('phil', [NOSE + np.array([0, -.1, .06]), snap((0, 3.44, 3.76))[0]], .012, ink, 10); tube('lip', lip, [.004, .011, .013, .013, .011, .004], ink, 80)
        w = []; wr = np.random.default_rng(8)      # ひげ: 黒くて細い
        for s in (-1, 1):
            for i in range(9): a = snap((s * wr.uniform(.13, .26), wr.uniform(3.44, 3.62), wr.uniform(3.3, 3.55)))[0]; L = wr.uniform(.5, .85); d = norm(np.array([s * 1., wr.uniform(-.25, .2), wr.uniform(-.45, .1)])); q = np.linspace(0, 1, 5)[:, None]; w.append(a + d * L * q + np.array([0, -.16, -.1]) * L * q ** 2)
        strands('whisk', np.array(w), np.array([.0065, .006, .005, .0035, .001]), np.full((len(w), 3), 20.), hair)
        for s in (-1, 1):      # 耳: 小さく丸く、ふちが黒い
            with part(f'ear{s}', pivot=(s * .5, 4.05, 2.5), parent='body', motion=[dict(axis=(0, .3, s), amp=.16, period=4.7 + s * .6, pulse=True)]):
                o = np.array([s * .53, 4.3, 2.5]); X, Y = norm(np.array([.88, -.3 * s * s, -.36]) * np.array([s, 1, 1])), norm(np.array([s * .42, .9, -.05])); Z = norm(np.cross(X, Y)) * s; Y = np.cross(Z, X * s) if s > 0 else np.cross(Z, X * s); Y = Y if Y[1] > 0 else -Y; Z = Z if Z[2] > 0 else -Z
                def ear(w): x, y, z = w.T; return o + np.outer(x * .3 * (1 - .3 * ss(-.2, 1, y)), X) + np.outer(y * .36 + .06, Y) + np.outer(z * .12 - .17 * np.maximum(z, 0) * (1 - x * x) - .05 * x * x, Z)
                inner = lambda P: (ss(.23, .16, np.hypot((P - o) @ X, ((P - o) @ Y - .0) * .7)))
                ec = lambda P, Q=None: C['black'] * 1.2 + (C['pale'] - C['black'] * 1.2) * (np.zeros(len(P)) if Q is None else ss(.0, .5, Q @ Z) * inner(P))[:, None]
                h = ico(f'ear{s}', ear, 5, skin, col=lambda P: ec(P) * 1.3); fur(h, 16000, lambda P, Q: .075 + .1 * inner(P) * (Q @ Z > 0), lambda P, Q: Y + .25 * norm(P - o), ec, hair, lift=.4, rad=.0055, clump=.4, web=.3)
        with part('tail', pivot=(0, 2.7, -1.9), parent='body', motion=[dict(axis=(0, 1, .2), amp=.07, period=3.4)]):
            T = [(x, y, z + HIND) for x, y, z in ((0, 2.8, -2.75), (0, 2.65, -3.3), (.03, 2.2, -3.75), (.1, 1.6, -4.02), (.2, 1.08, -4.18))]; tc = crom(T, np.linspace(0, 1, 80)); tt = norm(np.gradient(tc, axis=0)); kd = KDTree(80); [kd.insert(p, i) for i, p in enumerate(tc)]; kd.balance(); ti = lambda P: np.array([kd.find(p)[1] for p in P])      # しっぽ: 短く太い。輪はない
            def tcol(P, Q=None): i = ti(P); t = i / 79 + .04 * noise(P, 3, 2); up = ss(-.1, .25, (P - tc[i]) @ norm(np.array([0, .5, -.9]))); k = np.clip(ss(.5, .85, t) + .45 * up, 0, 1)[:, None]; c = C['buff'] * (1 - k) + C['dark'] * k; c = c.copy(); r = rng.random(len(P)); c[r < .15] *= .5; b = (r > .72) & (k[:, 0] < .5); c[b] = c[b] * .4 + C['white'] * .6; return c
            tl = tube('tail', T, [.34, .36, .4, .36, .12], skin, 60, 28, col=tcol); fur(tl, 90000, lambda P, Q: .5 + .22 * ss(.1, .6, ti(P) / 79), lambda P, Q: tt[ti(P)], tcol, hair, lift=.55, rad=.0075, clump=.5, web=.3)
        for s in (-1, 1):
            for f, z0 in ((1, 1.72), (-1, -1.93 + HIND)):
                for i, x in enumerate(TOE): z = z0 + STEP[s, f] - abs(x) * .7; q = np.array([s * (.5 + x * 1.5), .12, z]); tube(f'claw{s}{f}{i}', [q + np.array([0, .03, .05]), q + np.array([0, .01, .12]), q + np.array([0, -.05, .17])], [.026, .02, .006], claw, 10, 8)
    # 首をひねって、こちらを見る
    ax = norm(np.array([0, .6, .8])); w_ = lambda P: ss(-.25, .95, (P - np.array([0, 2.85, 1.75])) @ ax); th, tz = A.get('look', .55), A.get('tilt', -.05)
    def look(P): w = w_(P) * (P[:, 2] > 0); a, e = th * w, tz * w; d = P - np.array([0, 3.3, 1.95]); x, y = d[:, 0] * cos(e) - d[:, 1] * sin(e), d[:, 1] * cos(e) + d[:, 0] * sin(e); return np.stack([x * cos(a) + d[:, 2] * sin(a), y, d[:, 2] * cos(a) - x * sin(a)], 1) + np.array([0, 3.3, 1.95])
    deform(look, ['body', 'ear-1', 'ear1'])
    # 地面: 苔と枯れ葉
    gr = ico('earth', lambda v: np.stack([v[:, 0] * 3.5, v[:, 1] * .34 - .3 + .05 * noise(v * 3.5, 1.1, 3) * (v[:, 1] > 0), v[:, 2] * 4.0 - .05], 1) - np.array([0, 1, 0]) * (np.maximum(0, v[:, 1] * .34 - .3 + .05 * noise(v * 3.5, 1.1, 3) - .01))[:, None], 6, earth)
    fur(gr, 90000, .13, lambda P, Q: np.stack([noise(P, 1.5, 1), 0 * P[:, 0] + .4, noise(P, 1.5, 2)], 1), lambda P, Q: np.array([92, 104, 52.]) * (1 + .3 * noise(P, 2, 7))[:, None], hair, lambda P, Q: Q[:, 1] > -.2, lift=1.2, rad=.008, clump=.5, per=20, web=.55)
    lr = np.random.default_rng(12)
    for i in range(16):
        a = lr.uniform(0, 2 * pi); r = lr.uniform(.55, .9); c = np.array([cos(a) * r * 3.3, 0, sin(a) * r * 3.8 - .05]); y = .0; q = lr.uniform(0, 6.3); S = lr.uniform(.22, .34); cl = np.array([(176, 84, 38), (198, 134, 48), (138, 74, 40), (160, 52, 36)][i % 4], float)
        def lf(u, v): X = 2 * u - 1; W_ = (sin(pi * np.clip(v, 0, 1) ** .8) ** .8) * .5; l, m_ = (v - .5) * 2 * S, X * W_ * S * 1.3; return c + np.stack([l * cos(q) - m_ * sin(q), y + .05 * X ** 2 + .05 * sin(v * 5 + i) + .03, l * sin(q) + m_ * cos(q)], 1)
        surf(f'leaf{i}', lf, 8, 12, leaf, closed=False, col=lambda P, cl=cl: cl * (1 + .15 * noise(P, 6, i))[:, None], solid=.012)
    sky([(0, (120, 112, 96)), (.32, (232, 224, 204)), (.6, (198, 212, 214)), (1, (132, 164, 190))], .85)
    lamp((-3, 10, 11), (0, 2.4, .5), 5, 2300, (255, 240, 216)); lamp((11, 5, 5), (0, 2.4, 0), 6, 800, (222, 232, 255)); lamp((-5, 9, -11), (0, 2.8, 0), 4, 1700, (255, 226, 180))
run(build)
