# Lava props -> games/lava/models.glb. Shapes only (the game keeps its own lava-glow materials), sized like the
# code shapes they replace: 'hex' column (radius 1, y -1..0), 'cap' top tile (y -0.12..0), 'slab' mover (r 1 -> 0.85, y -1..0),
# 'puff' pumice (unit radius), 'chunk' debris (~0.3), 'bomb' lava bomb (~0.45).
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'lava.glb')
reset()
rock = mat('rock', 0x3d3a4e)

def hexagon(r, y): return [(math.cos(i / 6 * math.tau) * r, y, math.sin(i / 6 * math.tau) * r) for i in range(6)]

# column: hex prism, chamfered top edge, slight bulge at the bottom
def col(bm):
    rings = [hexagon(0.9, 0), hexagon(1.0, -0.06), hexagon(1.0, -0.7), hexagon(1.03, -1.0)]
    vs = [[bm.verts.new(V(*p)) for p in ring] for ring in rings]
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[-1])
    for a, b in zip(vs, vs[1:]):
        for i in range(6): j = (i + 1) % 6; bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
r = empty('hex'); finish(mesh_from('hexBody', col), rock, smooth=False, parent=r)

# cap: the top tile cracked into six slightly tilted stone plates
def cap(bm):
    random.seed(3)
    for i in range(6):
        a0, a1 = i / 6 * math.tau, (i + 1) / 6 * math.tau
        h = -0.01 - random.random() * 0.035; ins = 0.05
        cx, cz = math.cos((a0 + a1) / 2) * ins, math.sin((a0 + a1) / 2) * ins
        top = [(cx, h + 0.02, cz), (cx + math.cos(a0) * 0.97, h, cz + math.sin(a0) * 0.97), (cx + math.cos(a1) * 0.97, h - 0.01, cz + math.sin(a1) * 0.97)]
        t = [bm.verts.new(V(*p)) for p in top]; b = [bm.verts.new(V(x, -0.12, z)) for x, _, z in top]
        bm.faces.new(t[::-1]); bm.faces.new(b)
        for k in range(3): m = (k + 1) % 3; bm.faces.new((t[k], t[m], b[m], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
r = empty('cap'); finish(mesh_from('capPlates', cap), rock, smooth=False, parent=r)

# mover slab: a riveted bronze plate
r = empty('slab')
o = cyl('plate', 1.0, 1.0, (0, -0.5, 0), verts=16, r2=0.85); o.rotation_euler = (0, 0, 0)
finish(o, rock, smooth=False, parent=r, bevel=0.04)
for i in range(8):
    a = i / 8 * math.tau
    finish(sphere(f'rivet{i}', 0.06, (math.cos(a) * 0.86, -0.03, math.sin(a) * 0.86), seg=8, rings=5), rock, parent=r)
    finish(box(f'rib{i}', (0.08, 0.7, 0.1), (math.cos(a + 0.39) * 0.93, -0.45, math.sin(a + 0.39) * 0.93), (0, 0, -(a + 0.39))), rock, smooth=False, parent=r)

# pumice: a lumpy, pitted float stone
def lumpy(name, r, seed, sub=2, amt=0.18, pits=0):
    o = ico(name, r, (0, 0, 0), sub=sub); random.seed(seed)
    for v in o.data.vertices: v.co *= 1 - amt / 2 + random.random() * amt
    for _ in range(pits):
        c = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0, 1))).normalized() * r
        for v in o.data.vertices:
            d = (v.co - c).length
            if d < r * 0.35: v.co *= 1 - 0.12 * (1 - d / (r * 0.35))
    return o
r = empty('puff'); finish(lumpy('stone', 1.0, 7, 3, 0.12, 12), rock, smooth=False, parent=r)
r = empty('chunk'); finish(lumpy('bit', 0.3, 5, 1, 0.4), rock, smooth=False, parent=r)
r = empty('bomb'); finish(lumpy('ball', 0.45, 9, 3, 0.2, 5), rock, smooth=False, parent=r)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
