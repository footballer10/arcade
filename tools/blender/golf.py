# Mini golf scenery -> games/golf/models.glb: trees 'round' 'pine' 'snowpine' 'palm' 'cactus' 'mesa' 'crystal'
# (origin at the base, ~same size as the code trees; colours c_<hex> become vertex colours), plus 'bush' (r 0.55,
# centred) and 'rock' (r 0.45, centred) shapes that the game tints per instance.
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'golf.glb')
reset()
cur = None
def M(c): return mat('c_%06x' % c, c)
def kind(n):
    global cur; cur = empty(n); return cur
def lumpy(r, loc, c, seed, sc=(1, 1, 1), amt=0.14, sub=2):
    o = ico('l', r, loc, sub=sub, scale=sc); random.seed(seed)
    for v in o.data.vertices: v.co *= 1 - amt / 2 + random.random() * amt
    return finish(o, M(c), parent=cur)
def cone(r, h, y, c, seg=10, jag=0.0, x=0, z=0, seed=0):
    o = cyl('cn', r, h, (x, y, z), seg * (2 if jag else 1), r2=0.0); random.seed(seed)
    if jag:
        for i, v in enumerate(o.data.vertices):
            if v.co.z < 0 and abs(v.co.x) + abs(v.co.y) > 0.01: v.co.x *= 1 - jag * (i % 2); v.co.y *= 1 - jag * (i % 2); v.co.z += jag * 0.6 * (i % 2)
    return finish(o, M(c), parent=cur, smooth=False)
def trunk(h, c=0x8a5a34, r0=0.24, r1=0.16):
    finish(cyl('tr', r0, h, (0, h / 2, 0), 10, r2=r1), M(c), parent=cur)
    for k in range(4):
        a = k / 4 * math.tau + 0.4
        tube('root', [(math.cos(a) * 0.12, 0.25, math.sin(a) * 0.12), (math.cos(a) * 0.34, 0.03, math.sin(a) * 0.34)], 0.08, M(c), cur, taper=[1, 0.5])

kind('round'); trunk(1.4)
tube('br', [(0, 1.0, 0), (0.45, 1.6, 0.1)], 0.07, M(0x8a5a34), cur, taper=[1, 0.6])
lumpy(1.1, (0, 2.15, 0), 0x3fb84a, 1); lumpy(0.78, (0.6, 2.75, 0.25), 0x55cc5a, 2); lumpy(0.7, (-0.62, 2.5, -0.2), 0x36a844, 3)
lumpy(0.6, (0.1, 2.3, 0.7), 0x48c050, 4); lumpy(0.55, (-0.2, 3.05, -0.1), 0x5ed462, 5)
for i, (x, y, z) in enumerate(((0.5, 2.0, 0.85), (-0.7, 2.9, 0.3), (0.95, 2.5, -0.3))): finish(sphere('ap', 0.1, (x, y, z), seg=8, rings=6), M(0xff5a5f), parent=cur)

kind('pine'); trunk(0.9)
for i, (r, h, y, c) in enumerate(((1.2, 1.6, 1.5, 0x2e9c4f), (0.95, 1.4, 2.3, 0x36ad58), (0.68, 1.2, 3.05, 0x40bd62), (0.4, 0.8, 3.65, 0x4ac86a))): cone(r, h, y, c, 10, 0.18, seed=i)

kind('snowpine'); trunk(0.9)
for i, (r, h, y, c) in enumerate(((1.2, 1.6, 1.5, 0x2a8a66), (0.92, 1.4, 2.4, 0x31996f), (0.6, 1.1, 3.2, 0x38a678))):
    cone(r, h, y, c, 10, 0.18, seed=i); cone(r * 0.62, h * 0.45, y + h * 0.28, 0xffffff, 10, 0.12, seed=i + 5)
cone(0.32, 0.5, 3.8, 0xffffff, 8)

kind('palm')
pts = [(k * k * 0.035 * 1.2, 0.05 + k * 0.72, 0) for k in range(6)]
tube('trunk', pts, 0.16, M(0x9a6a3a), cur, taper=[1.15, 1.05, 1, 0.95, 0.9, 0.85])
for k in range(5): finish(torus('ring', 0.15 - k * 0.008, 0.035, (pts[k][0] + 0.01, pts[k][1] + 0.35, 0), 12, 4), M(0xb07a44), parent=cur)
top = pts[-1]
for k in range(7):
    a = k / 7 * math.tau; L = 1.5
    leaf = [(top[0] + math.cos(a) * L * t, top[1] + 0.1 + 0.55 * math.sin(t * math.pi * 0.9) - 0.6 * t * t, math.sin(a) * L * t) for t in (0, 0.25, 0.5, 0.75, 1.0)]
    o = tube('leaf', leaf, 0.2, M(0x3fb84a if k % 2 else 0x52cc5a), cur, taper=[0.3, 1, 0.9, 0.6, 0.15])
    o.scale = (1, 1, 1)
    for v in o.data.vertices:   # flatten each leaf into a blade
        pass
for k in range(3): finish(sphere('co', 0.14, (top[0] + math.cos(k * 2.1) * 0.18, top[1] - 0.2, math.sin(k * 2.1) * 0.18), seg=10, rings=8), M(0x7a4a26), parent=cur)

kind('cactus')
def cap(x0, y0, x1, y1, r, c): tube('arm', [(x0, y0, 0), (x1, y1, 0)], r, M(c), cur)
cap(0, 0, 0, 2.2, 0.3, 0x3fae5a); finish(sphere('top', 0.3, (0, 2.2, 0), seg=14, rings=8), M(0x3fae5a), parent=cur)
tube('armR', [(0.2, 1.0, 0), (0.62, 1.0, 0), (0.62, 1.75, 0)], 0.15, M(0x3aa253), cur); finish(sphere('aR', 0.15, (0.62, 1.75, 0), seg=10, rings=6), M(0x3aa253), parent=cur)
tube('armL', [(-0.2, 1.4, 0), (-0.62, 1.4, 0), (-0.62, 1.95, 0)], 0.15, M(0x3aa253), cur); finish(sphere('aL', 0.15, (-0.62, 1.95, 0), seg=10, rings=6), M(0x3aa253), parent=cur)
for k in range(8):
    a = k / 8 * math.tau; finish(box('rib', (0.03, 2.0, 0.03), (math.cos(a) * 0.29, 1.1, math.sin(a) * 0.29)), M(0x2f9048), parent=cur)
for k in range(5): finish(sphere('fl', 0.07, (math.cos(k * 1.26) * 0.12, 2.5, math.sin(k * 1.26) * 0.12), seg=8, rings=6), M(0xff6fa8), parent=cur)

kind('mesa')
for i, (r0, r1, h, y, c, x) in enumerate(((1.7, 1.35, 1.3, 0.65, 0xc8643a, 0), (1.25, 0.95, 1.0, 1.8, 0xe07d4a, 0.1), (0.9, 0.6, 0.8, 2.7, 0xf29a62, 0.15))):
    o = cyl('lay', r0, h, (x, y, 0), 9, r2=r1); random.seed(i)
    for v in o.data.vertices: f = 0.88 + random.random() * 0.2; v.co.x *= f; v.co.y *= f
    finish(o, M(c), parent=cur, smooth=False)
    finish(cyl('band', r0 * 0.98, 0.08, (x, y - h / 2 + 0.1, 0), 9, r2=r0 * 0.96), M(0xa84e2c), parent=cur, smooth=False)

kind('crystal')
def shard(r, h, c, x, z, tilt, yaw):
    o = cyl('sh', r, h, (0, 0, 0), 6); me = o.data
    for v in me.vertices:
        if v.co.z > 0: v.co.z += 0
    bm = bmesh.new(); bm.from_mesh(me)
    top = [v for v in bm.verts if v.co.z > 0]; tipv = bm.verts.new((0, 0, h / 2 + r * 1.6))
    for f in [f for f in bm.faces if all(v.co.z > 0 for v in f.verts) and len(f.verts) == 6]: bm.faces.remove(f)
    bm.verts.ensure_lookup_table()
    ring = sorted(top, key=lambda v: math.atan2(v.co.y, v.co.x))
    for i in range(6): bm.faces.new((ring[i], ring[(i + 1) % 6], tipv))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    o.location = V(x, h / 2 * math.cos(tilt), z); o.rotation_euler = (0, -tilt * math.cos(yaw), yaw)
    return finish(o, M(c), parent=cur, smooth=False)
shard(0.42, 2.2, 0x6ff5ff, 0, 0, 0.1, 0); shard(0.3, 1.8, 0xff6ae0, 0.5, 0.2, -0.35, 0.3); shard(0.25, 1.4, 0xb48cff, -0.4, -0.3, 0.4, -0.4)
shard(0.18, 0.9, 0x9ff8ff, 0.15, -0.5, 0.5, 1.2); shard(0.16, 0.8, 0xff9ae8, -0.35, 0.4, -0.5, 2.0)
lumpy(0.55, (0, 0.05, 0), 0x45496a, 9, sc=(1.2, 0.35, 1.0), sub=1, amt=0.3)

kind('bush')
for i, (x, y, z, r) in enumerate(((0, 0, 0, 0.5), (0.3, 0.08, 0.12, 0.33), (-0.28, 0.05, -0.1, 0.35), (0.05, 0.2, -0.22, 0.3), (-0.1, 0.15, 0.25, 0.3))):
    lumpy(r, (x, y, z), 0xffffff, 20 + i, amt=0.12, sub=2)
kind('rock')
lumpy(0.45, (0, 0, 0), 0xffffff, 31, amt=0.35, sub=1); lumpy(0.2, (0.3, -0.15, 0.15), 0xffffff, 32, amt=0.4, sub=1)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
