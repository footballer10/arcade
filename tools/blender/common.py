# Shared helpers for the Blender model scripts (run with Blender as a Python module: pip install bpy==5.2.5).
# Coordinates are written in three.js terms (y up, things face +z) and converted for Blender (z up, front = -y).
import math, os, bpy, bmesh
from mathutils import Vector

def V(x, y, z): return (x, -z, y)
def S(x, y, z): return (x, z, y)

MATS = {}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()

def mat(name, rgb, rough=0.6, metal=0.0):
    """Material by NAME: the game recolors / restyles by name (see core/avatar.js), the color is the default."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    col = (((rgb >> 16) & 255) / 255, ((rgb >> 8) & 255) / 255, (rgb & 255) / 255)
    lin = tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in col)
    b.inputs['Base Color'].default_value = (*lin, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    m.diffuse_color = (*lin, 1); MATS[name] = m
    return m

def finish(o, m=None, sub=0, smooth=True, parent=None, bevel=0):
    if m is not None: o.data.materials.clear(); o.data.materials.append(m)
    if bevel: md = o.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = 2; md.limit_method = 'ANGLE'
    if sub: md = o.modifiers.new('sub', 'SUBSURF'); md.levels = sub; md.render_levels = sub
    o.data.polygons.foreach_set('use_smooth', [smooth] * len(o.data.polygons))
    if parent is not None: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(e)
    e.location = V(*loc); e.parent = parent
    return e

def sphere(name, r, loc, scale=(1, 1, 1), seg=16, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=V(*loc))
    o = bpy.context.object; o.name = name; o.scale = S(*scale); return o

def ico(name, r, loc, sub=1, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=V(*loc))
    o = bpy.context.object; o.name = name; o.scale = S(*scale); return o

def cyl(name, r, depth, loc, verts=24, r2=None, caps=True):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=V(*loc), end_fill_type='NGON' if caps else 'NOTHING')
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=V(*loc), end_fill_type='NGON' if caps else 'NOTHING')
    o = bpy.context.object; o.name = name; return o

def torus(name, R, r, loc, major=32, minor=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=major, minor_segments=minor, location=V(*loc))
    o = bpy.context.object; o.name = name; o.rotation_euler = rot; return o

def box(name, size, loc, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(*loc))
    o = bpy.context.object; o.name = name; o.scale = S(*size); o.rotation_euler = rot; return o

def capsule(name, r, length, loc, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=V(*loc))
    o = bpy.context.object; o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    for v in bm.verts: v.co.x *= r * 2; v.co.y *= r * 2; v.co.z *= length + 2 * r
    bm.to_mesh(o.data); bm.free()
    o.scale = S(*scale); return o

def mesh_from(name, build):
    """build(bm) fills a bmesh; returns the new object."""
    bm = bmesh.new(); build(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o

def to_mesh(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH'); return bpy.context.object

def tube(name, pts, thick, m=None, parent=None, taper=None, res=2):
    """A round tube through three.js points (horns, brows, smiles). taper: list of radius factors per point."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*V(*p), 1)
        if taper: sp.points[i].radius = taper[i]
    cu.bevel_depth = thick; cu.bevel_resolution = res; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o = to_mesh(o); o.name = name
    return finish(o, m, parent=parent)

def arc_pts(cx, cy, cz, r, a0, a1, n=10):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * r, cy + math.sin(a0 + (a1 - a0) * i / n) * r, cz) for i in range(n + 1)]

def star(name, r, depth, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, inner=0.45):
    def b(bm):
        vs = [bm.verts.new((math.cos(i / 10 * math.tau + math.pi / 2) * (r if i % 2 == 0 else r * inner), 0, math.sin(i / 10 * math.tau + math.pi / 2) * (r if i % 2 == 0 else r * inner))) for i in range(10)]
        f = bm.faces.new(vs); res = bmesh.ops.extrude_face_region(bm, geom=[f])
        for v in [g for g in res['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co.y -= depth
    o = mesh_from(name, b); o.location = V(*loc); o.rotation_euler = rot
    return finish(o, m, smooth=False, parent=parent)

def export(path):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True,
                              export_materials='EXPORT', export_texcoords=False, export_normals=True)
    print('exported', os.path.basename(path), os.path.getsize(path) // 1024, 'KB')
