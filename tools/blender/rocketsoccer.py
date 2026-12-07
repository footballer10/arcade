# Rocket Soccer -> games/rocketsoccer/models.glb
#   'car'   body without wheels (front = +z, same size as the code car). Materials: body (team colour), accent (player colour),
#           dark, chrome, headGlow, tailGlow. The game adds the glass, driver, flames and wheels.
#   'wheel' one wheel (axle along x): dark tyre with tread, accent rim, chrome spokes.
#   'padS' / 'padB' boost-pad bases; 'boostS' / 'boostB' the hovering boost crystals (shape only).
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'rocketsoccer.glb')
reset()
body, accent, dark, chrome = mat('body', 0x3a7bff), mat('accent', 0xffd23f), mat('dark', 0x26223a), mat('chrome', 0xe8ecf5)
head, tail = mat('headGlow', 0xfff6c8), mat('tailGlow', 0xff3b4a)

def quad(p0, c, p1, n=5):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in (i / n for i in range(1, n + 1))]

# side profile (length along z, height y), same as the code hull
P = [(-1.5, -0.4), (1.4, -0.4)]
P += quad((1.4, -0.4), (1.72, -0.38), (1.66, -0.12)); P += quad((1.66, -0.12), (1.55, 0.06), (1.05, 0.1))
P += [(0.42, 0.16)]; P += quad((0.42, 0.16), (0.3, 0.17), (0.2, 0.08)); P += [(-0.62, 0.08)]
P += quad((-0.62, 0.08), (-0.72, 0.08), (-0.78, 0.22)); P += [(-1.42, 0.3)]
P += quad((-1.42, 0.3), (-1.62, 0.3), (-1.62, 0.12)); P += [(-1.6, -0.25)]; P += quad((-1.6, -0.25), (-1.58, -0.4), (-1.5, -0.4))[:-1]

car = empty('car')
def hull(bm):
    W = 0.95
    a = [bm.verts.new(V(-W, h, l)) for l, h in P]; b = [bm.verts.new(V(W, h, l)) for l, h in P]
    bm.faces.new(a); bm.faces.new(b[::-1])
    n = len(P)
    for i in range(n): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
o = mesh_from('hull', hull)
md = o.modifiers.new('bevel', 'BEVEL'); md.width = 0.16; md.segments = 3; md.limit_method = 'ANGLE'
finish(o, body, parent=car)
# hood + deck stripes (raised accent panels), side skirts, front splitter, intakes
finish(box('hoodStripe', (0.5, 0.04, 1.1), (0, 0.11, 1.0), (math.radians(-5), 0, 0)), accent, parent=car, bevel=0.015)
finish(box('deckStripe', (0.42, 0.04, 0.55), (0, 0.33, -1.18), (math.radians(7), 0, 0)), accent, parent=car, bevel=0.015)
for sx in (-1, 1):
    finish(box(f'skirt{sx}', (0.08, 0.12, 1.4), (sx * 0.98, -0.36, 0), ), dark, parent=car, bevel=0.02)
    finish(box(f'intake{sx}', (0.05, 0.16, 0.36), (sx * 0.985, -0.08, -0.45)), dark, parent=car, bevel=0.02)
    star(f'decal{sx}', 0.17, 0.02, accent, (sx * 0.99, -0.05, 0.35), (0, 0, math.pi / 2 * sx), car)
finish(box('splitter', (1.8, 0.05, 0.25), (0, -0.46, 1.62)), dark, parent=car, bevel=0.02)
# cockpit roll hoop (accent)
tube('hoop', arc_pts(0, 0.22, -0.72, 0.52, 0, math.pi, 12), 0.08, accent, car)
# rear wing on struts, with end plates
w = box('wing', (1.95, 0.08, 0.5), (0, 0.74, -1.42), (math.radians(6), 0, 0)); finish(w, accent, parent=car, bevel=0.03)
for sx in (-0.98, 0.98): finish(box(f'plate{sx}', (0.07, 0.36, 0.55), (sx, 0.72, -1.42)), accent, parent=car, bevel=0.02)
for sx in (-0.55, 0.55): finish(box(f'strut{sx}', (0.09, 0.32, 0.12), (sx, 0.52, -1.38)), dark, parent=car, bevel=0.015)
# lights, grille, exhausts
for sx in (-0.62, 0.62):
    o = cyl(f'lamp{sx}', 0.14, 0.08, (sx, -0.12, 1.7), 14); o.rotation_euler = (math.pi / 2, 0, 0); finish(o, head, parent=car)
    o = torus(f'lampRim{sx}', 0.15, 0.025, (sx, -0.12, 1.72), 16, 6, rot=(math.pi / 2, 0, 0)); finish(o, chrome, parent=car)
    finish(box(f'tail{sx}', (0.5, 0.1, 0.06), (sx * 1.05, 0.12, -1.78)), tail, parent=car)
for i in range(4): finish(box(f'grille{i}', (0.7, 0.03, 0.05), (0, -0.2 - i * 0.055, 1.69)), dark, parent=car)
for sx in (-0.35, 0.35):
    o = cyl(f'pipe{sx}', 0.13, 0.32, (sx, -0.22, -1.72), 12, r2=0.11); o.rotation_euler = (-math.pi / 2, 0, 0); finish(o, chrome, parent=car)
    o = cyl(f'pipeIn{sx}', 0.085, 0.04, (sx, -0.22, -1.88), 10); o.rotation_euler = (math.pi / 2, 0, 0); finish(o, dark, parent=car)

# wheel: axle along x
wh = empty('wheel')
o = cyl('tyre', 0.45, 0.42, (0, 0, 0), 24); o.rotation_euler = (0, math.pi / 2, 0); finish(o, dark, parent=wh, bevel=0.07)
for sx in (-1, 1):
    o = torus(f'wall{sx}', 0.36, 0.025, (sx * 0.215, 0, 0), 24, 6, rot=(0, math.pi / 2, 0)); finish(o, chrome, parent=wh)
o = cyl('rim', 0.29, 0.445, (0, 0, 0), 16); o.rotation_euler = (0, math.pi / 2, 0); finish(o, accent, parent=wh, bevel=0.03)
for sx in (-1, 1):
    o = cyl(f'hub{sx}', 0.1, 0.06, (sx * 0.235, 0, 0), 10); o.rotation_euler = (0, math.pi / 2, 0); finish(o, chrome, parent=wh)
    for k in range(5):
        a = k / 5 * math.tau
        finish(box(f'spoke{sx}{k}', (0.04, 0.05, 0.22), (sx * 0.228, math.cos(a) * 0.15, math.sin(a) * 0.15), (-a, 0, 0)), chrome, parent=wh)

# boost pads
padM, padRim, arrow = mat('pad', 0x241c4a), mat('padRim', 0x3b2f73), mat('arrowGlow', 0xffd23f)
for nm, R, h in (('padS', 1.0, 0.1), ('padB', 2.0, 0.14)):
    p = empty(nm)
    o = cyl(nm + 'base', R * 1.15, h, (0, 0, 0), 24, r2=R); finish(o, padM, parent=p, bevel=0.02)
    o = torus(nm + 'lip', R * 1.1, 0.04 * R, (0, -0.02, 0), 32, 6); finish(o, padRim, parent=p)
    for k in range(3):
        a = k / 3 * math.tau; ch = 0.32 * R
        tube(f'{nm}chev{k}', [(math.cos(a - 0.35) * ch * 1.4, h / 2 + 0.01, math.sin(a - 0.35) * ch * 1.4), (math.cos(a) * ch * 2, h / 2 + 0.01, math.sin(a) * ch * 2), (math.cos(a + 0.35) * ch * 1.4, h / 2 + 0.01, math.sin(a + 0.35) * ch * 1.4)], 0.035 * R, arrow, p)
def crystal(name, r):
    c = empty(name)
    def b(bm):
        n = 6; top = bm.verts.new(V(0, r * 1.25, 0)); bot = bm.verts.new(V(0, -r * 1.25, 0))
        ring = [bm.verts.new(V(math.cos(i / n * math.tau) * r * 0.7, 0, math.sin(i / n * math.tau) * r * 0.7)) for i in range(n)]
        for i in range(n): j = (i + 1) % n; bm.faces.new((ring[i], ring[j], top)); bm.faces.new((ring[j], ring[i], bot))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    finish(mesh_from(name + 'Gem', b), arrow, smooth=False, parent=c)
crystal('boostS', 0.36); crystal('boostB', 0.85)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
