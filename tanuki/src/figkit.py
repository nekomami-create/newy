"""Blender 5.x で 3D フィギュアを数式から組み立てる道具一式。model.py から `from figkit import *` で使う。
座標は x=右, y=上, z=手前。Blender の軸へは W() で直す。形は全部この座標の点で書く。"""
import bpy, bmesh, json, math, sys, time, traceback
import numpy as np
from contextlib import contextmanager
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
KIT = Path(__file__).resolve().parent
A = json.loads(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else {}
OUT = Path(A.get('out', KIT / 'renders')); OUT.mkdir(parents=True, exist_ok=True)
LOG = open(OUT / 'blender.log', 'w', buffering=1, encoding='utf8'); T0 = time.time()
def log(*a): print(f'{time.time()-T0:6.1f}s', *a, file=LOG)
sin, cos, pi, exp = np.sin, np.cos, np.pi, np.exp
rng = np.random.default_rng(3); WEB = bool(A.get('web'))
W = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)      # -> Blender
U = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)      # <- Blender
def lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): return 255 * np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)     # なめらかな段差
G = lambda x, s: exp(-(x / s) ** 2)                                                    # なめらかな山
norm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
flat = lambda c: (lambda P, Q=None: np.broadcast_to(np.array(c, float), P.shape))      # 1色で塗る関数
def noise(p, f=1.0, seed=0):
    r = np.random.default_rng(seed); return sum(sin(p @ (r.normal(size=3) * f * 1.6) + r.uniform(0, 6.3)) for _ in range(6)) / 6

# ---------- 動く部品 ----------
RIG = {'static': dict(pivot=[0, 0, 0], parent=None)}; CUR = ['static']
@contextmanager
def part(name, pivot=(0, 0, 0), parent='static', motion=None):
    """with part('head', pivot=首の点): の中で作った物がその部品になる。
    motion: ページでの揺れ [dict(axis=(0,0,1), amp=ラジアン, period=秒, phase=0, pulse=False)]。pulse は周期ごとにピクッと1回"""
    RIG.setdefault(name, dict(pivot=[float(x) for x in pivot], parent=parent, motion=motion or [])); CUR.append(name)
    try: yield
    finally: CUR.pop()
def _add(name, data, m, on=None):
    o = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(o); data.materials.append(m); o['rig'] = CUR[-1]
    if on: o['on'] = on
    return o
def _points(o):
    m = o.type == 'MESH'; d = o.data.vertices if m else o.data.attributes['position'].data; k = 'co' if m else 'vector'; a = np.empty(len(d) * 3, np.float32); d.foreach_get(k, a); return d, k, U(a.reshape(-1, 3)).astype(float)
def deform(fn, rigs=None):
    """できあがった形と毛をまとめて曲げる・回す。fn(P)->P。姿勢づけはこれで行う(回転の中心も一緒に動く)"""
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVES') and (rigs is None or o['rig'] in rigs):
            d, k, P = _points(o); d.foreach_set(k, W(fn(P)).astype(np.float32).ravel()); o.data.update() if o.type == 'MESH' else o.data.update_tag()
    for n, r in RIG.items():
        if n != 'static' and (rigs is None or n in rigs): r['pivot'] = fn(np.array([r['pivot']]))[0].tolist()
def turn(pivot, rx=0, ry=0, rz=0):
    """deform に渡す回転。ry>0 で画面右を向き、rz>0 で頭が画面左へ傾く"""
    c, s = math.cos, math.sin; X = np.array([[1, 0, 0], [0, c(rx), -s(rx)], [0, s(rx), c(rx)]]); Y = np.array([[c(ry), 0, s(ry)], [0, 1, 0], [-s(ry), 0, c(ry)]]); Z = np.array([[c(rz), -s(rz), 0], [s(rz), c(rz), 0], [0, 0, 1]])
    p = np.array(pivot, float); return lambda P: (P - p) @ (Y @ X @ Z).T + p

# ---------- 材質 ----------
PAR = {}
def mat(name, col=(200, 200, 200), rough=.6, metal=0, attr=False, sss=0, sheen=0, coat=0, bump=None, spec=.5, emit=0, img=None, both=False, under=1):
    """attr: 頂点の色を使う / bump: (細かさ, 強さ) / img: 画像 / both: 裏も見せる / under: 毛の下の地肌をページで暗くする率"""
    PAR[name] = dict(col=[int(c) for c in col], rough=rough, metal=metal, attr=bool(attr), sss=sss, sheen=sheen, coat=coat, bump=bump, spec=spec, emit=emit, img=str(img) if img else None, both=both, under=under)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); I = b.inputs
    for k, v in {'Base Color': (*lin(col), 1), 'Roughness': rough, 'Metallic': metal, 'Specular IOR Level': spec, 'Sheen Weight': sheen, 'Coat Weight': coat, 'Subsurface Weight': sss, 'Subsurface Scale': .25}.items(): I[k].default_value = v
    if emit: I['Emission Color'].default_value = (*lin(col), 1); I['Emission Strength'].default_value = emit
    if attr: a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'col'; nt.links.new(a.outputs['Color'], I['Base Color'])
    if img: t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(img)); nt.links.new(t.outputs['Color'], I['Base Color'])
    if bump:
        t = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bump[0]; n.inputs['Detail'].default_value = 5; q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump[1]; q.inputs['Distance'].default_value = .05
        nt.links.new(t.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], q.inputs['Height']); nt.links.new(q.outputs[0], I['Normal'])
    return m

# ---------- 形 ----------
def mesh(name, v, f, m, uv=None, col=None, solid=0, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(W(np.asarray(v, float)).tolist(), [], [list(map(int, q)) for q in f]); me.update()
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if col is not None: me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[lin(col), np.ones(len(col))].astype(np.float32).ravel())
    if smooth: me.shade_smooth()
    o = _add(name, me, m)
    if solid: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = solid; s.offset = 0
    return o
def surf(name, f, nu, nv, m, closed=True, col=None, **k):
    """f(u,v)->点。u は横(closed なら1周)、v は上から下。0..1"""
    n = nu if closed else nu + 1; u, v = np.meshgrid(np.arange(n) / nu, np.arange(nv + 1) / nv); P = f(u.ravel(), v.ravel()); F, T = [], []
    for j in range(nv):
        for i in range(nu): a, b = j * n + i, j * n + (i + 1) % n; F.append((a, b, b + n, a + n)); T += [(i / nu, 1 - j / nv), ((i + 1) / nu, 1 - j / nv), ((i + 1) / nu, 1 - (j + 1) / nv), (i / nu, 1 - (j + 1) / nv)]
    return mesh(name, P, F, m, T, col=col(P) if col else None, **k)
def ico(name, f, sub, m, col=None, **k):
    """単位球の点 v(N,3) を f で変形。頭や手など丸い物の基本。sub=5 で約1万点"""
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); b.verts.ensure_lookup_table(); v = np.array([x.co[:] for x in b.verts]); F = [[x.index for x in q.verts] for q in b.faces]; b.free(); P = f(v); return mesh(name, P, F, m, col=col(P) if col else None, **k)
def ball(name, c, r, m, sub=4, **k): return ico(name, lambda v: v * np.array(r, float) + np.array(c, float), sub, m, **k)
def crom(pts, t):
    """点を順に通るなめらかな曲線"""
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); n = len(p) - 3; x = np.clip(t, 0, 1) * n; i = np.minimum(x.astype(int), n - 1); x = (x - i)[..., None]; a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ** 3)
def tube(name, pts, r, m, n=40, k=12, **kw):
    """r は数か [太さ,...]。両端は閉じる"""
    rr = np.atleast_1d(np.asarray(r, float)); C = crom(pts, np.linspace(0, 1, n + 1)); T = norm(np.gradient(C, axis=0)); ref = np.array([0, 0, 1.]) if abs(T[:, 2]).mean() < .8 else np.array([0, 1., 0]); S = norm(np.cross(T, ref)); B = np.cross(S, T)
    def f(u, v): i = np.round(v * n).astype(int); a = u * 2 * pi; q = np.interp(v, np.linspace(0, 1, len(rr)), rr) * np.where((i == 0) | (i == n), .02, 1); return C[i] + S[i] * (cos(a) * q)[:, None] + B[i] * (sin(a) * q)[:, None]
    return surf(name, f, k, n, m, **kw)
def lathe(name, c, ax, prof, m, nu=48, step=.12, **k):
    """ろくろ。prof=[(半径, 軸方向の高さ)...]。長い面も刻む: 刻まないと焼き込む光の点が足りず黒くなる"""
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); e = norm(np.cross(ax, [0, 0, 1.] if abs(ax[2]) < .9 else [1., 0, 0])); g = np.cross(ax, e); p = np.array(prof, float); q = []
    for i, x in enumerate(p):      # 角のすぐ両わきに点を足して、角を立たせる
        near = lambda y: x + (y - x) * min(.4, .02 / max(np.linalg.norm(y - x), 1e-6)); q += [near(y) for y in p[max(i - 1, 0):i]] + [x] + [near(y) for y in p[i + 1:i + 2]]
    q = np.vstack([np.linspace(a, b, max(1, math.ceil(np.linalg.norm(b - a) / step)), endpoint=False) for a, b in zip(q, q[1:])] + [q[-1][None]]); n = len(q) - 1
    def f(u, v): h = q[np.round(v * n).astype(int)]; a = u * 2 * pi; return np.array(c, float) + (e * cos(a)[:, None] + g * sin(a)[:, None]) * np.maximum(h[:, :1], .001) + ax * h[:, 1:]
    return surf(name, f, nu, n, m, **k)
def stick(o):
    """on(x, y, up=0): 正面から見て (x,y) にある、o の表面の点。目鼻口や飾りを面にそわせる"""
    V = _points(o)[2]; t = BVHTree.FromPolygons([Vector(x) for x in V], [tuple(p.vertices) for p in o.data.polygons])
    def on(x, y, up=0.):
        p, n = t.ray_cast(Vector((x, y, 999)), Vector((0, 0, -1)))[:2]
        if p is None: p, n = t.find_nearest(Vector((x, y, V[:, 2].max())))[:2]
        n = np.array(n); return np.array(p) + (n if n[2] > 0 else -n) * up
    return on

# ---------- 毛 ----------
def strands(name, pts, rad, col, m, on=None):
    """pts:(本数, 点数, 3)  col:(本数, 3)"""
    N, K, _ = pts.shape; c = bpy.data.hair_curves.new(name); c.add_curves([K] * N); c.attributes['position'].data.foreach_set('vector', W(pts).astype(np.float32).ravel())
    c.attributes.new('radius', 'FLOAT', 'POINT').data.foreach_set('value', np.broadcast_to(rad, (N, K)).astype(np.float32).ravel()); c.attributes.new('col', 'FLOAT_COLOR', 'CURVE').data.foreach_set('color', np.c_[lin(col), np.ones(N)].astype(np.float32).ravel()); return _add(name, c, m, on)
def fur(o, n, length, flow, col, m, keep=None, lift=.45, rad=.0085, clump=.5, per=14, curl=.12, web=.25):
    """面積に比例して毛を植える。length/flow/col/keep は (毛根P, 法線Q) の関数。web: ページに残す本数の割合(減らした分は太くする)"""
    me = o.data; me.calc_loop_triangles(); v = _points(o)[2]; q = np.empty(len(v) * 3, np.float32); me.vertices.foreach_get('normal', q); q = U(q.reshape(-1, 3)); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); i = rng.choice(len(t), int(n * A.get('fur', 1)), p=ar / ar.sum()); x, y = rng.random((2, len(i), 1)); s = x + y > 1; x, y = np.where(s, 1 - x, x), np.where(s, 1 - y, y)
    P = a[i] * (1 - x - y) + b[i] * x + c[i] * y; Q = norm(q[t[i, 0]] * (1 - x - y) + q[t[i, 1]] * x + q[t[i, 2]] * y)
    if keep is not None: k = keep(P, Q); P, Q = P[k], Q[k]
    n = len(P); L = (length(P, Q) if callable(length) else np.full(n, length)) * rng.uniform(.7, 1.15, n); F = flow(P, Q); F = norm(F - Q * (F * Q).sum(1, keepdims=True)); F = norm(F + rng.normal(0, .16, (n, 3)))
    s = np.linspace(0, 1, 5)[None, :, None]; pts = P[:, None] + L[:, None, None] * (Q[:, None] * lift * s + F[:, None] * (s * .55 + s ** 2 * .5) - Q[:, None] * lift * .45 * s ** 2)
    if clump:      # 近くの毛先を寄せて束にする。これがないと、もやっとした毛になる
        ci = rng.choice(n, max(1, n // per), replace=False); kd = KDTree(len(ci)); [kd.insert(P[j], h) for h, j in enumerate(ci)]; kd.balance(); near = ci[np.array([kd.find(p)[1] for p in P])]; w = clump * exp(-(np.linalg.norm(P - P[near], axis=1) / (.6 * L + .02)) ** 2); pts = pts + (pts[near] - pts) * (w[:, None, None] * s ** 1.6)
    pts = pts + curl * L[:, None, None] * s * rng.normal(0, .5, (n, 1, 3)); c = np.clip(col(P, Q) * rng.normal(1, .09, (n, 1)), 0, 255); CUR.append(o['rig']); h = strands(o.name + '_fur', pts, rad * np.array([1, .95, .8, .55, .12]), c, m, o.name); CUR.pop(); h['web'] = web; return h

# ---------- 光・カメラ ----------
SKY, LAMPS = {}, []
def sky(stops, strength=.9):
    """stops=[(0..1, 色)...]。0=足もと 約.32=地平線 1=空の高い所"""
    SKY.update(stops=[(p, lin(c).tolist()) for p, c in stops], k=strength); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; bg = next(n for n in N if n.type == 'BACKGROUND')
    t, s, r, mr = [N.new('ShaderNode' + x) for x in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'MapRange')]; mr.inputs[1].default_value = -.35; mr.inputs[2].default_value = .75; L.new(t.outputs['Generated'], s.inputs[0]); L.new(s.outputs[2], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0]); L.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
    e = r.color_ramp.elements; e[0].position, e[1].position = stops[0][0], stops[-1][0]; e[0].color, e[1].color = (*lin(stops[0][1]), 1), (*lin(stops[-1][1]), 1)
    for p, c in stops[1:-1]: e.new(p).color = (*lin(c), 1)
def lamp(loc, to, size, power, col=(255, 255, 255)):
    """四角いライト。最初の1つを主役の光にする"""
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = power; l.color = tuple(lin(col)); o = bpy.data.objects.new('a', l); bpy.context.collection.objects.link(o); a, b = np.array(loc, float), np.array(to, float); o.location = Vector(W(a)); o.rotation_euler = (Vector(W(b)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    d = np.linalg.norm(a - b); LAMPS.append(dict(d=((a - b) / d).tolist(), r2=size ** 2 / d ** 2 / pi, c=(lin(col) * power / size ** 2 / pi).tolist()))
def box():
    P = np.vstack([_points(o)[2] for o in bpy.data.objects if o.type == 'MESH']); return dict(lo=float(P[:, 1].min()), hi=float(P[:, 1].max()), r=float(np.hypot(P[:, 0], P[:, 2]).max()))
def setup():
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = A.get('spp', 32); c.use_denoising = True; c.adaptive_threshold = .03; c.max_bounces = 6; s.render.resolution_x, s.render.resolution_y = A.get('res', (800, 800)); s.render.image_settings.file_format = 'PNG'; s.view_settings.view_transform = 'AgX'; s.render.use_persistent_data = True
    try: s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception as e: log('look', e)
    if A.get('gpu'):
        p = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
            try: p.compute_device_type = t; p.get_devices()
            except Exception: continue
            if any(d.type == t for d in p.devices):
                for d in p.devices: d.use = d.type == t
                c.device = 'GPU'; log('gpu', t); break
def shoot(name, ang=0, zoom=1, y=None, hgt=.08, lens=70):
    """ang: 0=前 1.57=横 3.14=後ろ。zoom で寄り、y で見る高さ。何も言わなければ全体が入る"""
    s = bpy.context.scene; b = box(); h = b['hi'] - b['lo']; k = 18 / lens; rx, ry = s.render.resolution_x, s.render.resolution_y; m = max(rx, ry); d = (max(h / 2 / (k * ry / m), b['r'] / (k * rx / m)) * 1.08 + b['r'] * .6) / zoom; t = np.array([0, (b['hi'] + b['lo']) / 2 if y is None else y, 0]); cam = s.camera
    if not cam: cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); s.camera = cam
    cam.data.lens = lens; cam.data.clip_end = 1000; cam.location = Vector(W(t + np.array([sin(ang) * d, hgt * d, cos(ang) * d]))); cam.rotation_euler = (Vector(W(t)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = str(OUT / f'{name}.png'); t0 = time.time(); bpy.ops.render.render(write_still=True); log('render', name, round(time.time() - t0, 1), 's')
def run(build):
    """build() で形と光を作り、shots の絵を描くか、web=1 ならページを書き出す。最後に必ず END と書く"""
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True); build(); log('built', box()); setup()
        if A.get('save'): bpy.ops.wm.save_as_mainfile(filepath=str(OUT / A['save']))
        if WEB: import web_export; web_export.export()
        else:
            for n, a in A.get('shots', dict(front=[0])).items(): shoot(n, *a)
    except Exception: log(traceback.format_exc())
    log('END')
