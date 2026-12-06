"""Karakter P0 (NPC) dengan satu rig bersama `dn_rig_human` + klip animasi (ANIM).
Tinggi ~1.65 m, menghadap -Y. Rig 11 tulang (hips, spine, head, upperarm/forearm L/R, thigh/shin L/R).
Klip (24 fps, in-place / tanpa root motion; gerak maju dikendalikan simulasi):
  idle 48f loop, walk 24f loop, carry 24f loop, install_fiber 48f loop, repair_odp 48f loop, ride_motor 24f loop.
ride_motor: taruh root karakter di socket `rider_root` motor (0, 0.18, 0) dengan arah sama."""
import math
import bpy
from mathutils import Vector, Matrix
import common as C
import build_teknisi as BT

FPS = 24
CLIPS = {"idle": 48, "walk": 24, "carry": 24, "install_fiber": 48, "repair_odp": 48, "ride_motor": 24,
         "run": 16, "sit": 48, "type": 48, "phone": 48, "climb": 32, "rack_work": 48}
BASE_CLIPS = ["idle", "walk", "carry", "install_fiber", "repair_odp", "ride_motor"]   # set klip NPC P0 (jangan diubah)
CLIP_NOTES = {
    "idle": "berdiri bernapas pelan",
    "walk": "jalan, 1 siklus langkah ganda; kecepatan simulasi disarankan ~1.3 m/s",
    "carry": "jalan sambil membawa barang di depan dada (lengan maju, tanpa ayunan)",
    "install_fiber": "kedua tangan di atas kepala memasang/menarik kabel (dipakai di tangga / dekat tiang)",
    "repair_odp": "berdiri menghadap kotak ODP setinggi dada, tangan bergantian bekerja",
    "ride_motor": "duduk di motor, tangan di setang; root karakter = socket rider_root motor",
    "run": "lari, 1 siklus langkah ganda 16f; kecepatan simulasi disarankan ~3.2 m/s",
    "sit": "duduk di kursi bernapas pelan; dudukan kursi 0.45 m, sendi pinggul tepat di atas root (kursi di bawah/belakang root)",
    "type": "duduk mengetik; meja 0.74 m, tepi meja ~0.30 m di depan root (-Y)",
    "phone": "berdiri menelepon, tangan kanan di dekat wajah, kepala sedikit miring",
    "climb": "memanjat tangga in-place; tangga ~0.30 m di depan root; simulasi menaikkan root ~0.6 m per siklus",
    "rack_work": "berdiri di depan rack (~0.45 m di depan root), tangan bekerja bergantian lalu jongkok ke slot bawah",
}

LOOKS = {
    # nama: dict(warna & aksesori)
    "technician": dict(shirt="#24324a", pants="#1d2638", vest=True, helmet="#f2f0ea", bag=True, hair="short"),
    "net_engineer": dict(shirt="#7d9cc0", pants="#3c3a36", lanyard=True, glasses=True, hair="short", laptop=True),
    "customer_service": dict(shirt="#2b4f7d", pants="#1e1f24", headset=True, hair="bun", collar="#f2efe8", scarf="#c8442f"),
    "resident_man_v01": dict(shirt="#8a5a3a", pants="#2e3138", peci=True, hair="short", batik="#c9a35a"),
    "resident_man_v02": dict(shirt="#d8d2c4", pants="#3e4a5e", hair="short", skin="#a8744d"),
    "resident_woman_v01": dict(shirt="#7a5a8a", pants="#3a3340", hijab="#b98aa6", tunic=True, hair="none", skin="#c08b62"),
    "resident_woman_v02": dict(shirt="#d9a07a", pants="#5a4a3e", hair="long", tunic=True, skin="#b57e56"),
    "merchant": dict(shirt="#e0ddd2", pants="#4a4038", apron="#3f6f5a", towel="#e8e2d0", hair="short", skin="#a06e48"),
    # ---- batch 9 (P1/P2)
    "sysadmin": dict(shirt="#4a5560", pants="#2c2e33", lanyard=True, glasses=True, hair="short", skin="#a8744d", keys=True),
    "developer": dict(shirt="#55684a", pants="#3a4a63", hoodie=True, headphones=True, hair="short", skin="#c08b62", sleeves=True),
    "devops": dict(shirt="#2f3640", pants="#6a604e", cap="#3f6f5a", lanyard=True, laptop=True, hair="short", skin="#9e6a45"),
    "sre": dict(shirt="#3e6e6a", pants="#2c3038", hair="bun", glasses=True, headset=True, sleeves=True, skin="#c08b62"),
    "security": dict(shirt="#2a2d34", pants="#3a3a40", hijab="#59607a", tunic=True, glasses=True, lanyard=True, hair="none", skin="#b57e56"),
    "sales": dict(shirt="#e8e4da", pants="#2b3448", tie="#9c3b30", sleeves=True, hair="short", skin="#a06e48", badge="#9c3b30"),
    "manager": dict(shirt="#4a3a46", pants="#2b2e36", inner="#efede6", collar="#efede6", scarf="#c9a35a", hair="bun", skin="#b9825a"),
    "school_child": dict(shirt="#f0eee8", pants="#a3302c", shorts=True, tie="#a3302c", backpack="#3d5a80", hair="short",
                         skin="#b07a52", scale=0.74, head_scale=1.2, badge="#a3302c"),
    "courier": dict(shirt="#d77a33", pants="#2b2e36", cap="#2b2e36", backpack="#c76a28", backpack_big=True, sleeves=True,
                    hair="short", skin="#9e6a45"),
    "warehouse_worker": dict(shirt="#5a6470", pants="#33383f", vest="#d9b42e", helmet="#e3b52f", gloves=True, hair="short", skin="#a8744d"),
    "guard": dict(shirt="#e6e2d6", pants="#232b3a", cap="#232b3a", baton=True, badge="#c9a35a", epaulet="#232b3a", hair="short", skin="#a06e48"),
}


def _mats(look):
    g = lambda n, h, r=0.8: C.material(n, h, r)
    M = {
        "skin": g("M_skin_" + look.get("skin", "#b9825a").strip("#"), look.get("skin", "#b9825a"), 0.6),
        "hair": g("M_hair", "#1e1813", 0.7),
        "shirt": g("M_shirt_" + look["shirt"].strip("#"), look["shirt"], 0.8),
        "pants": g("M_pants_" + look["pants"].strip("#"), look["pants"], 0.85),
        "shoe": g("M_shoe", "#2a211b", 0.7),
        "belt": g("M_belt", "#1a1a1a", 0.6),
        "vest": g("M_vest_orange", "#e0682a", 0.7),
        "reflect": g("M_vest_reflective", "#d9dcd6", 0.3),
        "bag": g("M_toolbag", "#3b3229", 0.8),
        "dark": g("M_accessory_dark", "#202226", 0.5),
        "white": g("M_accessory_white", "#efede6", 0.5),
    }
    if isinstance(look.get("vest"), str):
        M["vest"] = g("M_vest_" + look["vest"].strip("#"), look["vest"], 0.7)
    for k in ("helmet", "hijab", "apron", "towel", "collar", "scarf", "batik", "cap", "tie", "inner", "backpack", "badge", "epaulet"):
        if look.get(k):
            M[k] = g("M_%s_%s" % (k, look[k].strip("#")), look[k], 0.6 if k != "helmet" else 0.35)
    return M


def _limb(mb, top, bot, r_top, r_bot, m, seg=8):
    BT.limb(mb, top, bot, r_top, r_bot, m, seg=seg)


def build_mesh(coll, look, name):
    M = _mats(look)
    mb = C.MB(name, tex_m=1.0)
    for s, sx in (("L", 1), ("R", -1)):
        x = 0.095 * sx
        mb.set_group("shin." + s)
        mb.box(x - 0.055, -0.15, 0, x + 0.055, 0.07, 0.085, M["shoe"], bottom=True)
        if look.get("shorts"):                                   # celana pendek + kaus kaki putih
            _limb(mb, (x, 0, 0.50), (x, 0, 0.16), 0.056, 0.05, M["skin"])
            _limb(mb, (x, 0, 0.165), (x, 0, 0.075), 0.052, 0.05, M["white"])
        else:
            _limb(mb, (x, 0, 0.50), (x, 0, 0.075), 0.068, 0.058, M["pants"])
        mb.set_group("thigh." + s)
        if look.get("shorts"):
            _limb(mb, (x, 0, 0.93), (x, 0, 0.66), 0.092, 0.084, M["pants"])
            _limb(mb, (x, 0, 0.665), (x, 0, 0.48), 0.07, 0.06, M["skin"])
        else:
            _limb(mb, (x, 0, 0.93), (x, 0, 0.48), 0.09, 0.073, M["pants"])
        xa = 0.222 * sx
        mb.set_group("upperarm." + s)
        _limb(mb, (xa, 0, 1.39), (xa, 0, 1.10), 0.052, 0.045, M["shirt"])
        mb.set_group("forearm." + s)
        long_sleeve = look.get("lanyard") or look.get("hijab") or look.get("collar") or look.get("sleeves")
        _limb(mb, (xa, 0, 1.115), (xa, 0, 0.86), 0.041, 0.035, M["shirt"] if long_sleeve else M["skin"])
        mb.box(xa - 0.03, -0.04, 0.76, xa + 0.03, 0.04, 0.87, M["dark"] if look.get("gloves") else M["skin"], bottom=True)
    mb.set_group("hips")
    mb.prism([(-0.17, -0.10), (0.17, -0.10), (0.17, 0.10), (-0.17, 0.10)], 0.86, 1.03, M["pants"], bottom=True)
    mb.prism([(-0.175, -0.105), (0.175, -0.105), (0.175, 0.105), (-0.175, 0.105)], 0.98, 1.03, M["belt"], top=False)
    if look.get("bag"):
        mb.box(0.18, -0.07, 0.80, 0.27, 0.09, 1.00, M["bag"], bottom=True)
    if look.get("tunic"):                                    # tunik melebar sampai paha atas
        mb.prism([(-0.2, -0.13), (0.2, -0.13), (0.2, 0.13), (-0.2, 0.13)], 0.74, 1.03, M["shirt"], bottom=True, top=False)
    if look.get("apron"):
        mb.box(-0.15, -0.135, 0.62, 0.15, -0.115, 1.03, M["apron"], sides="-y+x-x", bottom=True)
    if look.get("baton"):                                    # pentungan satpam di pinggang kiri
        _limb(mb, (0.19, -0.02, 1.0), (0.2, -0.05, 0.68), 0.016, 0.016, M["dark"], seg=6)
        mb.box(0.165, -0.06, 0.96, 0.215, 0.02, 1.02, M["dark"])
    if look.get("keys"):                                     # gantungan kunci/tag di sabuk
        mb.box(-0.16, -0.112, 0.9, -0.12, -0.106, 0.97, M["white"], sides="-y", top=False)
    mb.set_group("spine")
    torso = [(-0.16, -0.10), (0.16, -0.10), (0.16, 0.10), (-0.16, 0.10)]
    chest = [(-0.21, -0.12), (0.21, -0.12), (0.21, 0.12), (-0.21, 0.12)]
    shirt = M["shirt"]
    for i in range(4):
        (a0, b0), (a1, b1) = torso[i], torso[(i + 1) % 4]
        (c0, d0), (c1, d1) = chest[i], chest[(i + 1) % 4]
        mb.face([(a0, b0, 1.02), (a1, b1, 1.02), (c1, d1, 1.38), (c0, d0, 1.38)], shirt)
    mb.face([(x, y, 1.42) for x, y in [(-0.17, -0.09), (0.17, -0.09), (0.17, 0.09), (-0.17, 0.09)]], shirt)
    for i in range(4):
        (c0, d0), (c1, d1) = chest[i], chest[(i + 1) % 4]
        mb.face([(c0, d0, 1.38), (c1, d1, 1.38), (c1 * 0.8, d1 * 0.75, 1.42), (c0 * 0.8, d0 * 0.75, 1.42)], shirt)
    if look.get("inner"):                                    # kemeja dalam (blazer terbuka)
        mb.face([(-0.075, -0.123, 1.38), (0.075, -0.123, 1.38), (0.0, -0.123, 1.12)], M["inner"])
    if look.get("tie"):
        mb.face([(-0.022, -0.127, 1.37), (0.022, -0.127, 1.37), (0.03, -0.127, 1.16), (0.0, -0.127, 1.12), (-0.03, -0.127, 1.16)], M["tie"])
    if look.get("badge"):                                    # emblem/name tag di dada kiri
        mb.box(0.07, -0.124, 1.25, 0.14, -0.117, 1.3, M["badge"], sides="-y", top=False)
    if look.get("epaulet"):
        for sx in (1, -1):
            mb.box(sx * 0.12 - 0.035, -0.06, 1.395, sx * 0.12 + 0.035, 0.06, 1.425, M["epaulet"], bottom=False)
    if look.get("hoodie"):                                   # tudung di punggung + kantong depan
        mb.blob((0, 0.11, 1.40), 0.105, M["shirt"], subdiv=2, jitter=0.0, squash=0.6, seed=4)
        mb.box(-0.11, -0.124, 1.06, 0.11, -0.116, 1.16, M["shirt"], sides="-y", top=False)
        _limb(mb, (-0.04, -0.118, 1.41), (-0.045, -0.13, 1.28), 0.006, 0.006, M["white"], seg=4)
        _limb(mb, (0.04, -0.118, 1.41), (0.045, -0.13, 1.28), 0.006, 0.006, M["white"], seg=4)
    if look.get("backpack"):
        big = look.get("backpack_big")
        w, d, z0, z1 = (0.17, 0.30, 0.98, 1.44) if big else (0.15, 0.14, 1.0, 1.36)
        mb.box(-w, 0.115, z0, w, 0.115 + d, z1, M["backpack"], bottom=True)
        if big:
            mb.box(-w + 0.03, 0.115 + d, z0 + 0.1, w - 0.03, 0.115 + d + 0.006, z1 - 0.1, M["white"], sides="+y", top=False)
        for sx in (1, -1):
            mb.box(sx * 0.11 - 0.02, -0.126, 1.14, sx * 0.11 + 0.02, -0.12, 1.4, M["backpack"], sides="-y", top=False)
    if look.get("batik"):                                    # motif pita batik di dada
        for z in (1.12, 1.24):
            mb.box(-0.185, -0.115, z, 0.185, -0.108, z + 0.05, M["batik"], sides="-y", top=False)
    if look.get("vest"):
        vt = [(-0.165, -0.11), (0.165, -0.11), (0.165, 0.11), (-0.165, 0.11)]
        vc = [(-0.205, -0.13), (0.205, -0.13), (0.205, 0.13), (-0.205, 0.13)]
        t = lambda p, q, f: (p + (q - p) * f)
        for i in range(4):
            (a0, b0), (a1, b1) = vt[i], vt[(i + 1) % 4]
            (c0, d0), (c1, d1) = vc[i], vc[(i + 1) % 4]
            z0, z1 = 1.04, 1.36
            for fa, fb, m in ((0.0, 0.36, M["vest"]), (0.36, 0.46, M["reflect"]), (0.46, 0.70, M["vest"]),
                              (0.70, 0.80, M["reflect"]), (0.80, 1.0, M["vest"])):
                za, zb = z0 + (z1 - z0) * fa, z0 + (z1 - z0) * fb
                mb.face([(t(a0, c0, fa), t(b0, d0, fa), za), (t(a1, c1, fa), t(b1, d1, fa), za),
                         (t(a1, c1, fb), t(b1, d1, fb), zb), (t(a0, c0, fb), t(b0, d0, fb), zb)], m)
    if look.get("lanyard"):
        mb.box(-0.035, -0.127, 1.08, 0.035, -0.122, 1.17, M["white"], sides="-y", top=False)
        _limb(mb, (-0.09, -0.11, 1.4), (-0.02, -0.125, 1.17), 0.006, 0.006, M["dark"], seg=4)
        _limb(mb, (0.09, -0.11, 1.4), (0.02, -0.125, 1.17), 0.006, 0.006, M["dark"], seg=4)
    if look.get("collar"):
        mb.box(-0.08, -0.12, 1.32, 0.08, -0.105, 1.4, M["collar"], sides="-y", top=False)
    if look.get("scarf"):
        mb.box(-0.03, -0.128, 1.27, 0.03, -0.12, 1.38, M["scarf"], sides="-y", top=False)
    if look.get("towel"):
        mb.box(-0.2, -0.06, 1.38, -0.08, 0.1, 1.44, M["towel"])
        mb.box(-0.2, -0.13, 1.18, -0.12, -0.11, 1.4, M["towel"], sides="-y+x-x")
    if look.get("laptop"):
        mb.box(-0.27, -0.03, 0.95, -0.21, 0.2, 1.25, M["dark"], bottom=True)            # tas laptop di samping
        _limb(mb, (-0.24, 0.0, 1.25), (0.14, 0.0, 1.41), 0.008, 0.008, M["dark"], seg=4)
    mb.set_group("head")
    _limb(mb, (0, 0, 1.40), (0, 0, 1.47), 0.048, 0.046, M["skin"], seg=8)
    mb.blob((0, -0.005, 1.545), 0.098, M["skin"], subdiv=2, jitter=0.0, squash=1.12, seed=1)
    hair = look.get("hair", "short")
    if look.get("hijab"):
        mb.blob((0, 0.01, 1.555), 0.112, M["hijab"], subdiv=2, jitter=0.0, squash=1.1, seed=2)
        mb.cyl(0.13, 1.36, 1.47, M["hijab"], seg=10, r_top=0.09, top=False)           # kain menutup leher/bahu
        mb.box(-0.075, -0.115, 1.49, 0.075, -0.1, 1.6, M["skin"], sides="-y", top=False)   # wajah
    elif hair == "short":
        mb.blob((0, 0.025, 1.565), 0.092, M["hair"], subdiv=2, jitter=0.0, squash=1.05, seed=2)
    elif hair == "bun":
        mb.blob((0, 0.025, 1.565), 0.094, M["hair"], subdiv=2, jitter=0.0, squash=1.05, seed=2)
        mb.blob((0, 0.1, 1.6), 0.05, M["hair"], subdiv=1, jitter=0.0, seed=3)
    elif hair == "long":
        mb.blob((0, 0.025, 1.565), 0.097, M["hair"], subdiv=2, jitter=0.0, squash=1.08, seed=2)
        mb.box(-0.09, 0.0, 1.36, 0.09, 0.1, 1.56, M["hair"])
    if look.get("helmet"):
        mb.cyl(0.118, 1.60, 1.665, M["helmet"], seg=12, r_top=0.098, top=False)
        mb.blob((0, 0.01, 1.66), 0.10, M["helmet"], subdiv=2, jitter=0.0, squash=0.55, seed=3)
        mb.box(-0.09, -0.19, 1.595, 0.09, -0.08, 1.615, M["helmet"], bottom=True)
    if look.get("cap"):                                      # topi pet
        mb.cyl(0.101, 1.6, 1.655, M["cap"], seg=12, r_top=0.09, top=False)
        mb.blob((0, 0.01, 1.645), 0.094, M["cap"], subdiv=2, jitter=0.0, squash=0.5, seed=5)
        mb.box(-0.08, -0.2, 1.6, 0.08, -0.085, 1.615, M["cap"], bottom=True)
    if look.get("headphones"):
        _limb(mb, (-0.106, 0, 1.55), (0, 0.0, 1.668), 0.011, 0.011, M["dark"], seg=4)
        _limb(mb, (0, 0.0, 1.668), (0.106, 0, 1.55), 0.011, 0.011, M["dark"], seg=4)
        for sx in (1, -1):
            mb.box(sx * 0.098 - 0.022, -0.04, 1.5, sx * 0.098 + 0.022, 0.04, 1.585, M["dark"])
    if look.get("peci"):
        mb.cyl(0.096, 1.6, 1.68, M["dark"], seg=12, top=True, smooth=True)
    if look.get("glasses"):
        mb.box(-0.07, -0.108, 1.545, 0.07, -0.1, 1.57, M["dark"], sides="-y", top=False)
    if look.get("headset"):
        _limb(mb, (-0.1, 0, 1.55), (0, 0, 1.665), 0.008, 0.008, M["dark"], seg=4)
        _limb(mb, (0, 0, 1.665), (0.1, 0, 1.55), 0.008, 0.008, M["dark"], seg=4)
        mb.box(-0.112, -0.03, 1.51, -0.095, 0.03, 1.57, M["dark"])
        _limb(mb, (-0.105, -0.02, 1.52), (-0.04, -0.1, 1.49), 0.005, 0.005, M["dark"], seg=4)
    ob = mb.finish(coll)
    hs, sc = look.get("head_scale", 1.0), look.get("scale", 1.0)
    if hs != 1.0 or sc != 1.0:                               # proporsi anak: kepala lebih besar, lalu skala total
        gi = ob.vertex_groups["head"].index
        piv = Vector((0, 0, 1.42))
        for v in ob.data.vertices:
            co = v.co.copy()
            if any(g.group == gi and g.weight > 0.5 for g in v.groups):
                co = piv + (co - piv) * hs
            v.co = co * sc
        ob.data.update()
    return ob


def build_rig(coll, mesh_ob, name="dn_rig_human", scale=1.0):
    arm = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, arm)
    coll.objects.link(rig)
    vl = bpy.context.view_layer
    vl.update()
    vl.objects.active = rig
    with bpy.context.temp_override(active_object=rig, object=rig, selected_objects=[rig], selected_editable_objects=[rig]):
        bpy.ops.object.mode_set(mode="EDIT")
        eb = arm.edit_bones
        for n, (h, t, p) in BT.BONES.items():
            b = eb.new(n)
            b.head, b.tail = Vector(h) * scale, Vector(t) * scale
            b.roll = 0
        for n, (h, t, p) in BT.BONES.items():
            if p:
                eb[n].parent = eb[p]
                eb[n].use_connect = (Vector(eb[p].tail) - Vector(h)).length < 1e-4
        bpy.ops.object.mode_set(mode="OBJECT")
    mesh_ob.parent = rig
    mod = mesh_ob.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    return rig


def _reset(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)


def _keys(rig, track):
    """track: {bone: {frame: deg}} (+ 'bob': {frame: dz})."""
    for bone, kf in track.items():
        for f, v in kf.items():
            if bone == "bob":
                BT.key_bob(rig, f, v)
            else:
                BT.key_swing(rig, bone, f, v)


def _shift(d, off, n):
    out = {}
    for f, v in d.items():
        out[(f - 1 + off) % n + 1] = v
    if 1 in out:
        out[n + 1] = out[1]
    return out


def _walk_legs(n=24):
    thigh = {1: 24, 7: 2, 13: -22, 19: 4, 25: 24}
    shin = {1: -4, 4: -18, 7: -8, 13: -12, 16: -42, 19: -55, 22: -20, 25: -4}
    return {"thigh.L": thigh, "thigh.R": _shift(thigh, 12, n), "shin.L": shin, "shin.R": _shift(shin, 12, n),
            "bob": {1: -0.02, 7: 0.015, 13: -0.02, 19: 0.015, 25: -0.02}}


def _sit_legs(f_last):
    return {"thigh.L": {1: 88, f_last: 88}, "thigh.R": {1: 88, f_last: 88},
            "shin.L": {1: -86, f_last: -86}, "shin.R": {1: -86, f_last: -86}}


def make_clip(rig, clip, scale=1.0):
    rig.animation_data_create()
    act = bpy.data.actions.new(clip)
    act.use_fake_user = True
    _reset(rig)
    rig.animation_data.action = act
    n = CLIPS[clip]
    if clip == "idle":
        tr = {"spine": {1: 0, 25: 2.5, 49: 0}, "head": {1: 0, 25: -1.5, 49: 0},
              "upperarm.L": {1: 2, 25: -1, 49: 2}, "upperarm.R": {1: -2, 25: 1, 49: -2},
              "forearm.L": {1: 8, 25: 11, 49: 8}, "forearm.R": {1: 8, 25: 11, 49: 8}, "bob": {1: 0, 25: 0.006, 49: 0}}
    elif clip == "walk":
        arm = {1: -20, 7: 0, 13: 20, 19: 0, 25: -20}
        tr = _walk_legs()
        tr.update({"upperarm.L": arm, "upperarm.R": _shift(arm, 12, 24), "forearm.L": {1: 14, 25: 14},
                   "forearm.R": {1: 14, 25: 14}, "spine": {1: 4, 25: 4}})
    elif clip == "carry":
        tr = _walk_legs()
        tr.update({"upperarm.L": {1: 38, 13: 36, 25: 38}, "upperarm.R": {1: 38, 13: 36, 25: 38},
                   "forearm.L": {1: 58, 25: 58}, "forearm.R": {1: 58, 25: 58}, "spine": {1: -4, 25: -4}})
    elif clip == "install_fiber":
        tr = {"upperarm.L": {1: 155, 13: 165, 25: 150, 37: 162, 49: 155}, "upperarm.R": {1: 160, 13: 150, 25: 165, 37: 152, 49: 160},
              "forearm.L": {1: 35, 13: 20, 25: 40, 37: 25, 49: 35}, "forearm.R": {1: 25, 13: 40, 25: 20, 37: 38, 49: 25},
              "head": {1: -18, 25: -14, 49: -18}, "spine": {1: -5, 25: -3, 49: -5}, "bob": {1: 0, 25: 0.01, 49: 0}}
    elif clip == "repair_odp":
        tr = {"upperarm.L": {1: 62, 13: 70, 25: 60, 37: 68, 49: 62}, "upperarm.R": {1: 70, 13: 60, 25: 72, 37: 62, 49: 70},
              "forearm.L": {1: 70, 13: 55, 25: 72, 37: 58, 49: 70}, "forearm.R": {1: 55, 13: 72, 25: 52, 37: 70, 49: 55},
              "head": {1: 10, 25: 14, 49: 10}, "spine": {1: 6, 25: 8, 49: 6}}
    elif clip == "ride_motor":
        tr = {"thigh.L": {1: 72, 25: 72}, "thigh.R": {1: 72, 25: 72}, "shin.L": {1: -82, 25: -82}, "shin.R": {1: -82, 25: -82},
              "spine": {1: 20, 13: 21, 25: 20}, "head": {1: -14, 25: -14},
              "upperarm.L": {1: 28, 25: 28}, "upperarm.R": {1: 28, 25: 28}, "forearm.L": {1: 20, 25: 20}, "forearm.R": {1: 20, 25: 20},
              "bob": {1: 0.05, 13: 0.058, 25: 0.05}}
    elif clip == "run":
        thigh = {1: 48, 5: 8, 9: -30, 13: 14, 17: 48}
        shin = {1: -20, 3: -30, 5: -12, 9: -28, 11: -95, 13: -110, 15: -60, 17: -20}
        arm = {1: -42, 5: 0, 9: 42, 13: 0, 17: -42}
        tr = {"thigh.L": thigh, "thigh.R": _shift(thigh, 8, 16), "shin.L": shin, "shin.R": _shift(shin, 8, 16),
              "upperarm.L": arm, "upperarm.R": _shift(arm, 8, 16), "forearm.L": {1: 78, 17: 78}, "forearm.R": {1: 78, 17: 78},
              "spine": {1: 13, 17: 13}, "head": {1: -8, 17: -8}, "bob": {1: -0.04, 3: -0.05, 5: 0.03, 9: -0.04, 11: -0.05, 13: 0.03, 17: -0.04}}
    elif clip == "sit":
        tr = _sit_legs(49)
        tr.update({"spine": {1: -4, 25: -2, 49: -4}, "head": {1: 2, 25: 0, 49: 2},
                   "upperarm.L": {1: 22, 49: 22}, "upperarm.R": {1: 22, 49: 22},
                   "forearm.L": {1: 48, 25: 50, 49: 48}, "forearm.R": {1: 48, 25: 50, 49: 48},
                   "bob": {1: -0.40, 25: -0.395, 49: -0.40}})
    elif clip == "type":
        tr = _sit_legs(49)
        fl = {1: 56, 4: 50, 7: 57, 10: 51, 13: 56, 19: 52, 25: 57, 28: 50, 31: 56, 37: 51, 43: 56, 49: 56}
        tr.update({"spine": {1: 8, 25: 9, 49: 8}, "head": {1: 12, 25: 10, 49: 12},
                   "upperarm.L": {1: 34, 49: 34}, "upperarm.R": {1: 34, 49: 34},
                   "forearm.L": fl, "forearm.R": _shift(fl, 5, 48), "bob": {1: -0.40, 49: -0.40}})
    elif clip == "phone":
        tr = {"upperarm.R": {1: 60, 25: 62, 49: 60}, "forearm.R": {1: 135, 25: 132, 49: 135},
              "upperarm.L": {1: 4, 13: 10, 25: 2, 37: 12, 49: 4}, "forearm.L": {1: 14, 13: 30, 25: 12, 37: 34, 49: 14},
              "head": {1: 6, 13: 2, 25: 8, 37: 3, 49: 6}, "spine": {1: 1, 25: 3, 49: 1}, "bob": {1: 0, 25: 0.005, 49: 0}}
    elif clip == "climb":
        th = {1: 62, 9: 40, 17: 18, 25: 40, 33: 62}
        sh = {1: -95, 9: -60, 17: -22, 25: -60, 33: -95}
        ua = {1: 150, 9: 132, 17: 112, 25: 132, 33: 150}
        fa = {1: 20, 9: 40, 17: 62, 25: 40, 33: 20}
        tr = {"thigh.L": th, "thigh.R": _shift(th, 16, 32), "shin.L": sh, "shin.R": _shift(sh, 16, 32),
              "upperarm.L": _shift(ua, 16, 32), "upperarm.R": ua, "forearm.L": _shift(fa, 16, 32), "forearm.R": fa,
              "spine": {1: 6, 33: 6}, "head": {1: -12, 33: -12}, "bob": {1: 0, 9: 0.03, 17: 0, 25: 0.03, 33: 0}}
    elif clip == "rack_work":
        tr = {"upperarm.L": {1: 70, 7: 78, 13: 66, 19: 76, 25: 40, 31: 46, 37: 38, 43: 70, 49: 70},
              "upperarm.R": {1: 76, 7: 66, 13: 80, 19: 68, 25: 46, 31: 38, 37: 46, 43: 76, 49: 76},
              "forearm.L": {1: 52, 7: 38, 13: 56, 19: 40, 25: 30, 31: 22, 37: 32, 43: 52, 49: 52},
              "forearm.R": {1: 40, 7: 56, 13: 36, 19: 52, 25: 22, 31: 32, 37: 24, 43: 40, 49: 40},
              "spine": {1: 8, 22: 8, 26: 22, 40: 22, 44: 8, 49: 8}, "head": {1: -2, 22: -2, 26: 14, 40: 14, 44: -2, 49: -2},
              "thigh.L": {1: 0, 22: 0, 26: 34, 40: 34, 44: 0, 49: 0}, "thigh.R": {1: 0, 22: 0, 26: 34, 40: 34, 44: 0, 49: 0},
              "shin.L": {1: 0, 22: 0, 26: -68, 40: -68, 44: 0, 49: 0}, "shin.R": {1: 0, 22: 0, 26: -68, 40: -68, 44: 0, 49: 0},
              "bob": {1: 0, 22: 0, 26: -0.15, 40: -0.15, 44: 0, 49: 0}}
    if scale != 1.0 and "bob" in tr:
        tr["bob"] = {f: v * scale for f, v in tr["bob"].items()}
    _keys(rig, tr)
    act.frame_range = (1, n)
    try:
        act.use_cyclic = True
    except Exception:
        pass
    return act


def character(coll, look_name, clips=None, rig_name="dn_rig_human"):
    """Bangun karakter + rig + klip. Return dict utk dn_build (custom assemble)."""
    look = LOOKS[look_name]
    clips = clips or list(BASE_CLIPS)
    sc = look.get("scale", 1.0)

    def custom(name, coll_):
        import dn_export as X
        body = build_mesh(coll_, look, name + "_visual")
        rig = build_rig(coll_, body, rig_name, scale=sc)
        acts = [make_clip(rig, c, scale=sc) for c in clips]
        _reset(rig)
        # NLA: tiap klip satu track (diekspor sebagai animasi glTF terpisah)
        rig.animation_data.action = None
        for a in acts:
            tr = rig.animation_data.nla_tracks.new()
            tr.name = a.name
            tr.strips.new(a.name, 1, a)
            tr.mute = True
        col = C.make_collider(body, "tmp_collider", coll_, dims=(0.6 * sc, 0.45 * sc, 1.70 * sc))
        sk = {"hand_r": (-0.23, -0.02, 0.8), "hand_l": (0.23, -0.02, 0.8), "head_top": (0, 0, 1.7)}
        root = X.assemble(name, rig, col, {k: tuple(c * sc for c in v) for k, v in sk.items()})
        body.name = name + "_visual"
        body.data.name = name + "_visual"
        rig.name = name + "_rig"
        return root
    return custom, {a: {"frames": CLIPS[a], "fps": FPS, "duration_s": round(CLIPS[a] / FPS, 3), "loop": True,
                        "root_motion": False, "note": CLIP_NOTES[a]} for a in clips}
