"""Aset awan stylized untuk menutup zona terkunci (dibuat prosedural di sini, tanpa aset luar).
Jalankan:  D:\\Blender\\blender.exe -b --python scripts\\awan.py -- [preview.png]
Hasil: blend\\awan.blend dengan koleksi AWAN_cloud_a/b/c (objek cloud_x_visual, pivot tengah-bawah),
aksi `idle` (mengambang pelan, loop 96 frame) dan `unlock` (menyibak ke luar + naik + mengecil, 40 frame).
Gaya: gumpalan bulat tebal, dasar rata, sisi bawah abu-biru lembut. Tanpa collider (tidak bisa diinjak)."""
import sys, os, math, random
import bpy, bmesh
from mathutils import Vector

REPO = r"D:\Blender-DigitalNusantara\_repo_p0\assets-src\3d"
sys.path[:0] = [os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "lib")]
import common as C

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = argv[0] if argv else r"D:\Blender-DigitalNusantara\renders\awan_sheet.png"

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene


def cloud_mats():
    top = C.material("M_cloud_top", "#fdfaf3", 0.95)
    bot = C.material("M_cloud_under", "#b9c1d2", 0.95)
    for m in (top, bot):
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Subsurface Weight"].default_value = 0.06
        b.inputs["Subsurface Scale"].default_value = 0.6
    return top, bot


def cloud(name, seed, L, W, tiers):
    """L x W = jejak (m). tiers = jumlah gumpalan atas. Dasar rata di z = 0."""
    rng = random.Random(seed)
    bm = bmesh.new()
    puffs = []
    n = 8
    for i in range(n):                                      # cincin gumpalan bawah (membentuk siluet bergelombang)
        a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
        r = rng.uniform(3.0, 4.6) * (L + W) / 22
        puffs.append((math.cos(a) * (L / 2 - r * 0.75), math.sin(a) * (W / 2 - r * 0.75), r * 0.42, r))
    R0 = (L + W) / 5.2
    puffs.append((0, 0, 2.0, R0))                           # inti
    for i in range(tiers + 3):                              # gumpalan atas kecil-kecil menempel di permukaan inti
        a = rng.uniform(0, 2 * math.pi)
        el = rng.uniform(0.35, 1.1)
        r = rng.uniform(2.2, 3.6) * (L + W) / 24
        d = R0 * 0.82
        puffs.append((math.cos(a) * math.cos(el) * d * L / (L + W) * 2, math.sin(a) * math.cos(el) * d * W / (L + W) * 2,
                      2.0 + math.sin(el) * d * 0.86, r))
    for (x, y, z, r) in puffs:
        m = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=r)
        for v in m["verts"]:
            v.co.x += x; v.co.y += y; v.co.z = v.co.z * 0.86 + z
    for v in bm.verts:                                      # dasar rata
        if v.co.z < 0.0:
            v.co.z = 0.0
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    top, bot = cloud_mats()
    me.materials.append(top)
    me.materials.append(bot)
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = 1 if p.normal.z < -0.35 or p.center.z < 0.6 else 0
    ob = bpy.data.objects.new(name, me)
    return ob, len(me.polygons)


VAR = [("cloud_a", 11, 24, 16, 3), ("cloud_b", 23, 30, 18, 4), ("cloud_c", 37, 18, 14, 2)]
report = []
for i, (key, seed, L, W, t) in enumerate(VAR):
    col = bpy.data.collections.new("AWAN_" + key)
    sc.collection.children.link(col)
    ob, nf = cloud(key + "_visual", seed, L, W, t)
    col.objects.link(ob)
    ob.location = (i * 40.0 - 40.0, 0, 0)
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    report.append((key, tris))

# ---------------- aksi (satu action per gerakan); dipasang ke objek, dipakai ulang oleh instance di layout
demo = bpy.data.objects.get("cloud_a_visual")
idle = bpy.data.actions.new("idle"); idle.use_fake_user = True
unlock = bpy.data.actions.new("unlock"); unlock.use_fake_user = True
base = demo.location.copy()
demo.animation_data_create()
demo.animation_data.action = idle
for f, dz in ((1, 0.0), (25, 0.7), (49, 0.0), (73, -0.5), (97, 0.0)):
    demo.location = base + Vector((0, 0, dz))
    demo.keyframe_insert("location", frame=f)
demo.animation_data.action = unlock
for f, off, dz, s in ((1, 0.0, 0.0, 1.0), (14, 3.0, 2.0, 1.05), (40, 34.0, 14.0, 0.12)):
    demo.location = base + Vector((off, -off * 0.3, dz))
    demo.scale = (s, s, s)
    demo.keyframe_insert("location", frame=f)
    demo.keyframe_insert("scale", frame=f)
demo.animation_data.action = None
demo.location = base
demo.scale = (1, 1, 1)

# ---------------- preview dari sudut CAM_ISO
cam = C.render_rig(sc)
sc.render.film_transparent = True
Rm = cam.rotation_euler.to_matrix()
right, up, fwd = Rm.col[0], Rm.col[1], Rm.col[2]
cam.data.ortho_scale = 130
cam.location = Vector((0, 0, 9)) + fwd * 300
sc.render.resolution_x, sc.render.resolution_y = 1536, 640
sc.cycles.samples = 64
sc.render.filepath = PREVIEW
bpy.ops.render.render(write_still=True)
for o in bpy.data.objects:                                  # simpan dengan pivot di origin
    if o.name.endswith("_visual"):
        o.location = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=r"D:\Blender-DigitalNusantara\blend\awan.blend", compress=True)
print("AWAN_OK", report)
