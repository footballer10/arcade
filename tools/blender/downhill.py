# Downhill scenery + gear -> games/downhill/models.glb (shapes only; the game keeps its materials / instance colours):
# 'spruceFol' 'spruceSnow' 'spruceTrunk', 'pineFol' 'pineSnow' 'pineTrunk' (origin at the ground), 'rock' + 'rockCap'
# (unit size, centred), 'skiBody' + 'skiTip' (one ski, centred on x=0 like the code ski), 'boardDeck' + 'boardNose'.
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'downhill.glb')
reset()
m = mat('shape', 0xcccccc)
def join(name, objs, smooth=False):
    r = empty(name)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        for md in list(o.modifiers): bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name + 'Mesh'; finish(o, m, smooth=smooth, parent=r); return o

def spiky(r, h, y, droop, star, seg=12, twist=0.0, seed=0):
    random.seed(seed)
    def b(bm):
        apex = bm.verts.new(V(0, y + h / 2, 0)); under = bm.verts.new(V(0, y - h / 2 + h * 0.25, 0)); ring = []
        for i in range(seg * 2):
            a = i / (seg * 2) * math.tau + twist; tip = i % 2 == 0; k = 1 if tip else star
            rr = r * k * (0.92 + random.random() * 0.16)
            ring.append(bm.verts.new(V(math.cos(a) * rr, y - h / 2 - droop * h * (1 if tip else 0.3) * (0.8 + random.random() * 0.4), math.sin(a) * rr)))
        n = len(ring)
        for i in range(n): j = (i + 1) % n; bm.faces.new((ring[i], ring[j], apex)); bm.faces.new((ring[j], ring[i], under))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_from('tier', b)
def tiers(n, y0, y1, r0, r1, hk, droop, star, seed):
    out = []
    for i in range(n):
        f = i / (n - 1); r = r0 + (r1 - r0) * f
        out.append(spiky(r, hk * r, y0 + (y1 - y0) * f, droop, star, twist=i * 0.37, seed=seed + i))
    return out
def trunk(h, r0=0.3, r1=0.16, stubs=0):
    o = [cyl('t', r0, h, (0, h / 2, 0), 8, r2=r1)]
    for k in range(stubs):
        a = k * 2.4; y = h * (0.35 + 0.08 * k)
        s = cyl('stub', 0.06, 0.5, (math.cos(a) * 0.3, y, math.sin(a) * 0.3), 5, r2=0.02); s.rotation_euler = (math.cos(a) * 1.2, 0, -math.sin(a) * 1.2); o.append(s)
    for k in range(5):
        a = k / 5 * math.tau; o.append(cyl('root', 0.12, 0.5, (math.cos(a) * 0.3, 0.12, math.sin(a) * 0.3), 5, r2=0.04))
        o[-1].rotation_euler = (math.sin(a) * 1.1, 0, 0); o[-1].rotation_euler = (-math.sin(a) * 1.0, 0, math.cos(a) * 1.0)
    return o

join('spruceFol', tiers(8, 1.7, 9.0, 2.3, 0.45, 0.75, 0.3, 0.62, 1) + [cyl('top', 0.25, 1.4, (0, 9.6, 0), 6, r2=0.0)])
join('spruceSnow', tiers(8, 1.92, 9.2, 2.0, 0.36, 0.4, 0.22, 0.6, 1))
join('spruceTrunk', trunk(2.4))
join('pineFol', tiers(5, 6.2, 10.6, 1.9, 0.6, 0.8, 0.35, 0.55, 20) + [spiky(1.2, 0.8, 7.2, 0.3, 0.5, 9, 0.5, 30), spiky(1.0, 0.7, 8.6, 0.3, 0.5, 9, 1.1, 40)])
join('pineSnow', tiers(5, 6.45, 10.85, 1.25, 0.38, 0.32, 0.2, 0.55, 20))
join('pineTrunk', trunk(9.6, 0.3, 0.14, stubs=4))
# rock: chunky faceted boulder; snow cap: a lumpy dome
o = ico('rockSrc', 1.0, (0, 0, 0), sub=2); random.seed(5)
for v in o.data.vertices: v.co *= 0.82 + random.random() * 0.3
for v in o.data.vertices:
    if v.co.z < -0.5: v.co.z = -0.5 - (v.co.z + 0.5) * 0.3
join('rock', [o])
c = sphere('cap', 1.0, (0, 0, 0), seg=14, rings=8); random.seed(6)
for v in c.data.vertices:
    if v.co.z < 0.25: v.co.z = 0.25 - (0.25 - v.co.z) * 0.15
    v.co.x *= 0.95 + random.random() * 0.1; v.co.y *= 0.95 + random.random() * 0.1
join('rockCap', [c], smooth=True)
# ski: tapered plank with a binding, and an upturned tip (z forward)
def plank(bm):
    pts = [(-0.75, 0.05), (-0.2, 0.048), (0.3, 0.05), (0.62, 0.056)]
    top = [bm.verts.new(V(sx * w, 0.0175, z)) for z, w in pts for sx in (-1, 1)]
    bot = [bm.verts.new(V(sx * w, -0.0175, z)) for z, w in pts for sx in (-1, 1)]
    for i in range(len(pts) - 1):
        a, b2 = i * 2, i * 2 + 2
        bm.faces.new((top[a], top[a + 1], top[b2 + 1], top[b2])); bm.faces.new((bot[a], bot[b2], bot[b2 + 1], bot[a + 1]))
        bm.faces.new((top[a], top[b2], bot[b2], bot[a])); bm.faces.new((top[a + 1], bot[a + 1], bot[b2 + 1], top[b2 + 1]))
    bm.faces.new((top[0], bot[0], bot[1], top[1])); bm.faces.new((top[-2], top[-1], bot[-1], bot[-2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
p = mesh_from('plank', plank); p.location = V(0, 0.03, -0.1)
bind = box('bind', (0.1, 0.06, 0.22), (0, 0.07, -0.05)); heel = box('heel', (0.09, 0.08, 0.06), (0, 0.08, -0.2))
join('skiBody', [p, bind, heel])
tip = tube('tip', [(0, 0.03, 0.52), (0, 0.04, 0.72), (0, 0.1, 0.9), (0, 0.17, 0.98)], 0.03, None, None)
tip.scale = (1.8, 1, 0.6)
join('skiTip', [tip], smooth=True)
# snowboard: rounded deck (thin along y), two bindings with highbacks; bright nose cap at +z
d = capsule('deck', 0.15, 1.2, (0, 0.04, 0)); d.rotation_euler = (math.pi / 2, 0, 0); d.scale = (1.3, 0.13, 1.0)
parts = [d]
for z in (-0.26, 0.26):
    parts += [box('b', (0.2, 0.05, 0.26), (0, 0.085, z)), box('hb', (0.2, 0.16, 0.04), (0, 0.15, z - 0.12))]
join('boardDeck', parts, smooth=True)
n = sphere('nose', 0.2, (0, 0.06, 0.66), (1.0, 0.18, 0.55), 16, 8)
join('boardNose', [n], smooth=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
