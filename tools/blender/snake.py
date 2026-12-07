# Snake props -> games/snake/models.glb: 'rock0'..'rock2' (asteroid crystal clusters, ~unit radius, sit on y=0), 'orb' (food pellet, unit radius)
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'snake.glb')
reset()
rock, rockL, rockD = mat('rockFlat', 0x7a55d6), mat('rockLightFlat', 0x9b7ff0), mat('rockDeepFlat', 0x4b2f9a)
cry = mat('crystalGlow', 0xff6be6)

def boulder(name, r, loc, sc, seed, parent, m):
    o = ico(name, r, loc, sub=1, scale=sc); random.seed(seed)
    for v in o.data.vertices: v.co *= 0.82 + random.random() * 0.3
    o.rotation_euler = (random.random(), random.random(), random.random())
    return finish(o, m, smooth=False, parent=parent)

def shard(name, r, h, loc, tilt, yaw, parent):
    o = cyl(name, r, h, (0, 0, 0), verts=6, r2=0.0)
    o.location = V(*loc); o.rotation_euler = (tilt * math.cos(yaw), tilt * math.sin(yaw), 0)
    me = o.data
    for v in me.vertices: v.co.z += h / 2
    return finish(o, cry, smooth=False, parent=parent)

for k in range(3):
    random.seed(10 + k); root = empty(f'rock{k}')
    boulder('main', 0.85, (0, 0.35, 0), (1.15, 0.8, 1.0), k * 7 + 1, root, rock)
    for i in range(3 + k):
        a = random.random() * math.tau; d = 0.75 + random.random() * 0.25
        boulder(f'side{i}', 0.32 + random.random() * 0.15, (math.cos(a) * d, 0.12, math.sin(a) * d), (1, 0.75, 1), k * 11 + i, root, rockL if i % 2 else rockD)
    for i in range(2 + k % 2):
        a = random.random() * math.tau
        shard(f'cry{i}', 0.16 + random.random() * 0.08, 0.7 + random.random() * 0.5, (math.cos(a) * 0.35, 0.55, math.sin(a) * 0.35), 0.45, a, root)

# orb: a little cut gem in three unlit shades of white (the game tints each one with its instance color)
orb = empty('orb')
sh = [mat('orbGlow', 0xffffff), mat('orbShadeGlow', 0xd2d2d2), mat('orbDeepGlow', 0xa0a0a0)]
def cut(bm):
    n = 8
    ring = lambda r, z, off: [bm.verts.new((math.cos((i + off) / n * math.tau) * r, math.sin((i + off) / n * math.tau) * r, z)) for i in range(n)]
    top, mid, low = ring(0.55, 0.55, 0), ring(1.0, 0.1, 0.5), ring(0.8, -0.3, 0)
    tip = bm.verts.new((0, 0, -0.95)); bm.faces.new(top).material_index = 0
    for i in range(n):
        j, k = (i + 1) % n, (i - 1) % n
        bm.faces.new((top[i], mid[k], mid[i])).material_index = 0
        bm.faces.new((top[i], mid[i], top[j])).material_index = 1
        bm.faces.new((mid[k], low[i], mid[i])).material_index = 1
        bm.faces.new((mid[i], low[i], low[j])).material_index = 2
        bm.faces.new((low[i], tip, low[j])).material_index = 2 - i % 2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
o = mesh_from('orbCut', cut)
for x in sh: o.data.materials.append(x)
finish(o, None, smooth=False, parent=orb)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
