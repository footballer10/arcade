# Obstacle Course -> games/obstacle/models.glb. Shapes only, named 'o_<geo key>' after the render.js geometry they
# replace (same size and local frame); the game keeps its own materials.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'obstacle.glb')
reset()
m = mat('shape', 0xcccccc)
def one(name, objs, smooth=True):
    """join objs into a single mesh under an empty called name"""
    r = empty(name)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        for md in list(o.modifiers): bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.object; o.name = name + 'Mesh'; finish(o, m, smooth=smooth, parent=r); return o

def quadpts(p0, c, p1, n=8):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in (i / n for i in range(n))]

# axe blade: crescent in the z-y plane (thin along x), thick spine tapering to sharp edges
prof = quadpts((-1.2, 0.9), (0, 1.25), (1.2, 0.9)) + [(1.2, 0.9)] + quadpts((0.9, -0.9), (0, -1.35), (-0.9, -0.9)) + [(-0.9, -0.9)]
def blade(bm):
    cz = sum(p[0] for p in prof) / len(prof); cy = sum(p[1] for p in prof) / len(prof)
    def ring(k, x): return [bm.verts.new(V(x, cy + (p[1] - cy) * k, cz + (p[0] - cz) * k)) for p in prof]
    rings = [ring(0.55, -0.16), ring(0.88, -0.1), ring(1.0, -0.02), ring(1.0, 0.02), ring(0.88, 0.1), ring(0.55, 0.16)]
    n = len(prof)
    for a, b in zip(rings, rings[1:]):
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
b = mesh_from('blade', blade)
rivets = [sphere(f'riv{i}{s}', 0.09, (s * 0.16, 0.55, z), seg=10, rings=6) for i, z in enumerate((-0.35, 0, 0.35)) for s in (-1, 1)]
one('o_axeblade', [b] + rivets, smooth=False)

# bomb: ball with a neck collar and a seam band
parts = [sphere('ball', 0.6, (0, 0, 0), seg=20, rings=14), cyl('neck', 0.2, 0.18, (0, 0.6, 0), 14), torus('lip', 0.2, 0.05, (0, 0.69, 0), 14, 6),
         torus('band', 0.6, 0.035, (0, 0, 0), 32, 6, rot=(math.pi / 2, 0, 0))]
one('o_bomb', parts)

# spike: faceted cone with a collar (centered like ConeGeometry: y -0.31..0.31)
one('o_spikecone', [cyl('sp', 0.17, 0.62, (0, 0, 0), 8, r2=0.0), cyl('col', 0.2, 0.07, (0, -0.28, 0), 8)], smooth=False)

# cannon barrel: thick-walled tube along z (r 1.35 at the back -> 1.15 at the muzzle), muzzle flare, rings, rear dome
def barrel(bm):
    segs = 24
    prof = [(1.35, -1.3), (1.3, -0.6), (1.2, 0.9), (1.32, 1.18), (1.36, 1.3), (1.0, 1.3), (0.95, 0.9), (0.95, -1.0)]
    rings = [[bm.verts.new(V(math.cos(i / segs * math.tau) * r, math.sin(i / segs * math.tau) * r, z)) for i in range(segs)] for r, z in prof]
    for a, b2 in zip(rings, rings[1:]):
        for i in range(segs): j = (i + 1) % segs; bm.faces.new((a[i], a[j], b2[j], b2[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bo = mesh_from('barrel', barrel)
r1 = torus('r1', 1.33, 0.09, (0, 0, -0.5), 32, 8, rot=(math.pi / 2, 0, 0)); r2 = torus('r2', 1.26, 0.08, (0, 0, 0.4), 32, 8, rot=(math.pi / 2, 0, 0))
dome = sphere('dome', 1.3, (0, 0, -1.3), (1, 1, 0.45), 24, 12)
one('o_cbarrel', [bo, r1, r2, dome])

# fan: ring with bolts + an inner lip (axis z), a nose-cone hub, and a curved blade with thickness
parts = [torus('fr', 1.7, 0.28, (0, 0, 0), 40, 12, rot=(math.pi / 2, 0, 0)), torus('lip', 1.45, 0.07, (0, 0, 0.18), 40, 6, rot=(math.pi / 2, 0, 0))]
for i in range(8):
    a = i / 8 * math.tau; parts.append(sphere(f'bolt{i}', 0.09, (math.cos(a) * 1.7, math.sin(a) * 1.7, 0.27), seg=8, rings=6))
one('o_fring', parts)
h = sphere('hub', 0.42, (0, 0, 0), (1, 1, 1.25), 16, 10); c = cyl('nose', 0.18, 0.25, (0, 0, 0.55), 12, r2=0.02); c.rotation_euler = (math.pi / 2, 0, 0)
one('o_fhub', [h, c])
fb = quadpts((0, 0), (0.7, 0.5), (0.5, 1.6), 10) + quadpts((0.5, 1.6), (-0.3, 1.0), (0, 0), 10)
def fblade(bm):
    top = [bm.verts.new(V(x, y, 0.04 + 0.06 * y)) for x, y in fb]; bot = [bm.verts.new(V(x, y, -0.04 + 0.06 * y)) for x, y in fb]
    bm.faces.new(top); bm.faces.new(bot[::-1]); n = len(fb)
    for i in range(n): j = (i + 1) % n; bm.faces.new((top[i], top[j], bot[j], bot[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
one('o_fblade', [mesh_from('fb', fblade)], smooth=False)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
