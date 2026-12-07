# Neon Rush hover racer -> games/neon/models.glb 'ship' (nose at -z, same size as the code ship: engine pods at
# x ±1.05, y 0.08, z 0.05..1.95). Materials 'hull' and 'stripe' are swapped for the ship's own (party colour) in the game;
# 'dark', 'metal', 'intakeGlow' stay as they are. The game adds canopy glass, pilot, flames and the under-glow.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'neon.glb')
reset()
hull, stripe, dark, metal, glow = mat('hull', 0x38c8ff), mat('stripe', 0xbff0ff), mat('dark', 0x1b1630), mat('metal', 0x8a90a8), mat('intakeGlow', 0x7af7ff)
ship = empty('ship')

# hull: lofted rounded sections from the nose (-z) to the tail, smoothed with one subdivision level
secs = [(-2.7, 0.06, 0.16, -0.04), (-2.2, 0.32, 0.26, -0.08), (-1.3, 0.66, 0.38, -0.13), (-0.3, 0.9, 0.5, -0.16),
        (0.6, 0.98, 0.56, -0.16), (1.35, 0.88, 0.5, -0.12), (1.7, 0.78, 0.44, -0.1)]
def section(bm, z, w, top, bot):
    pts = [(1.0, 0.0), (0.92, 0.55), (0.55, 0.95), (0.0, 1.0), (-0.55, 0.95), (-0.92, 0.55), (-1.0, 0.0), (-0.85, -0.8), (0, -1.0), (0.85, -0.8)]
    return [bm.verts.new(V(px * w, (py * top if py >= 0 else -py * bot), z)) for px, py in pts]
def loft(bm):
    rings = [section(bm, *s) for s in secs]
    for a, b in zip(rings, rings[1:]):
        n = len(a)
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
finish(mesh_from('hullBody', loft), hull, sub=1, parent=ship)
# swept wings with stripe tips
for sx in (-1, 1):
    def wing(bm, sx=sx):
        p = [(0.75, -0.6), (1.75, 0.55), (1.75, 1.05), (0.8, 1.0)]
        t = [bm.verts.new(V(sx * x, 0.0, z)) for x, z in p]; b = [bm.verts.new(V(sx * x, -0.1, z)) for x, z in p]
        bm.faces.new(t); bm.faces.new(b[::-1])
        for i in range(4): j = (i + 1) % 4; bm.faces.new((t[i], t[j], b[j], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    finish(mesh_from(f'wing{sx}', wing), hull, smooth=False, parent=ship, bevel=0.03)
    finish(box(f'tip{sx}', (0.08, 0.22, 0.6), (sx * 1.78, 0.02, 0.8)), stripe, parent=ship, bevel=0.02)
    # engine pod: nacelle, intake ring, nozzle
    o = cyl(f'pod{sx}', 0.38, 1.7, (sx * 1.05, 0.08, 1.0), 16, r2=0.32); o.rotation_euler = (-math.pi / 2, 0, 0); finish(o, dark, parent=ship, bevel=0.04)
    o = torus(f'intake{sx}', 0.33, 0.05, (sx * 1.05, 0.08, 0.15), 16, 6, rot=(math.pi / 2, 0, 0)); finish(o, glow, parent=ship)
    o = torus(f'band{sx}', 0.39, 0.05, (sx * 1.05, 0.08, 1.2), 16, 6, rot=(math.pi / 2, 0, 0)); finish(o, stripe, parent=ship)
    o = cyl(f'nozzle{sx}', 0.36, 0.25, (sx * 1.05, 0.08, 1.95), 16, r2=0.28, caps=False); o.rotation_euler = (-math.pi / 2, 0, 0); finish(o, metal, parent=ship)
    # tail fin + canard
    o = box(f'fin{sx}', (0.08, 0.62, 0.75), (sx * 0.7, 0.68, 1.35)); o.rotation_euler = (0, sx * 0.3, 0); finish(o, stripe, parent=ship, bevel=0.02)
    o = box(f'canard{sx}', (0.5, 0.05, 0.3), (sx * 0.5, 0.1, -1.7)); o.rotation_euler = (0, -sx * 0.15, sx * 0.35); finish(o, hull, parent=ship, bevel=0.015)
    finish(box(f'vent{sx}', (0.06, 0.12, 0.5), (sx * 0.72, 0.15, -0.9)), dark, parent=ship, bevel=0.01)
# spine stripe, cockpit tub (dark, the game puts the glass canopy on it), nose light
finish(box('spine', (0.16, 0.05, 1.9), (0, 0.39, -1.45)), stripe, parent=ship, bevel=0.02)
finish(sphere('tub', 0.6, (0, 0.38, -0.25), (0.85, 0.3, 1.2), 16, 8), dark, parent=ship)
finish(sphere('noseLight', 0.09, (0, 0.06, -2.68), (1.6, 0.6, 1), 10, 6), glow, parent=ship)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
