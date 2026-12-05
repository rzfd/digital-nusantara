"""Rakit & ekspor aset Digital Nusantara sesuai standar handoff (docs/ASSET_3D_UPGRADES.md).

Struktur per aset:  assets-src/3d/<kategori>/<slug>/<nama>/
    <nama>.blend         scene "<nama>" berisi root Empty + submesh, terkompresi
    <nama>.glb           game-ready (glTF Y-up, transform di-apply)
    <nama>_preview.png   render transparan 512x512 dari sudut CAM_ISO (elevasi 31.5 deg, rotasi 45 deg)
    <nama>.meta.json     dimensi, tris, material, tekstur, level/varian, collider, socket, provenance

Hirarki objek (Blender, Z-up; depan aset = -Y):
    <nama>                   Empty di titik tanah (0,0,0)
      <nama>_visual          mesh tampilan
      <nama>_visual_<part>   mesh terpisah bila perlu (mis. roda kendaraan)
      <nama>_collider        box sederhana (custom property collider=1; sembunyikan di engine)
      <nama>_socket_<x>      Empty penanda: door / fiber / parking / steer_* dst.
"""
import os, re, json
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT_ROOT = os.path.join(REPO, "assets-src", "3d")
PROVENANCE = ("original: dimodelkan prosedural dengan script bpy di repo ini (Blender 5.3), tekstur dibuat numpy; "
              "tanpa aset unduhan, tanpa generator model AI")


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def bounds(objs):
    pts = []
    for o in objs:
        M = o.matrix_basis
        if o.parent is not None:
            M = o.parent.matrix_basis @ M
        pts += [M @ v.co for v in o.data.vertices]
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    return [round(v, 3) for v in mn], [round(v, 3) for v in mx]


def join(objs, name):
    """Gabung beberapa mesh (transform di-bake) jadi satu objek bernama `name`."""
    objs = [o for o in objs if o.type == "MESH"]
    if len(objs) == 1:
        objs[0].name = name
        return objs[0]
    base = objs[0]
    bm = bmesh.new()
    mats = []
    for o in objs:
        me = o.data.copy()
        me.transform(o.matrix_basis)
        remap = {}
        for i, m in enumerate(me.materials):
            if m not in mats:
                mats.append(m)
            remap[i] = mats.index(m)
        for p in me.polygons:
            p.material_index = remap.get(p.material_index, 0)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    ob = bpy.data.objects.new(name, out)
    for c in base.users_collection:
        c.objects.link(ob)
    for o in objs:
        bpy.data.objects.remove(o)
    return ob


def split_by(ob, pred, name):
    """Pisahkan face yang memenuhi pred(center, [co]) ke objek baru `name`."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    keep = {f.index for f in bm.faces if pred(f.calc_center_median(), [v.co.copy() for v in f.verts])}
    if not keep:
        bm.free()
        return None
    me2 = me.copy()
    bm2 = bmesh.new()
    bm2.from_mesh(me2)
    bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if f.index not in keep], context="FACES")
    bm2.to_mesh(me2)
    bm2.free()
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in keep], context="FACES")
    bm.to_mesh(me)
    bm.free()
    me2.name = name
    o2 = bpy.data.objects.new(name, me2)
    for c in ob.users_collection:
        c.objects.link(o2)
    return o2


def set_pivot(o, center):
    """Pindahkan origin objek ke `center` (mis. poros roda) tanpa menggeser geometri di dunia."""
    c = Vector(center)
    o.data.transform(Matrix.Translation(-c))
    o.location = c


def assemble(name, visual, collider=None, sockets=None, extra_visuals=()):
    root = bpy.data.objects.new(name, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.5
    for c in visual.users_collection:
        c.objects.link(root)
    parts = []
    visual.name = name + "_visual"
    if visual.type == "MESH":
        visual.data.name = name + "_visual"
    parts.append(visual)
    for part, ev in extra_visuals:
        ev.name = "%s_visual_%s" % (name, part)
        ev.data.name = ev.name
        parts.append(ev)
    if collider is not None:
        collider.name = name + "_collider"
        collider.data.name = name + "_collider"
        collider["collider"] = 1
        collider.display_type = "WIRE"
        collider.hide_render = True
        parts.append(collider)
    for sname, loc in (sockets or {}).items():
        e = bpy.data.objects.new(name + "_socket_" + sname, None)
        e.empty_display_type = "ARROWS"
        e.empty_display_size = 0.3
        for c in visual.users_collection:
            c.objects.link(e)
        e.location = loc
        parts.append(e)
    # root di origin tanpa rotasi/skala -> cukup set parent (jangan baca matrix_world: belum dievaluasi)
    for p in parts:
        if p.parent is None:
            p.parent = root
            p.matrix_parent_inverse.identity()
    return root


def _materials(objs):
    mats, imgs = [], {}
    for o in objs:
        for m in o.data.materials:
            if m and m.name not in mats:
                mats.append(m.name)
                if m.node_tree:
                    for n in m.node_tree.nodes:
                        if n.type == "TEX_IMAGE" and n.image:
                            imgs[n.image.name] = list(n.image.size)
    return mats, imgs


def parse_name(name):
    m = re.match(r"dn_([a-z]+)_(.+)_(l\d\d)_(v\d\d)$", name)
    return m.group(1).upper(), m.group(2), m.group(3), m.group(4)


def asset_dir(name):
    cat, slug, _, _ = parse_name(name)
    return os.path.join(OUT_ROOT, cat.lower(), slug, name)


def export(root, meta_extra=None, preview_fn=None, export_anim=False):
    name = root.name
    cat, slug, lvl, var = parse_name(name)
    out = asset_dir(name)
    os.makedirs(out, exist_ok=True)
    objs = [root] + list(root.children_recursive)
    meshes = [o for o in objs if o.type == "MESH"]
    vis = [o for o in meshes if not o.get("collider")]
    col = [o for o in meshes if o.get("collider")]
    # Ekspor dari scene AKTIF (scene baru + temp_override membuat depsgraph crash di
    # BKE_base_eval_flags saat exporter glTF memanggil evaluated_depsgraph_get, Blender 5.3).
    sc = bpy.context.scene
    vl = bpy.context.view_layer
    sc.name = name
    for o in list(sc.collection.objects):          # objek default (kamera/lampu/kubus) dilepas, tidak dihapus
        if o not in objs:
            sc.collection.objects.unlink(o)
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    vl.update()
    if preview_fn is not None:
        preview_fn(sc, objs, os.path.join(out, name + "_preview.png"))
        vl.update()
    glb = os.path.join(out, name + ".glb")
    for o in vl.objects:
        o.select_set(o in objs)
    kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
              export_cameras=False, export_lights=False, export_extras=True, export_animations=bool(export_anim))
    if export_anim:
        kw.update(export_animation_mode=export_anim if isinstance(export_anim, str) else "ACTIONS", export_force_sampling=True)
    bpy.ops.export_scene.gltf(**kw)
    blend = os.path.join(out, name + ".blend")
    extra = set(bpy.data.actions) if export_anim else set()
    bpy.data.libraries.write(blend, {sc} | extra, path_remap="ABSOLUTE", compress=True, fake_user=True)
    mn, mx = bounds(vis)
    mats, imgs = _materials(vis)
    meta = {
        "name": name, "category": cat, "slug": slug, "level": lvl, "variant": var,
        "files": {"blend": name + ".blend", "glb": name + ".glb", "preview": name + "_preview.png"},
        "units": "meter", "up_axis_blend": "Z", "up_axis_glb": "Y (glTF)", "front": "-Y di Blender (= +Z di glTF)",
        "pivot": "titik tanah (0,0,0) di tengah tapak",
        "bounds_m": {"min": mn, "max": mx, "size": [round(b - a, 3) for a, b in zip(mn, mx)]},
        "triangles": {"visual": sum(tris(o) for o in vis), "collider": sum(tris(o) for o in col)},
        "submeshes": [o.name for o in objs if o.type in ("MESH", "ARMATURE")],
        "materials": mats, "material_count": len(mats),
        "textures": {k: "%dx%d" % tuple(v) for k, v in imgs.items()},
        "collider": ("box sederhana '%s_collider' (custom property collider=1; sembunyikan / ganti primitive fisika di engine)" % name) if col else "tidak ada",
        "sockets": {o.name.replace(name + "_socket_", ""): [round(v, 3) for v in o.location] for o in objs if "_socket_" in o.name},
        "known_issues": ["GLB belum divalidasi di engine (PlayCanvas): orientasi, skala, normal, UV, pivot perlu dicek saat import."],
        "provenance": PROVENANCE,
    }
    for k, v in (meta_extra or {}).items():
        if k == "known_issues":
            meta["known_issues"] += v
        else:
            meta[k] = v
    with open(os.path.join(out, name + ".meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    sizes = {fn: os.path.getsize(os.path.join(out, fn)) for fn in os.listdir(out)}
    return out, meta, sizes
