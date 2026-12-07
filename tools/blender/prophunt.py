# Prop Hunt disguises -> games/prophunt/models.glb. One model per KINDS id (games/prophunt/props.js), same footprint:
# origin = bottom centre, front = +z, sized to KINDS[].size. Materials are named c_<hex>: the game bakes them into
# vertex colours (it merges every prop of a level into one mesh).
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'prophunt.glb')
reset()
W, INK, CHROME, DARK = 0xffffff, 0x2a2140, 0xd9dee8, 0x3a3550
PI = math.pi
cur = None
def M(c): return mat('c_%06x' % c, c)
def lite(o):
    md = o.modifiers.get('bevel')
    if md: md.segments = 1
    return o
def rot(o, rx=0, ry=0, rz=0): o.rotation_euler = (rx, -rz, ry); return o
def B(x, y, z, w, h, d, c, rx=0, ry=0, rz=0, bev=0.012):
    o = box('b', (w, h, d), (x, y, z)); rot(o, rx, ry, rz); return lite(finish(o, M(c), parent=cur, bevel=min(bev, w / 3, h / 3, d / 3), smooth=False))
def C(x, y, z, rt, rb, h, c, rx=0, ry=0, rz=0, seg=14, bev=0.008):
    o = cyl('c', rb, h, (x, y, z), min(seg, 16), r2=rt if rt != rb else None); rot(o, rx, ry, rz); return lite(finish(o, M(c), parent=cur, bevel=min(bev, h / 3)))
def S(x, y, z, r, c, sx=1, sy=1, sz=1, seg=12, rings=8):
    if r < 0.04: seg, rings = 8, 6
    return finish(sphere('s', r, (x, y, z), (sx, sy, sz), min(seg, 14), min(rings, 10)), M(c), parent=cur)
def K(x, y, z, r, h, c, rx=0, seg=16):
    o = cyl('k', r, h, (x, y, z), seg, r2=0.0); rot(o, rx); return finish(o, M(c), parent=cur)
def T(x, y, z, R, r, c, rx=0, ry=0, rz=0, arc=None):
    """torus standing in the x-y plane (like three's TorusGeometry); arc = keep only the upper part (handles)"""
    o = torus('t', R, r, (x, y, z), 16, 6); o.rotation_euler = (PI / 2, 0, 0)
    if arc is not None:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        me = o.data; bm = bmesh.new(); bm.from_mesh(me)
        kill = [v for v in bm.verts if v.co.y > R * 0.05 + r]   # local: y (later z) < 0 is the top half after rotation
        bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free()
    o.rotation_euler = (PI / 2 + rx, -rz, ry); return finish(o, M(c), parent=cur)
def kind(name):
    global cur; cur = empty(name); return cur

kind('toaster')
B(0, 0.11, 0, 0.34, 0.2, 0.2, 0xff8a9a, bev=0.04); B(0, 0.215, 0, 0.3, 0.03, 0.16, CHROME, bev=0.012)
for x in (-0.07, 0.07): B(x, 0.24, 0, 0.035, 0.05, 0.13, 0xf2b25c, bev=0.012); B(x, 0.232, 0, 0.05, 0.01, 0.145, INK, bev=0)
B(0.185, 0.14, 0, 0.03, 0.03, 0.06, INK); B(0, 0.06, 0.105, 0.2, 0.02, 0.01, CHROME, bev=0.004)
for x in (-0.13, 0.13): C(x, 0.005, 0.07, 0.015, 0.015, 0.01, DARK); C(x, 0.005, -0.07, 0.015, 0.015, 0.01, DARK)
S(-0.1, 0.12, 0.101, 0.012, 0xffffff, sz=0.3)

kind('kettle')
C(0, 0.11, 0, 0.1, 0.12, 0.2, 0x5ec8ff, seg=24, bev=0.02); S(0, 0.21, 0, 0.1, 0x5ec8ff, sy=0.5); S(0, 0.265, 0, 0.025, INK)
C(0.14, 0.15, 0, 0.018, 0.032, 0.14, 0x5ec8ff, rz=-0.9); T(-0.1, 0.15, 0, 0.06, 0.016, INK, rz=PI / 2, arc=1)
C(0, 0.012, 0, 0.12, 0.12, 0.024, DARK)

kind('mug')
C(0, 0.065, 0, 0.055, 0.05, 0.13, 0xffd84a, bev=0.01); C(0, 0.124, 0, 0.046, 0.046, 0.012, 0x6b3b1f, bev=0)
T(0.065, 0.068, 0, 0.032, 0.012, 0xffd84a, rz=-PI / 2, arc=1); S(0, 0.03, 0.054, 0.018, 0xff6ec7, sz=0.3)

kind('microwave')
B(0, 0.15, 0, 0.52, 0.3, 0.36, 0xf4f1ea, bev=0.03); B(-0.05, 0.15, 0.181, 0.32, 0.2, 0.012, 0x2a3a4a, bev=0.01)
B(-0.05, 0.15, 0.184, 0.27, 0.15, 0.008, 0x3d5468, bev=0.006); B(0.19, 0.15, 0.181, 0.08, 0.22, 0.012, 0xbfc6d0, bev=0.006)
B(0.19, 0.22, 0.188, 0.045, 0.022, 0.01, 0x7cff8c, bev=0); 
for i in range(3): C(0.19, 0.17 - i * 0.04, 0.19, 0.012, 0.012, 0.012, DARK, rx=PI / 2, seg=10)
B(-0.05, 0.15, 0.192, 0.01, 0.12, 0.012, CHROME, bev=0)

kind('fruitbowl')
C(0, 0.045, 0, 0.16, 0.09, 0.09, 0x7ed0b0, seg=24, bev=0.015); T(0, 0.09, 0, 0.155, 0.012, 0x5fb898, rx=PI / 2)
for x, z, c in ((-0.05, 0, 0xff4b4b), (0.06, 0.03, 0xffd23f), (0, -0.06, 0x7ed957), (0.02, 0.07, 0xff9a2e)):
    S(x, 0.115, z, 0.055, c); C(x, 0.175, z, 0.004, 0.004, 0.02, 0x6b3b1f, seg=6)
S(-0.03, 0.18, 0.02, 0.045, 0xb45ff0, sx=1.2, sy=0.7)

kind('plant')
C(0, 0.16, 0, 0.18, 0.14, 0.32, 0xd9733a, seg=24, bev=0.01); C(0, 0.33, 0, 0.195, 0.195, 0.045, 0xb85c2c, seg=24, bev=0.01)
C(0, 0.35, 0, 0.17, 0.17, 0.01, 0x5a3a20)
for x, y, z, r in ((0, 0.6, 0, 0.2), (0.12, 0.5, 0.07, 0.13), (-0.11, 0.52, -0.05, 0.14), (0.02, 0.76, -0.02, 0.12), (-0.08, 0.66, 0.09, 0.1), (0.1, 0.68, -0.08, 0.1)):
    S(x, y, z, r, 0x46b85a if r > 0.11 else 0x5ccf6a, seg=12, rings=8)

kind('floorlamp')
C(0, 0.02, 0, 0.17, 0.18, 0.04, DARK, bev=0.01); C(0, 0.7, 0, 0.022, 0.022, 1.36, DARK, seg=10)
C(0, 1.32, 0, 0.13, 0.2, 0.3, 0xffe9a8, bev=0.01); T(0, 1.17, 0, 0.198, 0.012, 0xe0c070, rx=PI / 2); C(0, 0.6, 0, 0.035, 0.035, 0.04, CHROME, seg=10)

kind('tablelamp')
C(0, 0.03, 0, 0.09, 0.1, 0.06, 0x9a6bff, bev=0.01); S(0, 0.13, 0, 0.08, 0x9a6bff); C(0, 0.24, 0, 0.012, 0.012, 0.12, DARK, seg=8)
C(0, 0.36, 0, 0.08, 0.13, 0.17, 0xfff0b8, bev=0.008); T(0, 0.28, 0, 0.128, 0.008, 0xe0c070, rx=PI / 2)

kind('books')
cols = (0xff5a5f, 0x3ea6ff, 0x4cd964, 0xffcc00)
for i in range(4):
    x = 0.02 if i % 2 else -0.015; ry = (i - 1.5) * 0.08
    B(x, 0.027 + i * 0.054, 0, 0.27 - i * 0.02, 0.05, 0.2, cols[i], ry=ry, bev=0.008)
    B(x, 0.027 + i * 0.054, 0.003, 0.25 - i * 0.02, 0.04, 0.2, 0xfff6e0, ry=ry, bev=0)

kind('box')
B(0, 0.23, 0, 0.56, 0.46, 0.56, 0xc8945a, bev=0.015); B(0, 0.465, 0, 0.13, 0.012, 0.57, 0xe8d29a, bev=0)
B(0.18, 0.3, 0.282, 0.14, 0.1, 0.01, W, bev=0); B(0.18, 0.3, 0.287, 0.1, 0.012, 0.004, INK, bev=0)
for s in (-1, 1): B(s * 0.2, 0.47, 0, 0.16, 0.012, 0.5, 0xb88450, rz=s * 0.25, bev=0)

kind('trash')
C(0, 0.28, 0, 0.19, 0.16, 0.56, 0x8f9bb3, seg=24, bev=0.01)
for y in (0.12, 0.44): T(0, y, 0, 0.18, 0.008, 0x707b94, rx=PI / 2)
C(0, 0.585, 0, 0.205, 0.205, 0.05, 0x707b94, seg=24, bev=0.015); B(0, 0.625, 0, 0.12, 0.03, 0.04, DARK, bev=0.01)
B(0, 0.3, 0.17, 0.08, 0.1, 0.01, 0x4cd964, bev=0)

kind('chair')
for x, z in ((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19)): B(x, 0.22, z, 0.05, 0.44, 0.05, 0xa8683a, bev=0.01)
B(0, 0.46, 0, 0.48, 0.05, 0.48, 0xc97f45, bev=0.015)
for x in (-0.19, 0.19): B(x, 0.7, -0.215, 0.05, 0.44, 0.05, 0xa8683a, bev=0.01)
B(0, 0.86, -0.215, 0.46, 0.1, 0.05, 0xc97f45, bev=0.015); B(0, 0.66, -0.215, 0.38, 0.06, 0.03, 0xc97f45, bev=0.01)
B(0, 0.5, 0.02, 0.38, 0.04, 0.38, 0xff7aa0, bev=0.018)

kind('teddy')
Cb = 0xc98b52
S(0, 0.13, 0, 0.13, Cb, sy=1.05); S(0, 0.32, 0, 0.1, Cb)
for s in (-1, 1):
    S(s * 0.075, 0.41, 0, 0.04, Cb); S(s * 0.075, 0.41, 0.015, 0.022, 0xf2d0a4, sz=0.5)
    S(s * 0.12, 0.17, 0.05, 0.05, Cb); S(s * 0.07, 0.04, 0.08, 0.055, Cb, sz=1.2); S(s * 0.07, 0.04, 0.13, 0.03, 0xf2d0a4, sz=0.4)
S(0, 0.3, 0.085, 0.04, 0xf2d0a4); S(0, 0.31, 0.12, 0.014, INK)
for s in (-1, 1): S(s * 0.035, 0.345, 0.088, 0.013, INK)
B(0, 0.235, 0.05, 0.14, 0.035, 0.06, 0xff5a5f, bev=0.01); S(0, 0.235, 0.085, 0.022, 0xff5a5f, sx=1.4, sz=0.6)

kind('clock')
C(0, 0.13, 0, 0.11, 0.11, 0.08, 0xff6b4a, rx=PI / 2, seg=24, bev=0.015); C(0, 0.13, 0.042, 0.09, 0.09, 0.01, W, rx=PI / 2, seg=24, bev=0)
B(0, 0.16, 0.05, 0.012, 0.06, 0.006, INK, bev=0); B(0.02, 0.13, 0.05, 0.05, 0.012, 0.006, INK, bev=0); S(0, 0.13, 0.05, 0.01, INK)
for i in range(12):
    a = i / 12 * math.tau; B(math.sin(a) * 0.075, 0.13 + math.cos(a) * 0.075, 0.048, 0.008, 0.016 if i % 3 == 0 else 0.008, 0.004, INK, rz=-a, bev=0)
for s in (-1, 1): S(s * 0.07, 0.25, 0, 0.035, 0xffd23f); B(s * 0.06, 0.02, 0, 0.025, 0.04, 0.025, INK, bev=0.006)
C(0, 0.255, 0, 0.012, 0.012, 0.03, 0xffd23f, seg=8)

kind('vase')
C(0, 0.1, 0, 0.06, 0.08, 0.2, 0x4f7cff, bev=0.01); S(0, 0.1, 0, 0.085, 0x4f7cff, sy=0.9); T(0, 0.2, 0, 0.06, 0.012, 0x3a5fd0, rx=PI / 2)
for x, z, c in ((0, 0, 0xff6ec7), (0.05, 0.03, 0xffd23f), (-0.05, -0.02, 0xff5a5f)):
    C(x * 0.6, 0.29, z * 0.6, 0.006, 0.006, 0.2, 0x3a9a4a, seg=6); S(x, 0.42, z, 0.045, c); S(x, 0.43, z, 0.018, 0xfff3a0)
S(0.03, 0.33, 0.02, 0.03, 0x46b85a, sx=1.6, sy=0.4)

kind('duck')
S(0, 0.06, 0, 0.09, 0xffd23f, sz=1.25, sy=0.75); S(0, 0.14, 0.05, 0.06, 0xffd23f); K(0, 0.135, 0.12, 0.025, 0.05, 0xff8c42, rx=PI / 2)
S(0, 0.09, -0.1, 0.04, 0xffd23f, sy=0.6)
for s in (-1, 1): S(s * 0.03, 0.16, 0.095, 0.012, INK); S(s * 0.075, 0.07, 0, 0.04, 0xffc21a, sx=0.4, sz=1.3)

kind('laundry')
B(0, 0.18, 0, 0.5, 0.36, 0.38, 0xe9d6a6, bev=0.03)
for y in (0.09, 0.18, 0.27): B(0, y, 0.19, 0.46, 0.012, 0.01, 0xcdb582, bev=0); B(0, y, -0.19, 0.46, 0.012, 0.01, 0xcdb582, bev=0)
for x, c in ((-0.1, 0x3ea6ff), (0.08, 0xff6ec7), (0, 0x4cd964)): S(x, 0.36, x * 0.4, 0.11, c, sy=0.6)
for s in (-1, 1): B(s * 0.24, 0.3, 0, 0.02, 0.05, 0.12, 0xcdb582, bev=0.006)

kind('pillow')
S(0, 0.08, 0, 0.25, 0xfff4e0, sy=0.32, sz=0.68, seg=20); S(0, 0.09, 0, 0.18, 0xffb6cf, sy=0.3, sz=0.6)
for sx in (-1, 1):
    for sz in (-1, 1): S(sx * 0.22, 0.08, sz * 0.13, 0.03, 0xfff4e0)

kind('globe')
C(0, 0.02, 0, 0.1, 0.12, 0.04, DARK, bev=0.01); C(0, 0.12, 0, 0.015, 0.015, 0.18, DARK, seg=8); S(0, 0.32, 0, 0.15, 0x3ea6ff, seg=20, rings=14)
T(0, 0.32, 0, 0.17, 0.01, 0xffd23f, ry=0.4, arc=None)
S(0.05, 0.36, 0.08, 0.08, 0x4cd964, sy=0.7); S(-0.08, 0.28, 0.06, 0.06, 0x4cd964, sy=0.8); S(0.02, 0.24, -0.11, 0.07, 0x4cd964); S(0, 0.46, 0, 0.04, W, sy=0.4)

kind('backpack')
B(0, 0.21, 0, 0.34, 0.42, 0.2, 0x3ea6ff, bev=0.05); S(0, 0.42, 0, 0.17, 0x3ea6ff, sy=0.4, sz=0.58)
B(0, 0.15, 0.115, 0.24, 0.18, 0.05, 0xffcc00, bev=0.03); B(0, 0.24, 0.142, 0.2, 0.012, 0.006, DARK, bev=0)
B(0, 0.47, 0, 0.1, 0.03, 0.03, DARK)
for s in (-1, 1): B(s * 0.1, 0.24, -0.11, 0.04, 0.34, 0.02, DARK, bev=0.006)
for s in (-1, 1): B(s * 0.175, 0.16, 0, 0.03, 0.12, 0.12, 0x2f86d6, bev=0.01)

kind('ball')
S(0, 0.13, 0, 0.13, 0xff8c42, seg=20, rings=14)
T(0, 0.13, 0, 0.131, 0.006, INK); T(0, 0.13, 0, 0.131, 0.006, INK, ry=PI / 2); T(0, 0.13, 0, 0.131, 0.006, INK, rx=PI / 2)

kind('cone')
B(0, 0.02, 0, 0.36, 0.04, 0.36, 0xff6a1a, bev=0.01); K(0, 0.3, 0, 0.14, 0.52, 0xff7a2a, seg=20)
C(0, 0.24, 0, 0.098, 0.115, 0.07, W, seg=20, bev=0); C(0, 0.38, 0, 0.06, 0.074, 0.05, W, seg=20, bev=0)

kind('microscope')
B(0, 0.02, 0, 0.2, 0.04, 0.24, DARK, bev=0.01); B(0, 0.14, -0.07, 0.05, 0.22, 0.05, 0xeef2f8, bev=0.01); B(0, 0.12, 0.02, 0.14, 0.02, 0.12, DARK, bev=0.005)
C(0, 0.27, 0.0, 0.035, 0.03, 0.2, 0xeef2f8, rx=0.5); C(0, 0.36, -0.05, 0.026, 0.026, 0.06, DARK, rx=0.5, seg=10)
C(0, 0.17, 0.03, 0.02, 0.02, 0.05, CHROME, seg=10); S(-0.04, 0.17, -0.07, 0.022, DARK); B(0, 0.135, 0.03, 0.06, 0.004, 0.04, 0x9fdcff, bev=0)

kind('melon')
S(0, 0.15, 0, 0.16, 0x2f9a45, sx=1.3, sy=0.95, seg=20, rings=12)
for x in (-0.12, -0.04, 0.04, 0.12): S(x, 0.15, 0, 0.162, 0x1f6b30, sx=0.12, sy=0.96, sz=1.005)
C(0.2, 0.15, 0, 0.012, 0.012, 0.03, 0x6b3b1f, rz=PI / 2, seg=6)

kind('pumpkin')
for i in range(8):
    a = i / 8 * math.tau; S(math.sin(a) * 0.075, 0.15, math.cos(a) * 0.075, 0.125, 0xff8c2a if i % 2 else 0xf27a1a, sy=0.85)
C(0, 0.3, 0, 0.018, 0.03, 0.09, 0x3a9a4a, rz=0.2, seg=8); S(0.05, 0.3, 0.02, 0.04, 0x4cb85a, sx=1.5, sy=0.3)

kind('can')
C(0, 0.09, 0, 0.07, 0.07, 0.18, CHROME, seg=24, bev=0.01); C(0, 0.09, 0, 0.072, 0.072, 0.11, 0xff4b4b, seg=24, bev=0)
C(0, 0.09, 0, 0.073, 0.073, 0.03, W, seg=24, bev=0); T(0, 0.178, 0, 0.065, 0.005, 0xb8bfcc, rx=PI / 2)

kind('cereal')
B(0, 0.21, 0, 0.28, 0.42, 0.1, 0xffcc00, bev=0.01); B(0, 0.33, 0.051, 0.22, 0.1, 0.006, 0xff4b4b, bev=0)
S(0.02, 0.15, 0.05, 0.075, W, sz=0.15); S(0.02, 0.16, 0.062, 0.03, 0xff8c42, sz=0.4); S(-0.03, 0.13, 0.062, 0.025, 0xc98b52, sz=0.4)
B(0, 0.415, 0, 0.27, 0.012, 0.09, 0xf0b800, bev=0)

kind('bottle')
C(0, 0.13, 0, 0.055, 0.055, 0.26, 0x3fd06a, seg=20, bev=0.01); C(0, 0.3, 0, 0.02, 0.055, 0.1, 0x3fd06a, seg=20, bev=0)
C(0, 0.38, 0, 0.02, 0.02, 0.06, 0x3fd06a, seg=12, bev=0); C(0, 0.41, 0, 0.024, 0.024, 0.024, 0xff4b4b, seg=12, bev=0.004)
C(0, 0.14, 0, 0.057, 0.057, 0.1, W, seg=20, bev=0); C(0, 0.14, 0, 0.058, 0.058, 0.03, 0xff4b4b, seg=20, bev=0)

kind('bread')
S(0, 0.07, 0, 0.17, 0xe0a050, sy=0.45, sz=0.55, seg=20)
for x in (-0.09, -0.03, 0.03, 0.09): B(x, 0.135, 0, 0.022, 0.012, 0.1, 0xf3d29a, ry=0.5, bev=0)

kind('basket')
B(0, 0.12, 0, 0.48, 0.24, 0.32, 0xff4b5e, bev=0.02); B(0, 0.235, 0, 0.44, 0.012, 0.28, 0xb8243a, bev=0)
for x in (-0.16, -0.08, 0, 0.08, 0.16): B(x, 0.12, 0.161, 0.03, 0.16, 0.008, 0xd83448, bev=0)
tube('handle', arc_pts(0, 0.24, 0, 0.17, 0, math.pi, 12), 0.015, M(DARK), cur); B(0, 0.41, 0, 0.12, 0.035, 0.04, DARK, bev=0.01)

kind('wetfloor')
B(0, 0.32, 0.07, 0.34, 0.64, 0.03, 0xffd23f, rx=-0.22, bev=0.01); B(0, 0.32, -0.07, 0.34, 0.64, 0.03, 0xffd23f, rx=0.22, bev=0.01)
B(0, 0.36, 0.145, 0.14, 0.14, 0.006, INK, rx=-0.22, bev=0); B(0, 0.2, 0.118, 0.26, 0.04, 0.006, INK, rx=-0.22, bev=0)
B(0, 0.62, 0, 0.1, 0.04, 0.06, 0xf0b800, bev=0.01)

kind('guitar')
S(0, 0.22, 0, 0.19, 0xd9733a, sz=0.4, seg=20); S(0, 0.45, 0, 0.14, 0xd9733a, sz=0.4, seg=20)
C(0, 0.33, 0.07, 0.055, 0.055, 0.012, 0x3a2418, rx=PI / 2, seg=20, bev=0); B(0, 0.17, 0.073, 0.12, 0.025, 0.02, 0x3a2418, bev=0.005)
B(0, 0.75, 0, 0.06, 0.48, 0.04, 0x6b3b1f, bev=0.008); B(0, 1.0, 0, 0.1, 0.12, 0.05, 0x3a2418, bev=0.015)
for x in (-0.015, 0.015): B(x, 0.6, 0.03, 0.004, 0.8, 0.004, 0xeeeeee, bev=0)
for s in (-1, 1):
    for k in range(3): C(s * 0.06, 0.96 + k * 0.03, 0, 0.008, 0.008, 0.03, CHROME, rz=PI / 2, seg=6)

kind('monitor')
B(0, 0.015, 0, 0.22, 0.03, 0.16, DARK, bev=0.008); B(0, 0.09, -0.02, 0.05, 0.14, 0.04, DARK, bev=0.008); B(0, 0.28, 0, 0.5, 0.3, 0.04, 0x2a2a35, bev=0.015)
B(0, 0.285, 0.021, 0.44, 0.23, 0.006, 0x3ea6ff, bev=0); B(-0.08, 0.31, 0.025, 0.18, 0.05, 0.003, 0xffffff, bev=0)
B(0.06, 0.24, 0.025, 0.2, 0.04, 0.003, 0x7ed957, bev=0); S(0.2, 0.15, 0.022, 0.008, 0x7cff8c)

kind('cactus')
C(0, 0.05, 0, 0.08, 0.065, 0.1, 0xff8ab0, seg=20, bev=0.01); C(0, 0.1, 0, 0.07, 0.07, 0.01, 0x6b4a30, bev=0)
C(0, 0.19, 0, 0.045, 0.05, 0.2, 0x3fae5a, seg=12, bev=0); S(0, 0.29, 0, 0.045, 0x3fae5a, seg=12)
C(0.06, 0.2, 0, 0.022, 0.022, 0.08, 0x3fae5a, rz=-1.1, seg=10, bev=0); C(0.085, 0.25, 0, 0.02, 0.022, 0.06, 0x3fae5a, seg=10, bev=0); S(0.085, 0.28, 0, 0.02, 0x3fae5a)
S(0, 0.335, 0, 0.022, 0xff6ec7)

kind('wcan')
C(0, 0.12, 0, 0.1, 0.11, 0.24, 0x4cd964, seg=20, bev=0.015); C(0.17, 0.17, 0, 0.015, 0.025, 0.28, 0x4cd964, rz=-1.0, seg=10, bev=0)
C(0.29, 0.25, 0, 0.04, 0.02, 0.05, 0x4cd964, rz=-1.0, seg=12, bev=0); C(0.31, 0.265, 0, 0.042, 0.042, 0.006, 0x3a9a4a, rz=-1.0, seg=12, bev=0)
T(-0.02, 0.24, 0, 0.08, 0.014, 0x3a9a4a, arc=1); S(0, 0.12, 0.1, 0.03, 0xffd23f, sz=0.3)

kind('gift')
B(0, 0.15, 0, 0.34, 0.3, 0.34, 0xff5a8a, bev=0.01); B(0, 0.15, 0, 0.07, 0.31, 0.35, 0xffd23f, bev=0); B(0, 0.15, 0, 0.35, 0.31, 0.07, 0xffd23f, bev=0)
B(0, 0.31, 0, 0.36, 0.04, 0.36, 0xff5a8a, bev=0.01)
T(-0.05, 0.36, 0, 0.05, 0.016, 0xffd23f, rz=0.5); T(0.05, 0.36, 0, 0.05, 0.016, 0xffd23f, rz=-0.5); S(0, 0.34, 0, 0.02, 0xffd23f)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
