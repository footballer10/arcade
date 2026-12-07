# Floor Is Falling tiles -> games/floorfall/models.glb. Shapes only (the game keeps its glassy layer materials):
# 'tile' (hex, corner radius 0.9, y -0.44..0, corners at 0/60/120..deg like the code hex) and 'cap' (crystal inlay, y 0..0.08).
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'floorfall.glb')
reset()
glass = mat('glass', 0xffffff)

def hexring(bm, r, y): return [bm.verts.new(V(math.cos(i / 6 * math.tau) * r, y, math.sin(i / 6 * math.tau) * r)) for i in range(6)]
def loft(bm, rings, top_peak=None, bottom=True):
    for a, b in zip(rings, rings[1:]):
        for i in range(6): j = (i + 1) % 6; bm.faces.new((a[i], a[j], b[j], b[i]))
    if top_peak is not None:
        c = bm.verts.new(V(0, top_peak, 0))
        for i in range(6): bm.faces.new((rings[0][i], c, rings[0][(i + 1) % 6]))
    else: bm.faces.new(rings[0][::-1])
    if bottom: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

def tile(bm):   # faceted top, chamfered rims, slight waist so stacked layers read as cut gems
    loft(bm, [hexring(bm, 0.74, 0.0), hexring(bm, 0.86, -0.035), hexring(bm, 0.9, -0.09), hexring(bm, 0.88, -0.3), hexring(bm, 0.78, -0.44)], top_peak=0.025)
def cap(bm):
    loft(bm, [hexring(bm, 0.5, 0.06), hexring(bm, 0.62, 0.045), hexring(bm, 0.74, 0.0)], top_peak=0.085)
r = empty('tile'); finish(mesh_from('tileBody', tile), glass, smooth=False, parent=r)
r = empty('cap'); finish(mesh_from('capGem', cap), glass, smooth=False, parent=r)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
export(OUT)
