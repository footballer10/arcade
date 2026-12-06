# The shared player character, every hair style and every hat -> core/models/avatar.glb (then compressed, see README).
# Top-level nodes: 'character' (joints rig/body/neck/head/armL/armR/legL/legR, same as core/avatar.js), 'hair_<style>'
# (origin = head center) and 'hat_<kind>' (origin = top of the head). Material names are what the game recolors.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'avatar.glb')
reset()
skin, shirt, dark = mat('skin', 0xf3c39b), mat('shirt', 0x3e6dff), mat('shirtDark', 0x2a3c9a)
pants, shoe, sole = mat('pants', 0x2f3a63), mat('shoe', 0x26222e), mat('sole', 0xf4f1ea)
hair, brow, white, ink = mat('hair', 0x6b3e22), mat('brow', 0x6b3e22), mat('white', 0xffffff), mat('ink', 0x1d1633)
mouthM, cheek, tongue = mat('mouth', 0x5a1f2a), mat('cheek', 0xff8f9a), mat('tongue', 0xff6f7d)
tint, gold, red, blue, green, yellow = mat('tint', 0x3e6dff), mat('gold', 0xffcc33), mat('red', 0xe23b3b), mat('blue', 0x3e6dff), mat('green', 0x2fd27a), mat('yellow', 0xffd23f)
black, velvet, horn, steel, halo, starM = mat('black', 0x22202e), mat('velvet', 0xb0213a), mat('horn', 0xf3ead2), mat('steel', 0xb8c2d6), mat('halo', 0xfff27a), mat('star', 0xfff27a)

# ------------------------------------------------------------------ character (no hair, no hat)
def character():
    root = empty('character'); rig = empty('rig', parent=root)
    body = empty('body', (0, 0.62, 0), rig)
    def torso(bm):
        segs, rings = 16, 7
        loops = []
        for j in range(rings):
            h = j / (rings - 1)
            w = 0.25 + 0.07 * math.sin(h * math.pi * 0.85)
            if h > 0.95: w *= 0.78
            loops.append([bm.verts.new((math.cos(i / segs * math.tau) * w * 1.1, math.sin(i / segs * math.tau) * w * 0.86, -0.02 + h * 0.62)) for i in range(segs)])
        for j in range(rings - 1):
            for i in range(segs): bm.faces.new((loops[j][i], loops[j][(i + 1) % segs], loops[j + 1][(i + 1) % segs], loops[j + 1][i]))
        bm.faces.new(list(reversed(loops[0]))); bm.faces.new(loops[-1])
    finish(mesh_from('torso', torso), shirt, sub=1, parent=body)
    h = cyl('hem', 0.27, 0.07, (0, 0.04, 0), 20); h.scale = S(1.12, 1, 0.9); finish(h, dark, parent=body)
    finish(torus('collar', 0.15, 0.045, (0, 0.6, 0), 20, 8), dark, parent=body)
    finish(sphere('hips', 0.27, (0, 0.0, 0), (1.04, 0.55, 0.82)), pants, parent=body)
    neck = empty('neck', (0, 0.7, 0), body); head = empty('head', (0, 0.34, 0), neck)
    finish(sphere('headMesh', 0.36, (0, 0, 0), (1.0, 0.96, 0.95), 24, 16), skin, parent=head)
    finish(sphere('jaw', 0.3, (0, -0.1, 0.05), (1.05, 0.7, 0.9), 16, 10), skin, parent=head)
    for s in (-1, 1):
        sd = 'L' if s < 0 else 'R'
        finish(sphere('ear' + sd, 0.075, (s * 0.35, -0.02, -0.02), (0.55, 1, 0.8), 12, 8), skin, parent=head)
        finish(sphere('eye' + sd, 0.095, (s * 0.13, 0.03, 0.29), (0.95, 1.3, 0.62), 20, 12), white, parent=head)
        finish(sphere('pupil' + sd, 0.06, (s * 0.13, 0.02, 0.338), (1, 1.2, 0.5), 16, 10), ink, parent=head)
        finish(sphere('glint' + sd, 0.022, (s * 0.13 + 0.024, 0.065, 0.365), (1, 1, 0.5), 8, 6), white, parent=head)
        tube('brow' + sd, [(s * 0.13 + math.cos(a) * 0.12, 0.06 + math.sin(a) * 0.12 - 0.0, 0.315 + 0.01 * math.sin(a)) for a in [math.radians(65 + 10 * i) for i in range(6)]], 0.016, brow, head)
        finish(sphere('cheek' + sd, 0.055, (s * 0.21, -0.09, 0.285), (1.2, 0.75, 0.3), 12, 6), cheek, parent=head)
    finish(sphere('nose', 0.05, (0, -0.035, 0.355), (1, 0.85, 0.8), 12, 8), skin, parent=head)
    tube('smile', [(math.cos(a) * 0.085, -0.07 + math.sin(a) * 0.085, 0.33 + 0.012 * math.sin(a * 1)) for a in [math.radians(200 + 14 * i) for i in range(11)]], 0.02, mouthM, head)
    finish(sphere('tongue', 0.035, (0, -0.15, 0.327), (1.3, 0.6, 0.5), 10, 6), tongue, parent=head)
    for s in (-1, 1):
        sd = 'L' if s < 0 else 'R'
        sh = empty('arm' + sd, (s * 0.33, 0.52, 0), body)
        finish(capsule('sleeve' + sd, 0.1, 0.12, (0, -0.1, 0)), shirt, sub=1, parent=sh)
        finish(capsule('forearm' + sd, 0.075, 0.14, (s * 0.02, -0.3, 0)), skin, sub=1, parent=sh)
        finish(sphere('hand' + sd, 0.1, (s * 0.03, -0.45, 0.01), (0.9, 1.05, 0.75), 14, 10), skin, parent=sh)
        finish(sphere('thumb' + sd, 0.04, (s * -0.02, -0.42, 0.08), (0.8, 1.3, 0.8), 10, 6), skin, parent=sh)
        finish(cyl('cuff' + sd, 0.105, 0.05, (0, -0.2, 0), 14), dark, parent=sh)
        lg = empty('leg' + sd, (s * 0.14, 0.0, 0), body)
        finish(capsule('pantsLeg' + sd, 0.11, 0.25, (0, -0.24, 0)), pants, sub=1, parent=lg)
        o = box('shoe' + sd, (0.21, 0.14, 0.34), (0, -0.52, 0.06))
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
        for v in bm.verts:
            if v.co.y < -0.2 and v.co.z > 0.2: v.co.z -= 0.25
        bm.to_mesh(o.data); bm.free(); finish(o, shoe, sub=1, parent=lg)
        finish(box('sole' + sd, (0.225, 0.045, 0.37), (0, -0.585, 0.065)), sole, sub=1, parent=lg, bevel=0.15)
        for k in range(3): finish(box(f'lace{sd}{k}', (0.12, 0.018, 0.02), (0, -0.47 - k * 0.015, 0.1 + k * 0.05)), sole, parent=lg)

# ------------------------------------------------------------------ hair (origin = head center)
def hair_cap(name, parent, front=0.2, back=-0.2, shell=True):
    cap = sphere(name, 0.39, (0, 0.025, -0.02), (1.03, 1, 1.05), 24, 16)
    bm = bmesh.new(); bm.from_mesh(cap.data)
    # blender: -y = front of the face. keep the crown; cut lower at the back, higher at the front (forehead)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02 + (front if v.co.y < -0.2 else 0) + (back if v.co.y > 0.1 else 0)], context='VERTS')
    bm.to_mesh(cap.data); bm.free()
    cap.rotation_euler = (math.radians(14), 0, 0)
    if shell: m = cap.modifiers.new('thick', 'SOLIDIFY'); m.thickness = 0.03
    return finish(cap, hair, parent=parent)

def tufts(parent, n=5, y=0.31, spread=0.23):
    for i in range(n):
        x = -spread + 2 * spread * i / (n - 1); sc = 1.2 - abs(x) * 1.4
        o = sphere(f'tuft{i}', 0.1, (x, y - abs(x) * 0.3, 0.22 - abs(x) * 0.15), (0.9 * sc, 0.5, 1.2 * sc), 12, 8)
        o.rotation_euler = (math.radians(-35), 0, -x * 2.2); finish(o, hair, parent=parent)

def hairs():
    g = empty('hair_short'); hair_cap('capS', g); tufts(g)
    g = empty('hair_spiky'); hair_cap('capP', g)
    for i in range(10):
        a = i / 10 * math.tau; up = 0.35 if i % 2 else 0.6
        o = cyl(f'spike{i}', 0.085, 0.3, (0, 0, 0), 8, r2=0.0)
        tilt = 0.55 + (0.15 if i % 2 else 0)
        dx, dz = math.sin(a), math.cos(a)
        o.location = V(dx * 0.24, 0.3 + (0.04 if i % 2 else 0), dz * 0.24 - 0.04)
        o.rotation_euler = (tilt * dz, tilt * dx, 0)
        finish(o, hair, smooth=False, parent=g)
    o = cyl('spikeTop', 0.1, 0.32, (0, 0.5, -0.02), 8, r2=0.0); finish(o, hair, smooth=False, parent=g)
    g = empty('hair_curly'); hair_cap('capC', g, front=0.17)
    for i in range(18):
        a = i / 18 * math.tau; ring = i % 2
        r, y = (0.3, 0.24) if ring == 0 else (0.2, 0.34)
        finish(ico(f'curl{i}', 0.1 if ring == 0 else 0.11, (math.sin(a) * r, y, math.cos(a) * r - 0.04), 2), hair, parent=g)
    finish(ico('curlTop', 0.13, (0, 0.4, -0.03), 2), hair, parent=g)
    g = empty('hair_long'); hair_cap('capL', g); tufts(g, 4, 0.31, 0.2)
    o = box('drape', (0.68, 0.6, 0.16), (0, -0.15, -0.24)); finish(o, hair, sub=2, parent=g)
    for s in (-1, 1): finish(capsule('lock' + str(s), 0.075, 0.3, (s * 0.3, -0.16, 0.02), (1, 1, 0.8)), hair, sub=1, parent=g)
    g = empty('hair_ponytail'); hair_cap('capT', g); tufts(g, 4, 0.31, 0.2)
    finish(torus('tie', 0.07, 0.025, (0, 0.12, -0.39), 16, 6, rot=(0, 0, 0)), red, parent=g)
    tube('tail', [(0, 0.12, -0.4), (0, 0.06, -0.5), (0, -0.08, -0.55), (0, -0.25, -0.52), (0, -0.36, -0.46)], 0.09, hair, g, taper=[1, 1.05, 0.95, 0.7, 0.2], res=3)
    g = empty('hair_bun'); hair_cap('capB', g); tufts(g, 4, 0.31, 0.2)
    finish(ico('bun', 0.15, (0, 0.38, -0.14), 2, (1, 0.9, 1)), hair, parent=g)
    finish(torus('bunWrap', 0.12, 0.03, (0, 0.3, -0.12), 20, 6, rot=(math.radians(20), 0, 0)), hair, parent=g)
    g = empty('hair_mohawk')
    for i in range(7):
        t = i / 6; z = 0.22 - t * 0.5; y = 0.34 + math.sin(t * math.pi) * 0.04 - (0.06 if t > 0.8 else 0)
        o = cyl(f'mo{i}', 0.09, 0.28 - abs(t - 0.45) * 0.15, (0, y + 0.08, z), 8, r2=0.0)
        o.scale = S(0.45, 1, 1.4); o.rotation_euler = (math.radians(-20 + 50 * t) * -1, 0, 0); finish(o, hair, smooth=False, parent=g)
    finish(sphere('moBase', 0.36, (0, 0.18, -0.06), (0.25, 0.55, 1.05), 12, 8), hair, parent=g)

# ------------------------------------------------------------------ hats (origin = top of the head)
def hats():
    # cap: rounded crown, button, curved visor, star badge
    g = empty('hat_cap')
    finish(sphere('capDome', 0.42, (0, -0.05, 0), (1, 0.75, 1.02), 24, 14), tint, parent=g)
    finish(sphere('capVisor', 0.33, (0, -0.06, 0.3), (1.0, 0.07, 0.72), 20, 8), tint, parent=g)
    finish(sphere('capButton', 0.045, (0, 0.27, 0), (1, 0.6, 1)), tint, parent=g)
    star('capStar', 0.08, 0.02, white, (0, 0.1, 0.39), (math.radians(-30), 0, 0), g)
    # top hat: curled brim, slightly flared crown, red band
    g = empty('hat_tophat')
    finish(cyl('thBrim', 0.5, 0.04, (0, 0, 0), 32), black, parent=g, bevel=0.01)
    finish(torus('thCurl', 0.5, 0.03, (0, 0.02, 0), 32, 8), black, parent=g)
    finish(cyl('thTall', 0.3, 0.56, (0, 0.3, 0), 28, r2=0.335), black, parent=g, bevel=0.02)
    finish(cyl('thBand', 0.31, 0.1, (0, 0.09, 0), 28, r2=0.316), red, parent=g)
    finish(box('thBuckle', (0.09, 0.07, 0.02), (0, 0.09, 0.315)), gold, parent=g, bevel=0.2)
    # crown
    g = empty('hat_crown')
    n, pts = 60, 5
    def band(bm):
        rings = []
        for frac in (0.0, 0.5, 1.0):
            rings.append([bm.verts.new((math.cos(i / n * math.tau) * (0.33 - 0.02 * frac), math.sin(i / n * math.tau) * (0.33 - 0.02 * frac),
                                         frac * (0.16 + 0.16 * abs(math.cos(i / n * math.tau * pts / 2)) ** 3))) for i in range(n)])
        for j in range(2):
            for i in range(n): bm.faces.new((rings[j][i], rings[j][(i + 1) % n], rings[j + 1][(i + 1) % n], rings[j + 1][i]))
    o = mesh_from('crownBand', band); o.location = V(0, -0.02, 0); m = o.modifiers.new('thick', 'SOLIDIFY'); m.thickness = 0.035; m.offset = 0
    finish(o, gold, sub=1, parent=g)
    finish(torus('crownRim', 0.33, 0.022, (0, -0.025, 0), 40, 6), gold, parent=g)
    finish(sphere('crownCushion', 0.31, (0, 0.04, 0), (1, 0.55, 1)), velvet, parent=g)
    for i in range(pts):
        a = i / pts * math.tau
        finish(sphere(f'crownBall{i}', 0.04, (math.sin(a + math.pi / pts) * 0.32, 0.31, math.cos(a + math.pi / pts) * 0.32), (1, 1, 1), 10, 6), gold, parent=g)
        o = ico(f'crownGem{i}', 0.05, (math.sin(a) * 0.345, 0.07, math.cos(a) * 0.345), 1, (1, 1.25, 0.6)); o.rotation_euler = (0, 0, -a)
        finish(o, (red, blue, green)[i % 3], smooth=False, parent=g)
    finish(sphere('crownTop', 0.06, (0, 0.27, 0)), gold, parent=g)
    finish(box('crownX1', (0.03, 0.14, 0.03), (0, 0.36, 0)), gold, parent=g)
    finish(box('crownX2', (0.1, 0.03, 0.03), (0, 0.38, 0)), gold, parent=g)
    # beanie: knit dome, ribbed cuff, fluffy pom-pom
    g = empty('hat_beanie')
    finish(sphere('bnDome', 0.42, (0, -0.06, 0), (1.05, 0.95, 1.05), 24, 14), tint, parent=g)
    finish(torus('bnCuff', 0.42, 0.065, (0, -0.06, 0), 32, 8, rot=(0, 0, 0)), tint, parent=g)
    finish(torus('bnCuff2', 0.43, 0.05, (0, 0.03, 0), 32, 8), tint, parent=g)
    o = ico('bnPom', 0.12, (0, 0.38, 0), 2)
    for v in o.data.vertices: v.co *= 1 + 0.18 * math.sin(v.co.x * 90) * math.cos(v.co.y * 70 + v.co.z * 50)
    finish(o, white, parent=g)
    # party hat: striped cone, gold pom, ruffle
    g = empty('hat_party')
    o = cyl('ptCone', 0.26, 0.6, (0, 0.25, 0), 20, r2=0.0)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.1], cuts=5)
    bm.to_mesh(o.data); bm.free()
    o.data.materials.append(tint); o.data.materials.append(white)
    for p in o.data.polygons:
        c = p.center; ang = math.atan2(c.y, c.x)
        p.material_index = 1 if math.sin(ang * 2 + c.z * 16) > 0.55 else 0
    o.rotation_euler = (0, -0.15, 0); finish(o, None, parent=g)
    finish(ico('ptPom', 0.09, (-0.08, 0.56, 0), 2), gold, parent=g)
    finish(torus('ptRuffle', 0.26, 0.04, (0.0, -0.04, 0), 24, 6, rot=(0, -0.15, 0)), white, parent=g)
    # horns: curved, tapered, with ridges
    g = empty('hat_horns')
    for s in (-1, 1):
        pts_ = [(s * (0.22 + 0.17 * t), -0.05 + 0.5 * t - 0.12 * t * t, 0.02 - 0.05 * t) for t in [i / 6 for i in range(7)]]
        pts_ = [(s * (0.22 + 0.25 * math.sin(t * 1.4)), -0.06 + 0.42 * math.sin(t * 1.1), -0.02) for t in [i / 7 for i in range(8)]]
        tube('horn' + str(s), pts_, 0.085, horn, g, taper=[1.0, 0.95, 0.85, 0.72, 0.58, 0.42, 0.26, 0.05], res=3)
        for k in range(3):
            t = 0.12 + k * 0.12; px, py = s * (0.22 + 0.25 * math.sin(t * 1.4)), -0.06 + 0.42 * math.sin(t * 1.1)
            o = torus(f'hornRing{s}{k}', 0.075 - k * 0.012, 0.012, (px, py, -0.02), 16, 4)
            o.rotation_euler = (0, s * -(0.8 - t * 0.5), 0); finish(o, steel, parent=g)
    # halo: glowing ring + sparkles
    g = empty('hat_halo')
    finish(torus('haloRing', 0.3, 0.045, (0, 0.3, 0), 36, 10), halo, parent=g)
    for i, (x, z) in enumerate([(0.34, 0.05), (-0.28, 0.2), (0.05, -0.33)]): star(f'haloSpark{i}', 0.04, 0.01, halo, (x, 0.36, z), (0, 0, i), g)
    # propeller beanie: rainbow panels, gold stem, spinning blades (node 'hat_propeller_spin')
    g = empty('hat_propeller')
    o = sphere('prDome', 0.42, (0, -0.06, 0), (1.02, 0.8, 1.02), 24, 12)
    for m_ in (red, yellow, blue, green): o.data.materials.append(m_)
    for p in o.data.polygons: p.material_index = int(((math.atan2(p.center.y, p.center.x) + math.pi) / math.tau) * 6) % 4
    finish(o, None, parent=g)
    finish(sphere('prBrim', 0.3, (0, -0.07, 0.3), (1, 0.06, 0.6)), blue, parent=g)
    finish(cyl('prStem', 0.03, 0.12, (0, 0.3, 0), 10), gold, parent=g)
    sp = empty('hat_propeller_spin', (0, 0.37, 0), g)
    for s in (-1, 1):
        o = box('prBlade' + str(s), (0.34, 0.03, 0.12), (s * 0.18, 0, 0), (s * 0.55, 0, 0))
        finish(o, red if s > 0 else blue, sub=1, parent=sp)
    finish(sphere('prHub', 0.05, (0, 0, 0), (1, 0.7, 1)), gold, parent=sp)
    # wizard: floppy wavy brim, bent crumpled cone, band + buckle, stars, tip ball
    g = empty('hat_wizard')
    def brim(bm):
        n, inner, outer = 48, [], []
        for i in range(n):
            a = i / n * math.tau; wob = 0.03 * math.sin(a * 5) + 0.02 * math.sin(a * 3 + 1)
            inner.append(bm.verts.new((math.cos(a) * 0.3, math.sin(a) * 0.3, 0)))
            outer.append(bm.verts.new((math.cos(a) * (0.58 + wob), math.sin(a) * (0.58 + wob), -0.06 + wob * 1.2)))
        for i in range(n): bm.faces.new((inner[i], inner[(i + 1) % n], outer[(i + 1) % n], outer[i]))
    o = mesh_from('wzBrim', brim); o.location = V(0, -0.02, 0); m = o.modifiers.new('thick', 'SOLIDIFY'); m.thickness = 0.035
    finish(o, tint, sub=1, parent=g)
    o = cyl('wzCone', 0.31, 0.95, (0, 0.46, 0), 18, r2=0.0, caps=False)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.1], cuts=7)
    for v in bm.verts:
        h = (v.co.z + 0.475) / 0.95
        v.co.x *= 1 + 0.05 * math.sin(h * 14); v.co.y += h ** 2.2 * 0.38; v.co.z -= h ** 2 * 0.12
    bm.to_mesh(o.data); bm.free(); finish(o, tint, sub=1, parent=g)
    def on(h, ang, out=0.012):
        r = 0.31 * (1 - h) * (1 + 0.05 * math.sin(h * 14)) + out
        return (math.sin(ang) * r, -0.015 + h * 0.95 - h ** 2 * 0.12, math.cos(ang) * r - h ** 2.2 * 0.38)
    finish(cyl('wzBand', 0.315, 0.09, (0, 0.06, 0), 24), gold, parent=g)
    finish(sphere('wzBuckle', 0.05, (0, 0.06, 0.32), (1.2, 1, 0.4)), gold, parent=g)
    finish(sphere('wzTip', 0.05, on(1.0, 0, 0)), gold, parent=g)
    for i, (h, a, r) in enumerate([(0.33, 0.45, 0.07), (0.55, -0.6, 0.05), (0.72, 0.2, 0.04)]): star(f'wzStar{i}', r, 0.02, starM, on(h, a), (math.radians(-14 - 12 * i), 0, a), g)
    # viking: riveted steel helmet, gold band, nose guard, big curved horns
    g = empty('hat_viking')
    finish(sphere('vkDome', 0.42, (0, 0.0, 0), (1.02, 0.8, 1.02), 24, 14), steel, parent=g)
    finish(torus('vkBand', 0.425, 0.04, (0, -0.03, 0), 36, 6), gold, parent=g)
    finish(box('vkRidge', (0.06, 0.06, 0.8), (0, 0.29, 0)), gold, sub=1, parent=g)
    finish(box('vkNose', (0.07, 0.24, 0.04), (0, -0.14, 0.42)), gold, sub=1, parent=g, bevel=0.2)
    for i in range(12):
        a = i / 12 * math.tau
        if abs(math.sin(a)) > 0.9: continue
        finish(sphere(f'vkRivet{i}', 0.022, (math.sin(a) * 0.45, -0.03, math.cos(a) * 0.45), (1, 1, 1), 8, 6), steel, parent=g)
    for s in (-1, 1):
        pts_ = [(s * (0.36 + 0.28 * t), 0.02 + 0.45 * t * t + 0.12 * t, -0.02 - 0.05 * t) for t in [i / 7 for i in range(8)]]
        tube('vkHorn' + str(s), pts_, 0.08, horn, g, taper=[1.0, 0.96, 0.88, 0.76, 0.6, 0.45, 0.28, 0.06], res=3)
        o = torus('vkHornRing' + str(s), 0.075, 0.018, (s * 0.38, 0.03, -0.02), 16, 4); o.rotation_euler = (0, s * 1.3, 0); finish(o, gold, parent=g)

character(); hairs(); hats()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
