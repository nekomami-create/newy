"""できた形をブラウザ用に書き出す(figkit.run から web=1 で呼ばれる)。
光は Cycles で計算して頂点に焼き込み、毛は1本ずつ「根元・中ほど・先」の3点にする。出力: OUT/index.html, model.json, shape.json, 画像"""
import base64, shutil
import figkit as K
from figkit import *
def export():
    upd = bpy.context.view_layer.update; upd(); dg = bpy.context.evaluated_depsgraph_get(); items = []; b = box()
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.calc_loop_triangles(); n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', a); p = U(a.reshape(-1, 3)).astype(float)   # 厚みなどを付けたあとの形
        t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); m = o.data.materials[0].name; q = PAR[m]; col = np.tile(np.array(q['col'], float), (n, 1)); uv = None
        if q['attr']: a = np.empty(n * 4, np.float32); me.color_attributes['col'].data.foreach_get('color', a); col = srgb(a.reshape(-1, 4)[:, :3])
        f = np.zeros_like(p); T = t.reshape(-1, 3); x = np.cross(p[T[:, 1]] - p[T[:, 0]], p[T[:, 2]] - p[T[:, 0]]); [np.add.at(f, T[:, k], x) for k in range(3)]; N = norm(f)
        if q['img']:   # 画像の継ぎ目では点を分ける
            l = np.empty(len(t), np.int32); me.loop_triangles.foreach_get('loops', l); w = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', w); w = w.reshape(-1, 2)[l]; _, i, inv = np.unique(np.c_[t, np.round(w * 4096)].astype(np.int64), axis=0, return_index=True, return_inverse=True); p, N, col, uv, t = p[t[i]], N[t[i]], col[t[i]], w[i], inv.ravel()
            assert uv.min() > -1e-3 and uv.max() < 1.001, f'{o.name}: uv は 0..1 に収める'
        items.append(dict(name=o.name, rig=o['rig'], mat=m, p=p, n=N, t=t.reshape(-1, 3), col=col, uv=uv))
    base = 0
    for i in items: i['b'] = base; base += len(i['p'])
    P, T, C = np.vstack([i['p'] for i in items]), np.vstack([i['t'] + i['b'] for i in items]), np.vstack([i['col'] for i in items]); log('verts', len(P), 'tris', len(T))
    # 全部を1つの形にまとめ、色を抜いた明るさだけを焼く
    me = bpy.data.meshes.new('bake'); me.from_pydata(W(P).tolist(), [], T.tolist()); me.update(); me.shade_smooth(); me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[lin(C), np.ones(len(C))].astype(np.float32).ravel()); a = me.color_attributes.new('irr', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a
    me.materials.append(mat('_bake', attr=True, rough=1, spec=0)); PAR.pop('_bake'); bo = bpy.data.objects.new('bake', me); bpy.context.collection.objects.link(bo)
    for o in bpy.data.objects:
        if o is not bo and o.type != 'LIGHT': o.hide_render = True
    bpy.context.view_layer.objects.active = bo; bo.select_set(True); s = bpy.context.scene; s.cycles.samples = A.get('spp', 96); s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.render.bake.margin = 0; upd()
    log('bake', bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')); v = np.empty(len(P) * 4, np.float32); me.color_attributes['irr'].data.foreach_get('color', v); I = np.nan_to_num(v.reshape(-1, 4)[:, :3]).clip(0).astype(float)
    e = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    for _ in range(2):   # となりと軽くならして、ざらつきを取る
        q, c = I.copy(), np.ones(len(I))
        for x, y in ((0, 1), (1, 0)): np.add.at(q, e[:, x], I[e[:, y]] * .5); np.add.at(c, e[:, x], .5)
        I = q / c[:, None]
    IM = float(np.percentile(I, 99.8)); Q = 32000 / max(np.abs(P).max() * 1.1, 1); BUF, off = [], [0]
    def put(a): x = np.ascontiguousarray(a).tobytes(); x += b'\0' * (-len(x) % 4); BUF.append(x); r = [off[0], int(a.size)]; off[0] += len(x); return r
    enc = lambda x: np.round(255 * np.sqrt((x / IM).clip(0, 1))); q4 = lambda a, d, w=None: np.c_[a, np.zeros(len(a)) if w is None else w].astype(d); qp = lambda p: np.round(p * Q).clip(-32767, 32767)
    J = dict(q=Q, irr=IM, box=b, rig=RIG, sky=SKY, lamps=LAMPS, expo=A.get('expo', 1), par=PAR, mesh=[], fur=[]); grp = {}
    for i in items: grp.setdefault((i['rig'], i['mat']), []).append(i)
    for (r, m), l in grp.items():
        n = 0; F = []
        for i in l: F.append(i['t'] + n); n += len(i['p'])
        cat = lambda k: np.concatenate([i[k] for i in l]); d = dict(rig=r, mat=m, pos=put(q4(qp(cat('p')), np.int16)), nor=put(q4(np.round(cat('n') * 127), np.int8)), irr=put(q4(enc(np.concatenate([I[i['b']:i['b'] + len(i['p'])] for i in l])), np.uint8)))
        if PAR[m]['img']: d['uv'] = put(np.round(cat('uv').clip(0, 1) * 65535).astype(np.uint16))
        elif PAR[m]['attr']: d['col'] = put(q4(cat('col').clip(0, 255), np.uint8))
        d['wide'] = n > 65535; d['idx'] = put(np.vstack(F).astype(np.uint32 if d['wide'] else np.uint16)); J['mesh'].append(d)
    FG = {}; r2 = np.random.default_rng(1); by = {i['name']: i for i in items}
    for o in [o for o in bpy.data.objects if o.type == 'CURVES']:
        c = o.data; N = len(c.curves); p = K._points(o)[2].reshape(N, -1, 3); k = p.shape[1]; a = np.empty(N * k, np.float32); c.attributes['radius'].data.foreach_get('value', a); rad = a.reshape(N, k).max(1); a = np.empty(N * 4, np.float32); c.attributes['col'].data.foreach_get('color', a); col = srgb(a.reshape(N, 4)[:, :3])
        w = o.get('web', 1.); i = r2.permutation(N)[:max(1, int(N * w))]; p, rad, col = p[i], rad[i], col[i]; p0, p2 = p[:, 0], p[:, -1]; mid = p[:, k // 2] if k % 2 else (p[:, k // 2 - 1] + p[:, k // 2]) / 2
        src = [by[o['on']]] if o.get('on') in by else [x for x in items if x['rig'] == o['rig']]; pts = np.vstack([x['p'] for x in src]); idx = np.concatenate([np.arange(x['b'], x['b'] + len(x['p'])) for x in src]); lum = I[idx].mean(1); ok = lum > .12 * np.percentile(lum, 90)   # 埋もれて真っ黒な点からは借りない
        pts, idx = pts[ok], idx[ok]; kd = KDTree(len(pts)); [kd.insert(x, j) for j, x in enumerate(pts)]; kd.balance(); near = idx[np.array([kd.find(x)[1] for x in p0])]
        FG.setdefault(o['rig'], []).append((p0, 2 * mid - (p0 + p2) / 2, p2, rad * w ** -.42, col, I[near], np.full(len(p0), 255 if o.get('on') else 0)))
    for r, l in FG.items():
        c = [np.concatenate(x) for x in zip(*l)]; i = r2.permutation(len(c[0])); p0, p1, p2, w, col, ir, soft = [x[i] for x in c]   # 混ぜておくと、重い端末で後ろから減らせる
        J['fur'].append(dict(rig=r, n=len(p0), a=put(q4(qp(p0), np.int16)), b=put(q4(qp(p1), np.int16, np.round(w * Q).clip(1, 32767))), c=put(q4(qp(p2), np.int16)), col=put(q4(col.clip(0, 255), np.uint8, soft)), irr=put(q4(enc(ir), np.uint8)))); log('fur', r, len(p0))
    for q in PAR.values():
        if q['img']: f = Path(q['img']); shutil.copy(f, OUT / f.name) if f.resolve() != (OUT / f.name).resolve() else None; q['img'] = f.name
    raw = b''.join(BUF); J['size'] = len(raw) * 4 // 3; (OUT / 'model.json').write_text(json.dumps(J, separators=(',', ':'))); (OUT / 'shape.json').write_text(json.dumps(dict(base64=base64.b64encode(raw).decode())))
    esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;'); t = A.get('title', '3Dフィギュア'); h = (KIT / 'viewer.html').read_text(encoding='utf8').replace('__TITLE__', esc(t)).replace('__DESC__', esc(A.get('desc', t + '。指やマウスで回せる3Dフィギュア。'))); (OUT / 'index.html').write_text(h, encoding='utf8'); log('web MB', round(len(raw) * 4 / 3e6, 1))
