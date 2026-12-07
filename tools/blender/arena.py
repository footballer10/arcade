# Arena props -> games/arena/models.glb. Shapes only (the game keeps its toon materials + outlines), with the same
# origins as the code shapes they replace: 'crate' + 'crateTrim' and 'wall' (unit cube, centred), 'bumperBase'
# (r 1, h 0.5, centred), 'bumperDome' (r 1 hemisphere, flat side at y 0), 'cactus' (r 1, centred at the trunk middle),
# 'bushBall' (unit radius), 'bomb' (r 0.34 + fuse cap), 'pu' power-up gem (~0.5), 'cube' (0.62 crate).
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'arena.glb')
reset()
m = mat('toon', 0xcccccc)

def join(name, objs, smooth=False):
    r = empty(name)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        for md in list(o.modifiers): bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name + 'Mesh'; finish(o, m, smooth=smooth, parent=r); return o

def bev(o, w, seg=1):
    md = o.modifiers.new('bevel', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'; return o

# crate: rounded box + banded edges and diagonal braces (trim is its own darker shape)
join('crate', [bev(box('cb', (0.96, 0.96, 0.96), (0, 0, 0)), 0.04)])
trim = []
for y in (0.42, -0.42):
    for sd in (-1, 1):
        trim.append(bev(box('ta', (1.02, 0.12, 0.06), (0, y, sd * 0.5)), 0.015))
        trim.append(bev(box('tb', (0.06, 0.12, 1.02), (sd * 0.5, y, 0)), 0.015))
for sd in (-1, 1):
    b = bev(box('br', (1.1, 0.12, 0.06), (0, 0, sd * 0.505)), 0.015); b.rotation_euler = (0, sd * math.atan2(1, 1), 0); trim.append(b)
    b = bev(box('br2', (0.06, 0.12, 1.1), (sd * 0.505, 0, 0)), 0.015); b.rotation_euler = (sd * math.atan2(1, 1), 0, 0); trim.append(b)
join('crateTrim', trim)

# wall: stacked stone courses with chamfers
random.seed(4); parts = []
for k in range(3):
    y = -0.5 + (k + 0.5) / 3
    off = (random.random() - 0.5) * 0.04
    parts.append(bev(box('w%d' % k, (1.0 - k * 0.02 + off, 1 / 3 - 0.015, 1.0 - k * 0.02 - off), (0, y, 0)), 0.035))
join('wall', parts)

# bumper: grooved base drum + a dimpled dome
base = cyl('bb', 1.0, 0.5, (0, 0, 0), verts=28, r2=None); bev(base, 0.06, 2)
ring = torus('br', 1.02, 0.05, (0, -0.05, 0), 28, 6)
join('bumperBase', [base, ring], smooth=True)
d = sphere('dome', 1.0, (0, 0, 0), seg=24, rings=12)
bpy.context.view_layer.objects.active = d; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for v in d.data.vertices: v.select = v.co.z < -1e-4
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
studs = [sphere('st', 0.13, (math.cos(a) * 0.62, 0.78, math.sin(a) * 0.62), seg=10, rings=6) for a in [i / 6 * math.tau for i in range(6)]]
join('bumperDome', [d] + studs, smooth=True)

# cactus: ribbed trunk + two bent arms (r 1, trunk middle at the origin like the code capsule)
def ribbed(name, r, h, loc, ribs=8):
    o = cyl(name, r, h, loc, verts=ribs * 2)
    for i, v in enumerate(o.data.vertices):
        if i % 2: v.co.x *= 0.82; v.co.y *= 0.82
    return o
tr = ribbed('trunk', 0.55, 2.0, (0, 0, 0)); top = sphere('top', 0.55, (0, 1.0, 0), seg=16, rings=8)
arms = []
for s in (-1, 1):
    arms.append(tube('arm%d' % s, [(0, 0.1 * s - 0.1, s * 0.45), (0, 0.15 * s - 0.1, s * 0.85), (0, 0.6 + 0.15 * s, s * 0.95), (0, 0.95 + 0.15 * s, s * 0.95)], 0.26, None))
join('cactus', [tr, top] + arms, smooth=True)

# bush ball: soft lumpy leaf clump
def lumpy(name, r, seed, sub=2, amt=0.18):
    o = ico(name, r, (0, 0, 0), sub=sub); random.seed(seed)
    for v in o.data.vertices: v.co *= 1 - amt / 2 + random.random() * amt
    return o
join('bushBall', [lumpy('bush', 1.0, 11, 2, 0.22)], smooth=False)

# bomb: ball + fuse cap and a short fuse
ball = sphere('ball', 0.34, (0, 0, 0), seg=16, rings=10)
capb = cyl('cap', 0.11, 0.1, (0, 0.34, 0), verts=12)
fuse = tube('fuse', [(0, 0.38, 0), (0.03, 0.46, 0), (0.08, 0.52, 0)], 0.025, None)
join('bomb', [ball, capb, fuse], smooth=True)

# power-up: faceted gem (octahedron with a girdle)
def gem(bm):
    top = bm.verts.new(V(0, 0.55, 0)); bot = bm.verts.new(V(0, -0.55, 0))
    g = [bm.verts.new(V(math.cos(i / 8 * math.tau) * 0.42, 0.08, math.sin(i / 8 * math.tau) * 0.42)) for i in range(8)]
    g2 = [bm.verts.new(V(math.cos(i / 8 * math.tau) * 0.42, -0.08, math.sin(i / 8 * math.tau) * 0.42)) for i in range(8)]
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((top, g[j], g[i])); bm.faces.new((bot, g2[i], g2[j])); bm.faces.new((g[i], g[j], g2[j], g2[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
join('pu', [mesh_from('gem', gem)])
join('cube', [bev(box('cu', (0.62, 0.62, 0.62), (0, 0, 0)), 0.06, 2)], smooth=True)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
