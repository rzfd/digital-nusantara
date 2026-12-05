"""Teknisi tech_a: tinggi ~1.65 m (tanpa helm), seragam biru tua + rompi oranye reflektif,
helm putih, tas perkakas. Menghadap -Y. Armature tech_a_rig dengan action `walk` (24 frame, loop)
dan `idle` (48 frame, loop).
Jalankan: blender --background --python scripts/build_teknisi.py
Hasil: scene SC_teknisi, render ke renders/, file blend/teknisi.blend.
"""
import sys, os, math, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(globals().get("__file__", r"D:\Blender-DigitalNusantara\scripts\x.py"))))
import common as C
importlib.reload(C)
import bpy
import numpy as np
from mathutils import Matrix, Vector

BONES = {  # nama: (head, tail, parent)
    "hips": ((0, 0, 0.92), (0, 0, 1.02), None),
    "spine": ((0, 0, 1.02), (0, 0, 1.40), "hips"),
    "head": ((0, 0, 1.42), (0, 0, 1.70), "spine"),
    "upperarm.L": ((0.215, 0, 1.38), (0.225, 0, 1.11), "spine"),
    "forearm.L": ((0.225, 0, 1.11), (0.23, 0, 0.84), "upperarm.L"),
    "upperarm.R": ((-0.215, 0, 1.38), (-0.225, 0, 1.11), "spine"),
    "forearm.R": ((-0.225, 0, 1.11), (-0.23, 0, 0.84), "upperarm.R"),
    "thigh.L": ((0.095, 0, 0.92), (0.095, 0, 0.49), "hips"),
    "shin.L": ((0.095, 0, 0.49), (0.095, 0, 0.07), "thigh.L"),
    "thigh.R": ((-0.095, 0, 0.92), (-0.095, 0, 0.49), "hips"),
    "shin.R": ((-0.095, 0, 0.49), (-0.095, 0, 0.07), "thigh.R"),
}


def mats():
    return {
        "skin": C.material("M_skin", "#b9825a", 0.6),
        "hair": C.material("M_hair", "#1e1813", 0.7),
        "shirt": C.material("M_uniform_navy", "#24324a", 0.8),
        "pants": C.material("M_pants_navy", "#1d2638", 0.85),
        "vest": C.material("M_vest_orange", "#e0682a", 0.7),
        "reflect": C.material("M_vest_reflective", "#d9dcd6", 0.3),
        "helmet": C.material("M_helmet_white", "#f2f0ea", 0.35),
        "shoe": C.material("M_shoe", "#2a211b", 0.7),
        "bag": C.material("M_toolbag", "#3b3229", 0.8),
        "belt": C.material("M_belt", "#1a1a1a", 0.6),
    }


def limb(mb, top, bot, r_top, r_bot, m, seg=8):
    a, b = Vector(top), Vector(bot)
    v = b - a
    Mx = Matrix.Translation(a) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mb.cyl(r_top, 0, v.length, m, seg=seg, M=Mx, r_top=r_bot, top=True, bottom=True)


def build_mesh(coll, M):
    mb = C.MB("tech_a_visual", tex_m=1.0)
    for s, sx in (("L", 1), ("R", -1)):
        x = 0.095 * sx
        mb.set_group("shin." + s)
        mb.box(x - 0.055, -0.15, 0, x + 0.055, 0.07, 0.085, M["shoe"], bottom=True)
        limb(mb, (x, 0, 0.50), (x, 0, 0.075), 0.068, 0.055, M["pants"])
        mb.set_group("thigh." + s)
        limb(mb, (x, 0, 0.93), (x, 0, 0.48), 0.088, 0.072, M["pants"])
        xa = 0.222 * sx
        mb.set_group("upperarm." + s)
        limb(mb, (xa, 0, 1.39), (xa, 0, 1.10), 0.052, 0.045, M["shirt"])
        mb.set_group("forearm." + s)
        limb(mb, (xa, 0, 1.115), (xa, 0, 0.86), 0.040, 0.034, M["skin"])
        mb.box(xa - 0.03, -0.04, 0.76, xa + 0.03, 0.04, 0.87, M["skin"], bottom=True)  # tangan
    mb.set_group("hips")
    mb.prism([(-0.17, -0.10), (0.17, -0.10), (0.17, 0.10), (-0.17, 0.10)], 0.86, 1.03, M["pants"], bottom=True)
    mb.prism([(-0.175, -0.105), (0.175, -0.105), (0.175, 0.105), (-0.175, 0.105)], 0.98, 1.03, M["belt"], top=False)
    mb.box(0.18, -0.07, 0.80, 0.27, 0.09, 1.00, M["bag"], bottom=True)            # tas perkakas
    mb.box(0.27, -0.03, 0.86, 0.285, 0.05, 0.95, M["belt"], sides="+x")
    mb.set_group("spine")
    torso = [(-0.16, -0.10), (0.16, -0.10), (0.16, 0.10), (-0.16, 0.10)]
    chest = [(-0.21, -0.12), (0.21, -0.12), (0.21, 0.12), (-0.21, 0.12)]
    # torso meruncing: bawah sempit, bahu lebar
    for i in range(4):
        (a0, b0), (a1, b1) = torso[i], torso[(i + 1) % 4]
        (c0, d0), (c1, d1) = chest[i], chest[(i + 1) % 4]
        mb.face([(a0, b0, 1.02), (a1, b1, 1.02), (c1, d1, 1.38), (c0, d0, 1.38)], M["shirt"])
    mb.face([(x, y, 1.42) for x, y in [(-0.17, -0.09), (0.17, -0.09), (0.17, 0.09), (-0.17, 0.09)]], M["shirt"])
    for i in range(4):
        (c0, d0), (c1, d1) = chest[i], chest[(i + 1) % 4]
        k = 0.8
        mb.face([(c0, d0, 1.38), (c1, d1, 1.38), (c1 * k, d1 * 0.75, 1.42), (c0 * k, d0 * 0.75, 1.42)], M["shirt"])
    # rompi oranye (sedikit di luar torso) + strip reflektif
    vt = [(-0.165, -0.11), (0.165, -0.11), (0.165, 0.11), (-0.165, 0.11)]
    vc = [(-0.205, -0.13), (0.205, -0.13), (0.205, 0.13), (-0.205, 0.13)]
    for i in range(4):
        (a0, b0), (a1, b1) = vt[i], vt[(i + 1) % 4]
        (c0, d0), (c1, d1) = vc[i], vc[(i + 1) % 4]
        t = lambda p, q, f: (p + (q - p) * f)
        z0, z1 = 1.04, 1.36
        for fa, fb, m in ((0.0, 0.36, M["vest"]), (0.36, 0.46, M["reflect"]), (0.46, 0.70, M["vest"]),
                          (0.70, 0.80, M["reflect"]), (0.80, 1.0, M["vest"])):
            za, zb = z0 + (z1 - z0) * fa, z0 + (z1 - z0) * fb
            mb.face([(t(a0, c0, fa), t(b0, d0, fa), za), (t(a1, c1, fa), t(b1, d1, fa), za),
                     (t(a1, c1, fb), t(b1, d1, fb), zb), (t(a0, c0, fb), t(b0, d0, fb), zb)], m)
    mb.set_group("head")
    limb(mb, (0, 0, 1.40), (0, 0, 1.47), 0.048, 0.046, M["skin"], seg=8)
    mb.blob((0, -0.005, 1.545), 0.098, M["skin"], subdiv=2, jitter=0.0, squash=1.12, seed=1)
    mb.blob((0, 0.025, 1.565), 0.092, M["hair"], subdiv=2, jitter=0.0, squash=1.05, seed=2)
    # helm: kubah + lidah depan
    mb.cyl(0.118, 1.60, 1.665, M["helmet"], seg=12, r_top=0.098, top=False)
    mb.blob((0, 0.01, 1.66), 0.10, M["helmet"], subdiv=2, jitter=0.0, squash=0.55, seed=3)
    mb.box(-0.09, -0.19, 1.595, 0.09, -0.08, 1.615, M["helmet"], bottom=True)
    ob = mb.finish(coll)
    return ob


def build_rig(sc, coll, mesh_ob):
    arm = bpy.data.armatures.new("tech_a_rig")
    rig = bpy.data.objects.new("tech_a_rig", arm)
    coll.objects.link(rig)
    # edit bone butuh mode EDIT: sementara pindah window ke scene ini, lalu kembali
    vl = sc.view_layers[0]
    win = bpy.context.window or bpy.context.window_manager.windows[0]
    with bpy.context.temp_override(window=win, scene=sc, view_layer=vl, active_object=rig, object=rig,
                                   selected_objects=[rig], selected_editable_objects=[rig]):
        old_scene = win.scene
        win.scene = sc
        vl.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        eb = arm.edit_bones
        for n, (h, t, p) in BONES.items():
            b = eb.new(n)
            b.head, b.tail = h, t
            b.roll = 0
        for n, (h, t, p) in BONES.items():
            if p:
                eb[n].parent = eb[p]
                eb[n].use_connect = (Vector(eb[p].tail) - Vector(h)).length < 1e-4
        bpy.ops.object.mode_set(mode="OBJECT")
        win.scene = old_scene
    mesh_ob.parent = rig
    mod = mesh_ob.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    return rig


def _axis(rig, bone):
    """Indeks sumbu lokal tulang yang searah sumbu dunia X (+ tanda) -> ayunan maju/mundur."""
    R = rig.data.bones[bone].matrix_local.to_3x3()
    i = max(range(3), key=lambda k: abs(R.col[k].x))
    return i, (1 if R.col[i].x > 0 else -1)


def key_swing(rig, bone, frame, deg_forward):
    """deg_forward > 0 = ayun ke depan (-Y)."""
    pb = rig.pose.bones[bone]
    pb.rotation_mode = "XYZ"
    i, s = _axis(rig, bone)
    e = [0.0, 0.0, 0.0]
    e[i] = -math.radians(deg_forward) * s
    pb.rotation_euler = e
    pb.keyframe_insert("rotation_euler", frame=frame, group=bone)


def key_bob(rig, frame, dz):
    pb = rig.pose.bones["hips"]
    pb.location = (0, dz, 0)  # sumbu Y lokal hips = +Z dunia
    pb.keyframe_insert("location", frame=frame, group="hips")


def make_actions(rig):
    rig.animation_data_create()
    acts = {}
    # ---- walk: 24 frame / langkah ganda, loop 1..25
    act = bpy.data.actions.get("walk") or bpy.data.actions.new("walk")
    act.use_fake_user = True
    rig.animation_data.action = act
    thigh = {1: 24, 7: 2, 13: -22, 19: 4, 25: 24}
    shin = {1: -4, 4: -18, 7: -8, 13: -12, 16: -42, 19: -55, 22: -20, 25: -4}
    arm = {1: -20, 7: 0, 13: 20, 19: 0, 25: -20}
    def shift(d, off):
        out = {}
        for f, v in d.items():
            g = (f - 1 + off) % 24 + 1
            out[g] = v
        if 1 in out:
            out[25] = out[1]
        elif 25 in out:
            out[1] = out[25]
        return out
    for f, v in thigh.items():
        key_swing(rig, "thigh.L", f, v)
    for f, v in shift(thigh, 12).items():
        key_swing(rig, "thigh.R", f, v)
    for f, v in shin.items():
        key_swing(rig, "shin.L", f, v)
    for f, v in shift(shin, 12).items():
        key_swing(rig, "shin.R", f, v)
    for f, v in arm.items():
        key_swing(rig, "upperarm.L", f, v)
    for f, v in shift(arm, 12).items():
        key_swing(rig, "upperarm.R", f, v)
    for b in ("forearm.L", "forearm.R"):
        for f in (1, 13, 25):
            key_swing(rig, b, f, 14)
    for f, dz in {1: -0.02, 7: 0.015, 13: -0.02, 19: 0.015, 25: -0.02}.items():
        key_bob(rig, f, dz)
    for f in (1, 25):
        key_swing(rig, "spine", f, 4)
    act.frame_range = (1, 24)
    acts["walk"] = act
    # ---- idle: napas pelan, 48 frame
    act2 = bpy.data.actions.get("idle") or bpy.data.actions.new("idle")
    act2.use_fake_user = True
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
    rig.animation_data.action = act2
    for f, v in {1: 0, 25: 2.5, 49: 0}.items():
        key_swing(rig, "spine", f, v)
        key_swing(rig, "head", f, -v * 0.6)
    for b, sgn in (("upperarm.L", 1), ("upperarm.R", -1)):
        for f, v in {1: 2, 25: -1, 49: 2}.items():
            key_swing(rig, b, f, v * sgn)
    for b in ("forearm.L", "forearm.R"):
        for f, v in {1: 8, 25: 11, 49: 8}.items():
            key_swing(rig, b, f, v)
    for f, dz in {1: 0, 25: 0.006, 49: 0}.items():
        key_bob(rig, f, dz)
    act2.frame_range = (1, 48)
    acts["idle"] = act2
    return acts


def strip(paths, out):
    imgs = []
    for p in paths:
        im = bpy.data.images.load(p, check_existing=False)
        w, h = im.size
        imgs.append(np.array(im.pixels[:], np.float32).reshape(h, w, 4))
        bpy.data.images.remove(im)
    a = np.concatenate(imgs, axis=1)
    o = bpy.data.images.new("tmp_strip", a.shape[1], a.shape[0], alpha=True)
    o.pixels.foreach_set(a.ravel())
    o.filepath_raw = out
    o.file_format = "PNG"
    o.save()
    bpy.data.images.remove(o)


def build():
    sc = C.get_scene("SC_teknisi")
    coll = C.get_collection("teknisi", sc)
    C.clear_collection(coll)
    for a in ("walk", "idle"):
        if a in bpy.data.actions:
            bpy.data.actions.remove(bpy.data.actions[a])
    M = mats()
    body = build_mesh(coll, M)
    rig = build_rig(sc, coll, body)
    col = C.make_collider(body, "tech_a_collider", coll, dims=(0.6, 0.45, 1.70))
    col.parent = rig
    acts = make_actions(rig)
    cam = C.render_rig(sc)
    # bingkai tetap untuk semua frame (pakai pose diam)
    sc.frame_start, sc.frame_end = 1, 24
    rig.animation_data.action = acts["idle"]
    C.render_objects(sc, cam, [rig, body], os.path.join(C.RENDERS, "tech_a_idle.png"), frame=1)
    rig.animation_data.action = acts["walk"]
    cam.data.ortho_scale *= 1.15
    frames = [1, 4, 7, 10, 13, 16, 19, 22]
    paths = []
    sc.render.resolution_x = sc.render.resolution_y = 256
    for f in frames:
        # render still via operator selalu memakai frame 1 pada scene non-aktif -> pakai animation=True per frame
        sc.frame_start = sc.frame_end = f
        sc.render.filepath = os.path.join(C.RENDERS, "tech_a_walk_")
        bpy.ops.render.render(animation=True, scene=sc.name)
        paths.append(os.path.join(C.RENDERS, "tech_a_walk_%04d.png" % f))
    sc.frame_start, sc.frame_end = 1, 24
    strip(paths, os.path.join(C.RENDERS, "tech_a_walk_strip.png"))
    for p in paths:
        os.remove(p)
    sc.frame_set(1)
    blend = C.save_group(sc, "teknisi.blend", extra=tuple(acts.values()))
    print("tech_a tris", C.tris(body), "dims", tuple(round(v, 2) for v in body.dimensions))
    print("actions", [a.name for a in bpy.data.actions if a.name in ("walk", "idle")])
    print("saved", blend)


if __name__ == "__main__":
    build()
