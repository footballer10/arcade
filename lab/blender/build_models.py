# Builds the Blender test models and exports each as a .glb next to this file.
# Run with Blender as a Python module:  python build_models.py   (pip install bpy==5.2.5)
# Coordinates in this file are written in three.js terms (y up, character faces +z) and converted for Blender.
import math, os, bpy, bmesh
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
def V(x, y, z): return (x, -z, y)          # three.js (x, y, z) -> Blender (x, -z, y)
def S(x, y, z): return (x, z, y)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()

MATS = {}
def mat(name, rgb, rough=0.6, metal=0.0, emit=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    col = (((rgb >> 16) & 255) / 255, ((rgb >> 8) & 255) / 255, (rgb & 255) / 255)
    lin = tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in col)
    b.inputs['Base Color'].default_value = (*lin, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*lin, 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*lin, 1)
    MATS[name] = m
    return m

def finish(o, m=None, sub=0, smooth=True, parent=None, bevel=0):
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if bevel: md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
    if sub: md = o.modifiers.new('sub', 'SUBSURF'); md.levels = sub; md.render_levels = sub
    if smooth: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    if parent: o.parent = parent
    return o

def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    e.location = V(*loc); e.parent = parent
    return e

def sphere(name, r, loc, scale=(1, 1, 1), seg=16, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=V(*loc))
    o = bpy.context.object; o.name = name; o.scale = S(*scale); return o

def cyl(name, r, depth, loc, verts=24, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=V(*loc))
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=V(*loc))
    o = bpy.context.object; o.name = name
    o.rotation_euler = (math.pi / 2, 0, 0)   # blender cylinders stand on z; three's y is blender z -> already upright
    o.rotation_euler = (0, 0, 0)
    return o

def capsule(name, r, length, loc, scale=(1, 1, 1)):
    # a smooth capsule: a cube with a strong subdivision, stretched (rounder and lighter than a uv capsule)
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(*loc))
    o = bpy.context.object; o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    for v in bm.verts:   # push the cube towards a capsule: round in x/y, straight sides in z (blender z = three y)
        x, y, z = v.co
        k = Vector((x, y, max(min(z, 0.5), -0.5) * 0)).length
        v.co.x, v.co.y = x * r * 2, y * r * 2
        v.co.z = z * (length + 2 * r)
    bm.to_mesh(o.data); bm.free()
    o.scale = S(*scale)
    return o

def to_mesh(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    return bpy.context.object

def arc(name, radius, start, end, thick, loc, rot=(0, 0, 0), m=None, parent=None, steps=12):
    # a little tube along an arc (eyebrows, smile): bezier-free, built from a curve object then converted
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(steps)
    for i in range(steps + 1):
        a = start + (end - start) * i / steps
        sp.points[i].co = (math.cos(a) * radius, 0, math.sin(a) * radius, 1)
    cu.bevel_depth = thick; cu.bevel_resolution = 3; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = V(*loc); o.rotation_euler = rot
    o = to_mesh(o)
    return finish(o, m, parent=parent)

def export(name):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + '.glb'), export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_materials='EXPORT')
    print('exported', name, os.path.getsize(os.path.join(OUT, name + '.glb')) // 1024, 'KB')

# ------------------------------------------------------------------ the player character
# Same joints as core/avatar.js so its pose / dance code drives it unchanged:
# body (pelvis) y 0.62 -> neck +0.7 -> head +0.34; shoulders (+-0.33, 0.52); hips (+-0.14, 0).
# Material names say what the game recolors: shirt, shirtDark (party color), skin, hair, pants, shoe, sole.
def character():
    reset()
    skin, shirt, dark = mat('skin', 0xf3c39b), mat('shirt', 0x3e6dff), mat('shirtDark', 0x2a3c9a)
    pants, shoe, sole = mat('pants', 0x2f3a63), mat('shoe', 0x26222e), mat('sole', 0xf4f1ea)
    hair, white, ink = mat('hair', 0x6b3e22), mat('white', 0xffffff, 0.3), mat('ink', 0x1d1633, 0.4)
    brow = mat('brow', 0x6b3e22)
    mouthM, cheek, tongue = mat('mouth', 0x5a1f2a), mat('cheek', 0xff8f9a), mat('tongue', 0xff6f7d)
    root = empty('avatar', (0, 0, 0)); rig = empty('rig', (0, 0, 0), root)
    body = empty('body', (0, 0.62, 0), rig)

    # torso: a tapered, rounded hoodie-like shape (wider chest, narrower waist)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1, depth=1, location=(0, 0, 0))
    t = bpy.context.object; t.name = 'torso'
    bm = bmesh.new(); bm.from_mesh(t.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.5], cuts=3)
    for v in bm.verts:
        h = v.co.z + 0.5                                   # 0 bottom .. 1 top
        w = 0.25 + 0.07 * math.sin(h * math.pi * 0.85)     # chest bulge
        if h > 0.95: w *= 0.78                             # shoulders round in
        v.co.x *= w * 1.1; v.co.y *= w * 0.86; v.co.z = -0.02 + h * 0.62
    bm.to_mesh(bm and t.data); bm.free()
    t.location = V(0, 0, 0); finish(t, shirt, sub=1, parent=body)
    # hem + collar + a chest stripe in the darker shade
    h = cyl('hem', 0.27, 0.07, (0, 0.04, 0), 24); h.scale = S(1.12, 1, 0.9); finish(h, dark, parent=body)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.045, location=V(0, 0.6, 0)); c = bpy.context.object; c.name = 'collar'
    finish(c, dark, parent=body)
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(0, 0.36, 0.235)); st = bpy.context.object; st.name = 'stripe'
    st.scale = S(0.46, 0.07, 0.05); finish(st, dark, sub=1, parent=body, bevel=0.2)
    # pocket
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(0, 0.16, 0.225)); pk = bpy.context.object; pk.name = 'pocket'
    pk.scale = S(0.24, 0.12, 0.04); finish(pk, dark, sub=1, parent=body)
    # hips / pants seat
    hp = sphere('hips', 0.27, (0, 0.0, 0), (1.04, 0.55, 0.82)); finish(hp, pants, parent=body)

    # head
    neck = empty('neck', (0, 0.7, 0), body); head = empty('head', (0, 0.34, 0), neck)
    hd = sphere('headMesh', 0.36, (0, 0, 0), (1.0, 0.96, 0.95), 28, 18); finish(hd, skin, parent=head)
    jaw = sphere('cheeks', 0.3, (0, -0.1, 0.05), (1.05, 0.7, 0.9), 20, 12); finish(jaw, skin, parent=head)
    for s in (-1, 1):
        side = 'L' if s < 0 else 'R'
        e = sphere('ear' + side, 0.075, (s * 0.35, -0.02, -0.02), (0.55, 1, 0.8)); finish(e, skin, parent=head)
        ew = sphere('eye' + side, 0.095, (s * 0.13, 0.03, 0.29), (0.95, 1.3, 0.62), 24, 16); finish(ew, white, parent=head)
        pu = sphere('pupil' + side, 0.06, (s * 0.13, 0.02, 0.338), (1, 1.2, 0.5), 20, 12); finish(pu, ink, parent=head)
        gl = sphere('glint' + side, 0.022, (s * 0.13 + 0.024, 0.065, 0.365), (1, 1, 0.5), 10, 6); finish(gl, white, parent=head)
        arc('brow' + side, 0.12, math.radians(65), math.radians(115), 0.016, (s * 0.13, 0.06, 0.315), (0, 0, s * 0.12), brow, head)
        ck = sphere('cheek' + side, 0.055, (s * 0.21, -0.09, 0.285), (1.2, 0.75, 0.3), 16, 8); finish(ck, cheek, parent=head)
    ns = sphere('nose', 0.05, (0, -0.035, 0.355), (1, 0.85, 0.8)); finish(ns, skin, parent=head)
    arc('smile', 0.085, math.radians(200), math.radians(340), 0.02, (0, -0.07, 0.33), (0, 0, 0), mouthM, head)
    tg = sphere('tongue', 0.035, (0, -0.15, 0.327), (1.3, 0.6, 0.5)); finish(tg, tongue, parent=head)

    # hair (short): a cap with a swept fringe made of soft tufts
    cap = sphere('hairCap', 0.39, (0, 0.025, -0.02), (1.03, 1, 1.05), 24, 16)
    bm = bmesh.new(); bm.from_mesh(cap.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02 - (0.18 if v.co.y > 0.1 else 0) + (0.2 if v.co.y < -0.2 else 0)], context='VERTS')
    bm.to_mesh(cap.data); bm.free()
    cap.rotation_euler = (math.radians(14), 0, 0)
    sol = cap.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = 0.03
    finish(cap, hair, parent=head)
    for i, (x, rz, sc) in enumerate([(-0.2, 0.5, 1.0), (-0.08, 0.25, 1.15), (0.05, -0.05, 1.2), (0.17, -0.35, 1.0), (0.26, -0.6, 0.8)]):
        tf = sphere(f'tuft{i}', 0.1, (x, 0.31 - abs(x) * 0.3, 0.22 - abs(x) * 0.15), (0.9 * sc, 0.5, 1.2 * sc), 16, 10)
        tf.rotation_euler = (math.radians(-35), 0, rz); finish(tf, hair, parent=head)

    # arms: shirt sleeve, skin forearm, mitten hand with thumb
    for s in (-1, 1):
        side = 'L' if s < 0 else 'R'
        sh = empty('arm' + side, (s * 0.33, 0.52, 0), body); sh.rotation_euler = (0, s * -0.18, 0)
        sl = capsule('sleeve' + side, 0.1, 0.12, (0, -0.1, 0)); finish(sl, shirt, sub=1, parent=sh)
        fa = capsule('forearm' + side, 0.075, 0.14, (s * 0.02, -0.3, 0)); finish(fa, skin, sub=1, parent=sh)
        hd2 = sphere('hand' + side, 0.1, (s * 0.03, -0.45, 0.01), (0.9, 1.05, 0.75), 16, 10); finish(hd2, skin, parent=sh)
        th = sphere('thumb' + side, 0.04, (s * -0.02, -0.42, 0.08), (0.8, 1.3, 0.8)); finish(th, skin, parent=sh)
        cf = cyl('cuff' + side, 0.105, 0.05, (0, -0.2, 0), 16); finish(cf, dark, parent=sh)
        # legs: trousers + sneaker (rounded toe, white sole, laces)
        lg = empty('leg' + side, (s * 0.14, 0.0, 0), body)
        pl = capsule('pantsLeg' + side, 0.11, 0.25, (0, -0.24, 0)); finish(pl, pants, sub=1, parent=lg)
        bpy.ops.mesh.primitive_cube_add(size=1, location=V(0, -0.52, 0.06)); sh2 = bpy.context.object; sh2.name = 'shoe' + side
        bm = bmesh.new(); bm.from_mesh(sh2.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
        for v in bm.verts:
            if v.co.y < -0.2 and v.co.z > 0.2: v.co.z -= 0.25       # lower toe box (blender -y = three +z, front)
        bm.to_mesh(sh2.data); bm.free()
        sh2.scale = S(0.21, 0.14, 0.34); finish(sh2, shoe, sub=1, parent=lg)
        bpy.ops.mesh.primitive_cube_add(size=1, location=V(0, -0.585, 0.065)); so = bpy.context.object; so.name = 'sole' + side
        so.scale = S(0.225, 0.045, 0.37); finish(so, sole, sub=1, parent=lg, bevel=0.15)
        for k in range(3):
            bpy.ops.mesh.primitive_cube_add(size=1, location=V(0, -0.445 + k * 0.0, 0.11 + k * 0.045)); la = bpy.context.object; la.name = f'lace{side}{k}'
            la.scale = S(0.12, 0.018, 0.02); la.location = V(0, -0.47 - k * 0.015, 0.1 + k * 0.05); finish(la, sole, parent=lg)
    export('character')

# ------------------------------------------------------------------ hats (origin = top of the head)
def crown():
    reset()
    gold, red, blue, green, velvet, white = mat('gold', 0xffcc33, 0.25, 0.9), mat('red', 0xe23b3b, 0.2), mat('blue', 0x3e6dff, 0.2), mat('green', 0x2fd27a, 0.2), mat('velvet', 0xb0213a, 0.9), mat('white', 0xffffff, 0.3)
    hat = empty('hat', (0, 0, 0))
    # band with five pointed peaks: a ring whose top edge rises in points, then thickened + bevelled
    n, pts = 80, 5
    bm = bmesh.new()
    rings = []
    for j, frac in enumerate((0.0, 0.5, 1.0)):
        ring = []
        for i in range(n):
            a = i / n * math.tau
            peak = abs(math.cos(a * pts / 2)) ** 3
            top = 0.16 + 0.16 * peak
            hgt = frac * top
            r = 0.33 - 0.02 * frac
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, hgt)))
        rings.append(ring)
    for j in range(2):
        for i in range(n):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % n], rings[j + 1][(i + 1) % n], rings[j + 1][i]))
    me = bpy.data.meshes.new('crownBand'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('crownBand', me); bpy.context.collection.objects.link(o); o.location = V(0, -0.02, 0)
    sol = o.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = 0.035; sol.offset = 0
    finish(o, gold, sub=1, parent=hat)
    # rims, velvet cushion, ball on each peak, gems around the band
    for y in (-0.005, 0.12):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.33 - (0.0 if y < 0 else 0.008), minor_radius=0.022, major_segments=48, location=V(0, y - 0.02, 0)); r = bpy.context.object; r.name = 'rim'; finish(r, gold, parent=hat)
    cu = sphere('cushion', 0.31, (0, 0.04, 0), (1, 0.55, 1)); finish(cu, velvet, parent=hat)
    for i in range(pts):
        a = i / pts * math.tau
        b = sphere(f'peakBall{i}', 0.04, (math.sin(a) * 0.32, 0.31, math.cos(a) * 0.32)); finish(b, gold, parent=hat)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.05, location=V(math.sin(a + math.pi / pts) * 0.345, 0.07, math.cos(a + math.pi / pts) * 0.345))
        g = bpy.context.object; g.name = f'gem{i}'; g.scale = S(1, 1.25, 0.6)
        g.rotation_euler = (0, 0, -(a + math.pi / pts)); finish(g, (red, blue, green)[i % 3], smooth=False, parent=hat)
    cr = sphere('topBall', 0.06, (0, 0.27, 0)); finish(cr, gold, parent=hat)
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(0, 0.36, 0)); x = bpy.context.object; x.scale = S(0.03, 0.14, 0.03); finish(x, gold, parent=hat, bevel=0.3)
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(0, 0.38, 0)); x = bpy.context.object; x.scale = S(0.1, 0.03, 0.03); finish(x, gold, parent=hat, bevel=0.3)
    export('hat_crown')

def wizard():
    reset()
    cloth, band, gold, star = mat('tint', 0x5b3fd1, 0.85), mat('band', 0xffcc33, 0.4, 0.5), mat('gold', 0xffcc33, 0.25, 0.9), mat('star', 0xfff27a, 0.3, 0, 0.6)
    hat = empty('hat', (0, 0, 0))
    # wide floppy brim with a wavy edge
    bm = bmesh.new(); n = 64; inner, outer = [], []
    for i in range(n):
        a = i / n * math.tau
        wob = 0.03 * math.sin(a * 5) + 0.02 * math.sin(a * 3 + 1)
        inner.append(bm.verts.new((math.cos(a) * 0.3, math.sin(a) * 0.3, 0)))
        outer.append(bm.verts.new((math.cos(a) * (0.6 + wob), math.sin(a) * (0.6 + wob), -0.06 + wob * 1.2)))
    for i in range(n): bm.faces.new((inner[i], inner[(i + 1) % n], outer[(i + 1) % n], outer[i]))
    me = bpy.data.meshes.new('brim'); bm.to_mesh(me); bm.free()
    b = bpy.data.objects.new('brim', me); bpy.context.collection.objects.link(b); b.location = V(0, -0.02, 0)
    s = b.modifiers.new('thick', 'SOLIDIFY'); s.thickness = 0.035
    finish(b, cloth, sub=2, parent=hat)
    # tall cone, crumpled and bent backwards at the tip
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.31, radius2=0.0, depth=0.95, location=V(0, 0.46, 0), end_fill_type='NOTHING')
    c = bpy.context.object; c.name = 'cone'
    bm = bmesh.new(); bm.from_mesh(c.data)
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 0.1], cuts=8)
    for v in bm.verts:
        h = (v.co.z + 0.475) / 0.95
        v.co.x *= 1 + 0.05 * math.sin(h * 14)       # crumples
        v.co.y += h ** 2.2 * 0.38                   # bend backwards (blender +y = three -z)
        v.co.z -= h ** 2 * 0.12
    bm.to_mesh(c.data); bm.free()
    finish(c, cloth, sub=2, parent=hat)
    bd = cyl('band', 0.315, 0.09, (0, 0.06, 0), 32); finish(bd, band, sub=1, parent=hat)
    bk = sphere('buckle', 0.05, (0, 0.06, 0.32), (1.2, 1, 0.4)); finish(bk, gold, parent=hat)
    def onCone(h, ang, out=0.012):   # point on the bent cone at height fraction h, angle ang (0 = front)
        r = 0.31 * (1 - h) * (1 + 0.05 * math.sin(h * 14)) + out
        return (math.sin(ang) * r, -0.015 + h * 0.95 - h ** 2 * 0.12, math.cos(ang) * r - h ** 2.2 * 0.38)
    tip = sphere('tipBall', 0.05, onCone(1.0, 0, 0)); finish(tip, gold, parent=hat)
    # little five-point stars on the cone
    def starMesh(name, r, loc, rot):
        bm = bmesh.new(); vs = []
        for i in range(10):
            a = i / 10 * math.tau + math.pi / 2; rr = r if i % 2 == 0 else r * 0.45
            vs.append(bm.verts.new((math.cos(a) * rr, 0, math.sin(a) * rr)))
        f = bm.faces.new(vs); bmesh.ops.extrude_face_region(bm, geom=[f]); 
        for v in bm.verts[10:]: v.co.y -= 0.02
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = V(*loc); o.rotation_euler = rot
        return finish(o, star, smooth=False, parent=hat)
    starMesh('star1', 0.07, onCone(0.33, 0.45), (math.radians(-14), 0, 0.45))
    starMesh('star2', 0.05, onCone(0.55, -0.6), (math.radians(-22), 0, -0.6))
    starMesh('star3', 0.04, onCone(0.72, 0.2), (math.radians(-40), 0, 0.2))
    export('hat_wizard')

# ------------------------------------------------------------------ Coin Grab pickups
def coin():
    reset()
    gold, deep = mat('gold', 0xffd23f, 0.25, 0.8), mat('goldDeep', 0xe6a514, 0.3, 0.8)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.42, depth=0.12, location=(0, 0, 0))
    c = bpy.context.object; c.name = 'coin'; c.rotation_euler = (math.pi / 2, 0, 0)   # faces the camera (+z in three)
    finish(c, gold, bevel=0.03)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.025, major_segments=48, location=(0, 0, 0))
    for side in (-1, 1):
        r = bpy.context.object if side < 0 else None
        if r is None:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.36, minor_radius=0.025, major_segments=48, location=(0, 0, 0)); r = bpy.context.object
        r.rotation_euler = (math.pi / 2, 0, 0); r.location = (0, side * 0.055, 0); finish(r, deep)
        bm = bmesh.new(); vs = []
        for i in range(10):
            a = i / 10 * math.tau + math.pi / 2; rr = 0.22 if i % 2 == 0 else 0.1
            vs.append(bm.verts.new((math.cos(a) * rr, 0, math.sin(a) * rr)))
        f = bm.faces.new(vs); res = bmesh.ops.extrude_face_region(bm, geom=[f])
        for v in [g for g in res['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co.y += side * 0.04
        me = bpy.data.meshes.new('star'); bm.to_mesh(me); bm.free()
        s = bpy.data.objects.new('star', me); bpy.context.collection.objects.link(s); s.location = (0, side * 0.05, 0)
        finish(s, deep, smooth=False, bevel=0.01)
    # milled edge
    for i in range(48):
        a = i / 48 * math.tau
        bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * 0.425, 0, math.sin(a) * 0.425))
        k = bpy.context.object; k.scale = (0.018, 0.1, 0.03); k.rotation_euler = (0, -a, 0); finish(k, deep, smooth=False)
    export('coin')

def gem():
    reset()
    m = [mat('gem', 0x4de1ff, 0.05, 0, 0.15), mat('gemLight', 0x9ff0ff, 0.05, 0, 0.25), mat('gemDeep', 0x1fa8e0, 0.05, 0, 0.1)]
    # brilliant cut: table, star + kite facets on the crown, a short girdle, two-tier pavilion to a point
    bm = bmesh.new(); n = 10
    ring = lambda r, z, off: [bm.verts.new((math.cos((i + off) / n * math.tau) * r, math.sin((i + off) / n * math.tau) * r, z)) for i in range(n)]
    table, upper, g1, g2, low = ring(0.24, 0.24, 0), ring(0.4, 0.13, 0.5), ring(0.47, 0.04, 0), ring(0.47, -0.02, 0), ring(0.3, -0.22, 0.5)
    tip = bm.verts.new((0, 0, -0.52))
    faces = []
    faces.append((bm.faces.new(table), 1))
    for i in range(n):
        j, k = (i + 1) % n, (i - 1) % n
        faces.append((bm.faces.new((table[i], upper[k], upper[i])), 0 if i % 2 else 1))      # star facets
        faces.append((bm.faces.new((table[i], upper[i], table[j])), 2))
        faces.append((bm.faces.new((upper[i], g1[i], g1[j])), 0))                             # kite facets
        faces.append((bm.faces.new((upper[k], g1[i], upper[i])), 1 if i % 2 else 2))
        faces.append((bm.faces.new((g1[i], g2[i], g2[j], g1[j])), 2))                         # girdle
        faces.append((bm.faces.new((g2[i], low[k], low[i])), 0))                              # pavilion
        faces.append((bm.faces.new((g2[i], low[i], g2[j])), 1 if i % 2 else 0))
        faces.append((bm.faces.new((low[i], tip, low[j])), 2 if i % 2 else 0))
    for f, mi in faces: f.material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('gem'); bm.to_mesh(me); bm.free()
    for x in m: me.materials.append(x)
    g = bpy.data.objects.new('gem', me); bpy.context.collection.objects.link(g)
    g.rotation_euler = (math.radians(12), 0, 0)
    export('gem')

character(); crown(); wizard(); coin(); gem()
