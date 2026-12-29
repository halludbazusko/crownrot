"""Sculpting, painting, rigging and export helpers shared by every CROWNROT model.

Conventions: metres, Z up, models face -Y (glTF +Z). Left is +X.
Vertex colour RGB is painted albedo (with baked AO and edge wear); alpha is material id / 5.
"""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree

CLOTH, METAL, BONE, FLESH, GLOW, WOOD = 0, 1, 2, 3, 4, 5
STONE = 2  # environment models reuse the ids
R = math.radians


def hexc(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c])


def fbm(p, f=1.0, seed=0.0, octv=3):
    return noise.fractal(Vector((p[0] * f + seed, p[1] * f - seed, p[2] * f + seed * .37)), 0.9, 2.0, octv)


class Part:
    def __init__(s, V, F):
        s.V = np.array(V, float); s.F = [tuple(f) for f in F]
        s.color = np.array([.5, .5, .5]); s.mat = CLOTH; s.w = None; s.wear = 0.0; s.smooth = 40

    def copy(s):
        p = Part(s.V.copy(), list(s.F)); p.color = s.color; p.mat = s.mat; p.w = s.w; p.wear = s.wear; p.smooth = s.smooth
        return p

    def move(s, x=0, y=0, z=0): s.V += np.array([x, y, z]); return s

    def rot(s, rx=0, ry=0, rz=0, at=(0, 0, 0)):
        m = np.array(Euler((R(rx), R(ry), R(rz)), 'XYZ').to_matrix()); a = np.array(at, float)
        s.V = (s.V - a) @ m.T + a; return s

    def scale(s, x, y=None, z=None, at=(0, 0, 0)):
        y = x if y is None else y; z = x if z is None else z
        a = np.array(at, float); s.V = (s.V - a) * np.array([x, y, z]) + a; return s

    def aim(s, frm, to, roll=0):
        """Move a +Z-built part so that its origin is at frm and +Z points to `to`."""
        d = Vector(to) - Vector(frm); q = d.to_track_quat('Z', 'Y')
        m = np.array((q.to_matrix() @ Matrix.Rotation(R(roll), 3, 'Z')))
        s.V = s.V @ m.T + np.array(frm, float); return s

    def rough(s, amp, freq=6, seed=0):
        """Sculpted irregularity; displaces along a cheap vertex normal."""
        N = vnormals(s.V, s.F)
        for i, v in enumerate(s.V): s.V[i] = v + N[i] * fbm(v, freq, seed) * amp
        return s

    def warp(s, fn): s.V = np.array([fn(v.copy()) for v in s.V]); return s

    def paint(s, color, mat=CLOTH, bone=None, wear=None, smooth=None):
        s.color = hexc(color) if isinstance(color, str) else color
        s.mat = mat
        if bone is not None: s.w = bone
        s.wear = wear if wear is not None else {METAL: .55, BONE: .3, WOOD: .15}.get(mat, .1)
        if smooth is not None: s.smooth = smooth
        return s


def vnormals(V, F):
    N = np.zeros_like(V)
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]
        n = np.cross(b - a, c - a)
        if len(f) == 4: n = n + np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[0]])
        for i in f: N[i] += n
    l = np.linalg.norm(N, axis=1); l[l < 1e-12] = 1
    return N / l[:, None]


def frames(P, ref=(1, 0, 0)):
    P = np.array(P, float); n = len(P); T = np.zeros_like(P)
    for i in range(n):
        d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; T[i] = d / (np.linalg.norm(d) + 1e-9)
    ref = np.array(ref, float)
    if abs(np.dot(ref, T[0])) > .95: ref = np.array([0, 1, 0.])
    X = []; x = ref - T[0] * np.dot(ref, T[0]); x /= np.linalg.norm(x)
    for i in range(n):
        x = x - T[i] * np.dot(x, T[i]); x /= np.linalg.norm(x) + 1e-9; X.append(x.copy())
    X = np.array(X); return P, T, X, np.cross(T, X)


def smooth_path(P, rad, sub=2):
    """Catmull-Rom subdivision of a path and its radii."""
    P = [np.array(p, float) for p in P]; r = [np.array(x if hasattr(x, '__len__') else (x, x), float) for x in rad]
    if sub <= 1: return P, r
    oP, oR = [], []
    n = len(P)
    for i in range(n - 1):
        for k in range(sub):
            t = k / sub
            for src, dst in ((P, oP), (r, oR)):
                a, b, c, d = src[max(i - 1, 0)], src[i], src[i + 1], src[min(i + 2, n - 1)]
                dst.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    oP.append(P[-1]); oR.append(r[-1])
    return oP, [np.maximum(x, .001) for x in oR]


def tube(P, rad, seg=10, sub=2, cap=True, sq=2.0, phase=0, ref=(1, 0, 0)):
    """Sweep an ellipse (superellipse exponent sq) along a path. Angle 0 = +X, -90 = front."""
    P, rad = smooth_path(P, rad, sub); P, T, X, Y = frames(P, ref); V = []; F = []
    for i in range(len(P)):
        for k in range(seg):
            a = 2 * math.pi * (k + phase) / seg; c, s = math.cos(a), math.sin(a)
            c = math.copysign(abs(c) ** (2 / sq), c); s = math.copysign(abs(s) ** (2 / sq), s)
            V.append(P[i] + X[i] * c * rad[i][0] + Y[i] * s * rad[i][1])
    n = len(P)
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg; F.append((i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k))
    if cap:
        for i, flip in ((0, True), (n - 1, False)):
            c = len(V); V.append(P[i].copy())
            for k in range(seg):
                a, b = i * seg + k, i * seg + (k + 1) % seg
                F.append((c, b, a) if flip else (c, a, b))
    return Part(V, F)


def lathe(prof, seg=14, **k):
    """prof: list of (radius, z)."""
    return tube([(0, 0, z) for _, z in prof], [max(r, .001) for r, _ in prof], seg=seg, sub=k.pop('sub', 1), **k)


def thicken(grid, thick, closed=False):
    """grid[i][j] -> point; returns a closed slab of the given thickness."""
    G = np.array(grid, float); n, m = G.shape[:2]
    V = G.reshape(-1, 3); q = lambda i, j: i * m + j
    F = [(q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)) for i in range(n - 1) for j in range(m - 1)]
    N = vnormals(V, F); VV = np.vstack([V + N * thick / 2, V - N * thick / 2]); o = len(V)
    FF = list(F) + [(a + o, d + o, c + o, b + o) for a, b, c, d in F]
    for i in range(n - 1):
        FF.append((q(i, 0), q(i + 1, 0), q(i + 1, 0) + o, q(i, 0) + o))
        FF.append((q(i + 1, m - 1), q(i, m - 1), q(i, m - 1) + o, q(i + 1, m - 1) + o))
    for j in range(m - 1):
        FF.append((q(0, j + 1), q(0, j), q(0, j) + o, q(0, j + 1) + o))
        FF.append((q(n - 1, j), q(n - 1, j + 1), q(n - 1, j + 1) + o, q(n - 1, j) + o))
    return Part(VV, FF)


def shell(P, rad, a0, a1, seg=8, thick=.02, sub=2, sq=2.0, ref=(1, 0, 0), ridge=0.0):
    """Curved armour plate: a slice of a tube with thickness. ridge raises the centre line."""
    P, rad = smooth_path(P, rad, sub); P, T, X, Y = frames(P, ref); g = []
    if P[-1][2] < P[0][2] and abs(T[:, 2]).mean() > .5: Y = -Y   # keep -90 = front on downward paths
    for i in range(len(P)):
        row = []
        for k in range(seg + 1):
            u = k / seg; a = R(a0 + (a1 - a0) * u); m = 1 + ridge * max(0, 1 - abs(u - .5) * 5)
            c, s = math.cos(a), math.sin(a)
            c = math.copysign(abs(c) ** (2 / sq), c); s = math.copysign(abs(s) ** (2 / sq), s)
            row.append(P[i] + (X[i] * c * rad[i][0] + Y[i] * s * rad[i][1]) * m)
        g.append(row)
    return thicken(g, thick)


def cloth(fn, nu=10, nv=8, thick=.014, tatter=.25, seed=0, folds=0.0):
    """fn(u,v)->point, v runs down. The hem is torn by `tatter` and the sheet gets vertical folds."""
    rnd = random.Random(seed); hem = [1 - tatter * rnd.random() * (1 if i % 2 else .35) for i in range(nu + 1)]
    g = []
    for j in range(nv + 1):
        row = []
        for i in range(nu + 1):
            u = i / nu; v = j / nv * hem[i]; p = np.array(fn(u, v), float)
            if folds: p = p + np.array([0, 1, 0]) * folds * v * math.sin(u * nu * 1.7 + seed)
            row.append(p)
        g.append(row)
    return thicken(g, thick)


def blade(stations, sub=1):
    """Diamond-section blade along +Z. stations: (z, half_width, half_thickness[, x_offset])"""
    V = []; F = []
    for st in stations:
        z, w, t = st[:3]; x = st[3] if len(st) > 3 else 0
        V += [(x + w, 0, z), (x + w * .35, t, z), (x - w * .35, t, z), (x - w, 0, z), (x - w * .35, -t, z), (x + w * .35, -t, z)]
    n = len(stations)
    for i in range(n - 1):
        for k in range(6):
            k2 = (k + 1) % 6; F.append((i * 6 + k, i * 6 + k2, (i + 1) * 6 + k2, (i + 1) * 6 + k))
    F.append((5, 4, 3, 2, 1, 0)); b = (n - 1) * 6; F.append(tuple(b + k for k in range(6)))
    p = Part(V, F); p.smooth = 12; return p


def box(sx, sy, sz, bevel=.12, div=1):
    """Chamfered block used for masonry; never left untreated, callers roughen it."""
    b = min(sx, sy, sz) * bevel; prof = []
    for z, i in ((0, b), (b, 0), (sz - b, 0), (sz, b)): prof.append((z, i))
    V = []; F = []; cols = []
    for z, ins in prof:
        x, y = sx / 2 - ins, sy / 2 - ins; c = b
        V += [(x, -y + c, z), (x, y - c, z), (x - c, y, z), (-x + c, y, z), (-x, y - c, z), (-x, -y + c, z), (-x + c, -y, z), (x - c, -y, z)]
    for i in range(3):
        for k in range(8):
            k2 = (k + 1) % 8; F.append((i * 8 + k, i * 8 + k2, (i + 1) * 8 + k2, (i + 1) * 8 + k))
    F.append(tuple(reversed(range(8)))); F.append(tuple(24 + k for k in range(8)))
    p = Part(V, F); p.smooth = 25; return p


def horn(P, r0, seg=7, sub=3, r1=.004, power=1.0):
    n = len(P); return tube(P, [r0 * (1 - (i / (n - 1)) ** power) + r1 for i in range(n)], seg=seg, sub=sub)


def rock(r=1.0, seed=0, squash=.7, detail=2):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=r)
    rnd = random.Random(seed); planes = []
    for _ in range(9):
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(); planes.append((d, r * rnd.uniform(.55, .85)))
    V = []
    for v in bm.verts:
        c = v.co.copy()
        for d, h in planes:
            e = c.dot(d) - h
            if e > 0: c -= d * e
        c *= 1 + .12 * noise.noise(c * 2.3 / r + Vector((seed, 0, 0))); V.append((c.x, c.y, c.z * squash))
    F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    p = Part(V, F); p.smooth = 22; return p


def mirror(p):
    q = p.copy(); q.V[:, 0] *= -1; q.F = [tuple(reversed(f)) for f in q.F]
    sw = lambda n: n[:-2] + ('.R' if n.endswith('.L') else '.L') if n[-2:] in ('.L', '.R') else n
    if isinstance(p.w, str): q.w = sw(p.w)
    elif callable(p.w):
        o = p.w; q.w = lambda v: {sw(k): x for k, x in o(np.array([-v[0], v[1], v[2]])).items()}
    return q


def chain_weight(names, pts, axis=2, soft=.5):
    """Smooth weights along a bone chain by coordinate on `axis` (pts = joint coordinates, len(names)+1)."""
    mids = [(pts[i] + pts[i + 1]) / 2 for i in range(len(names))]
    def f(v):
        x = v[axis]; sgn = -1 if mids[0] > mids[-1] else 1
        if x * sgn <= mids[0] * sgn: return {names[0]: 1}
        for i in range(len(mids) - 1):
            if x * sgn <= mids[i + 1] * sgn:
                t = (x - mids[i]) / (mids[i + 1] - mids[i]); return {names[i]: 1 - t, names[i + 1]: t}
        return {names[-1]: 1}
    return f


def joint_weight(a, b, joint, direction, r=.06):
    d = np.array(direction, float); d /= np.linalg.norm(d); j = np.array(joint, float)
    def f(v):
        t = min(1, max(0, np.dot(v - j, d) / (2 * r) + .5)); return {a: 1 - t, b: t}
    return f


# ---------------------------------------------------------------- scene assembly
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30


def build_mesh(name, parts, ao_dist=.5, grime='#17130f', grime_h=.35, mats=None, ao_strength=.85, uvscale=1.0):
    V = np.vstack([p.V for p in parts]); F = []; o = 0; own = []; fown = []
    for k, p in enumerate(parts):
        F += [tuple(i + o for i in f) for f in p.F]; fown += [k] * len(p.F); own += [k] * len(p.V); o += len(p.V)
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.update()
    N = vnormals(V, F)
    bvh = BVHTree.FromPolygons([Vector(v) for v in V], F, epsilon=0)
    rnd = random.Random(1); dirs = []
    while len(dirs) < 22:
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if .1 < d.length < 1: dirs.append(d.normalized())
    # convexity for edge wear
    conv = np.zeros(len(V)); cnt = np.zeros(len(V))
    for f in F:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]; d = V[b] - V[a]; l = np.linalg.norm(d) + 1e-9
            conv[a] -= np.dot(d / l, N[a]); cnt[a] += 1; conv[b] += np.dot(d / l, N[b]); cnt[b] += 1
    conv /= np.maximum(cnt, 1)
    col = np.zeros((len(V), 4)); gr = hexc(grime)
    zmin = V[:, 2].min()
    for i, v in enumerate(V):
        p = parts[own[i]]; c = p.color(v, N[i]) if callable(p.color) else p.color.copy()
        if p.mat != GLOW:
            n = Vector(N[i]); org = Vector(v) + n * .004 + n * ao_dist * .01; hit = 0; tot = 0
            for d in dirs:
                k = d.dot(n)
                if k < 0: d = -d; k = -k
                tot += k; h = bvh.ray_cast(org, d, ao_dist)
                if h[0] is not None: hit += k * (1 - h[3] / ao_dist) ** .5
            ao = 1 - ao_strength * hit / max(tot, 1e-6)
            c = c * (1 + .28 * fbm(v, 5, own[i] * .7)) * (.25 + .75 * ao) * (.86 + .22 * max(0, N[i][2]))
            c = c + (np.array([.75, .78, .8]) * .5 + c * .8) * p.wear * max(0, min(1, (conv[i] - .22) * 2.2)) * (.5 + .5 * fbm(v, 9, 3) + .3)
            if grime_h > 0:
                g = max(0, 1 - (v[2] - zmin) / grime_h) * .6; c = c * (1 - g) + gr * g
        col[i, :3] = np.clip(c, 0, 1); col[i, 3] = p.mat / 5
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', col.astype(np.float32).ravel())
    me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0
    uv = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda k: abs(n[k])); a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for li in poly.loop_indices:
            v = V[me.loops[li].vertex_index]; uv.data[li].uv = (v[a] * uvscale, 1 - v[b] * uvscale)
        poly.use_smooth = True
    # sharp edges by per-part angle
    ang = {}
    fn = [p.normal.copy() for p in me.polygons]
    for pi, p in enumerate(me.polygons):
        for ek in p.edge_keys: ang.setdefault(ek, []).append(pi)
    sharp = me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE'); vals = [False] * len(me.edges)
    for e in me.edges:
        fs = ang.get(tuple(sorted(e.vertices)), [])
        if len(fs) == 2 and fn[fs[0]].length > 0 and fn[fs[1]].length > 0:
            vals[e.index] = math.degrees(fn[fs[0]].angle(fn[fs[1]], 0)) > parts[fown[fs[0]]].smooth
    sharp.data.foreach_set('value', vals)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    mt = bpy.data.materials.get('Body') or bpy.data.materials.new('Body'); me.materials.append(mt)
    ob['tris'] = sum(len(f) - 2 for f in F)
    return ob, V, own


def rig(ob, V, own, parts, bones):
    """bones: ordered dict name -> (head, tail, parent)"""
    ad = bpy.data.armatures.new('Rig'); arm = bpy.data.objects.new('Rig', ad); bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, t, p) in bones.items():
        b = ad.edit_bones.new(n); b.head = h; b.tail = t
        if p: b.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    groups = {n: ob.vertex_groups.new(name=n) for n in bones}
    for i, v in enumerate(V):
        w = parts[own[i]].w
        w = {w: 1.0} if isinstance(w, str) else w(v) if callable(w) else {'root': 1.0}
        for b, x in w.items():
            if x > .01: groups[b].add([i], x, 'REPLACE')
    ob.parent = arm; m = ob.modifiers.new('Armature', 'ARMATURE'); m.object = arm
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    return arm


def animate(arm, clips):
    """clips: name -> [(frame, pose)], pose: bone -> (rx,ry,rz[,x,y,z]) in armature axes, degrees / metres."""
    arm.animation_data_create()
    rest = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}
    for name, keys in clips.items():
        act = bpy.data.actions.new(name); act.use_fake_user = True; arm.animation_data.action = act
        used = set(b for _, p in keys for b in p) | {'root'}
        for fr, pose in keys:
            for b in arm.pose.bones:
                if b.name not in used: continue
                p = pose.get(b.name, (0, 0, 0)); B = rest[b.name]
                m = B.inverted() @ Euler((R(p[0]), R(p[1]), R(p[2])), 'XYZ').to_matrix() @ B
                q = m.to_quaternion()
                if b.name + '_q' in arm and arm[b.name + '_q'] is not None:
                    prev = Vector(arm[b.name + '_q'])
                    if prev.dot(Vector(q)) < 0: q = -q
                arm[b.name + '_q'] = tuple(q)
                b.rotation_quaternion = q; b.keyframe_insert('rotation_quaternion', frame=fr)
                if len(p) > 3:
                    b.location = B.inverted() @ Vector(p[3:6]); b.keyframe_insert('location', frame=fr)
                elif any(len(k[1].get(b.name, ())) > 3 for k in keys):
                    b.location = (0, 0, 0); b.keyframe_insert('location', frame=fr)
        for b in arm.pose.bones:
            b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
            arm[b.name + '_q'] = None
    for k in list(arm.keys()):
        if k.endswith('_q'): del arm[k]
    arm.animation_data.action = None


def export(path, animated=True):
    kw = dict(filepath=path, export_format='GLB', export_vertex_color='ACTIVE', export_yup=True, export_apply=not animated,
              export_normals=True, export_texcoords=True, export_extras=False)
    if animated: kw.update(export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_skins=True,
                           export_optimize_animation_size=False)
    else: kw.update(export_animations=False)
    bpy.ops.export_scene.gltf(**kw)


def preview(path, obs, size=(1100, 620), frame=None, action=None, arm=None, azim=-32, elev=16, pad=1.12):
    """EEVEE turntable still using the painted vertex colours."""
    sc = bpy.context.scene; mt = bpy.data.materials['Body']; mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    nt.links.new(a.outputs['Color'], b.inputs['Base Color']); nt.links.new(b.outputs[0], o.inputs[0]); b.inputs['Roughness'].default_value = .65
    if arm and action:
        arm.animation_data.action = bpy.data.actions[action]
        if hasattr(arm.animation_data, 'action_slot') and arm.animation_data.action_slot is None: arm.animation_data.action_slot = bpy.data.actions[action].slots[0]
        sc.frame_set(frame or 0)
    lo = np.array([1e9] * 3); hi = -lo
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in obs:
        e = ob.evaluated_get(dg)
        for c in e.bound_box:
            w = np.array(ob.matrix_world @ Vector(c)); lo = np.minimum(lo, w); hi = np.maximum(hi, w)
    c = (lo + hi) / 2; ext = np.linalg.norm(hi - lo) / 2
    cam = bpy.data.objects.get('Cam')
    if not cam:
        cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
        for n, rot, e, col in (('K', (50, 0, -50), 4, (1, .95, .85)), ('F', (60, 0, 120), 2.5, (.5, .65, 1)), ('T', (10, 0, 0), 1, (1, 1, 1))):
            l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.color = col; lo_ = bpy.data.objects.new(n, l); lo_.rotation_euler = [R(x) for x in rot]; sc.collection.objects.link(lo_)
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        bg = w.node_tree.nodes.get('Background')
        if bg: bg.inputs[0].default_value = (.12, .14, .18, 1)
    d = Vector((math.sin(R(azim)) * math.cos(R(elev)), -math.cos(R(azim)) * math.cos(R(elev)), math.sin(R(elev))))
    cam.location = Vector(c) + d * 60; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.data.clip_end = 200
    cam.data.ortho_scale = ext * 2 * pad * max(1, size[0] / size[1] * .62)
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = path
    sc.view_settings.view_transform = 'Standard'; bpy.ops.render.render(write_still=True)
