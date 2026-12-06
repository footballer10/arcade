# Coin Grab (games/_template) pickups -> games/_template/models.glb: 'coin' (faces +z, stands upright) and 'gem'.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'coingrab.glb')
reset()
gold, deep = mat('goldCoin', 0xffd23f), mat('goldDeep', 0xe6a514)
# coin: bevelled disc, raised rim ring + star on both faces, milled edge
c = empty('coin')
o = cyl('disc', 0.42, 0.12, (0, 0, 0), 40); o.rotation_euler = (math.pi / 2, 0, 0); finish(o, gold, parent=c, bevel=0.03)
for side in (-1, 1):
    finish(torus('rim' + str(side), 0.36, 0.025, (0, 0, side * 0.055), 40, 6, rot=(math.pi / 2, 0, 0)), deep, parent=c)
    star('star' + str(side), 0.22, 0.04, deep, (0, 0, side * 0.05), (0, 0, 0) if side > 0 else (0, 0, math.pi), c)
for i in range(36):
    a = i / 36 * math.tau
    finish(box(f'mill{i}', (0.03, 0.018, 0.1), (math.cos(a) * 0.425, math.sin(a) * 0.425, 0), (0, 0, a)), deep, smooth=False, parent=c)
# gem: brilliant cut in three shades (faceted)
g = empty('gem')
m = [mat('gemFlat', 0x4de1ff), mat('gemLightFlat', 0x9ff0ff), mat('gemDeepFlat', 0x1fa8e0)]
def cut(bm):
    n = 10
    ring = lambda r, z, off: [bm.verts.new((math.cos((i + off) / n * math.tau) * r, math.sin((i + off) / n * math.tau) * r, z)) for i in range(n)]
    table, upper, g1, g2, low = ring(0.24, 0.24, 0), ring(0.4, 0.13, 0.5), ring(0.47, 0.04, 0), ring(0.47, -0.02, 0), ring(0.3, -0.22, 0.5)
    tip = bm.verts.new((0, 0, -0.52)); f = bm.faces.new(table); f.material_index = 1
    for i in range(n):
        j, k = (i + 1) % n, (i - 1) % n
        for vs, mi in (((table[i], upper[k], upper[i]), i % 2), ((table[i], upper[i], table[j]), 2), ((upper[i], g1[i], g1[j]), 0),
                       ((upper[k], g1[i], upper[i]), 1 + i % 2), ((g1[i], g2[i], g2[j], g1[j]), 2), ((g2[i], low[k], low[i]), 0),
                       ((g2[i], low[i], g2[j]), 1 - i % 2), ((low[i], tip, low[j]), 2 * (i % 2))):
            bm.faces.new(vs).material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
o = mesh_from('gemCut', cut)
for x in m: o.data.materials.append(x)
o.rotation_euler = (math.radians(12), 0, 0); finish(o, None, smooth=False, parent=g)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
