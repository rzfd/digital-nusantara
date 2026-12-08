"""Aset transit layang & fasilitas umum (dibuat prosedural di sini, tanpa aset luar). Semua nama/merek fiktif.
Jalankan:  D:\\Blender\\blender.exe -b --python scripts\\fasum.py
Hasil: blend\\fasum.blend, satu koleksi per aset (<aset>_visual + <aset>_collider), pivot tengah-bawah, depan -Y.
Preview: renders\\transit_sheet.png, renders\\fasum_sheet.png

Transit (sepanjang X):
- mrt_viaduct_a / _b    segmen viaduk MRT 30 m, dek (permukaan) z = 12.0; _a dengan pilar di x = 0, _b tanpa pilar
- mrt_station_a         stasiun MRT layang 90 m x 24 m (concourse z 6, peron z 13.45), 4 tangga masuk
- mrt_train_a / _b      kereta MRT 20 m (a = kepala, hidung di +X; b = tengah). PIVOT = atas rel (pasang z = 12.42)
- monorail_beam_a / _b  segmen balok monorel 24 m, 2 balok y = +-2.4, puncak balok z = 13.0; _a dengan tiang-T
- monorail_station_a    stasiun monorel 48 m x 19 m (peron samping)
- monorail_train_a / _b kereta monorel 12 m mengangkangi balok (a = kepala). PIVOT = puncak balok (pasang z = 13.0)
Fasum:
  kantor_polisi_a, damkar_a, kantor_pos_a, puskesmas_a, kantor_kecamatan_a, masjid_raya_a, gereja_a, klenteng_a, pura_a,
  perpustakaan_a, sekolah_smp_a, tps_a, rusun_a, apartemen_a
Kendaraan (depan -Y): mobil_damkar_a, mobil_polisi_a"""
import sys, os, math, random
import bpy
from mathutils import Vector, Matrix

REPO = r"D:\Blender-DigitalNusantara\_repo_p0\assets-src\3d"
sys.path[:0] = [os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "lib")]
import common as C
import texreal as TR

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene

DECK_Z = 12.0                 # permukaan dek viaduk MRT
RAIL_Z = DECK_Z + 0.42        # atas rel MRT
TRK_Y = 2.1                   # sumbu jalur MRT (+-)
PLAT_Z = DECK_Z + 1.45        # lantai peron MRT
CON_Z = 6.0                   # lantai concourse
BEAM_TOP = 13.0               # puncak balok monorel
BEAM_Y = 2.4


def em(name, hexc, s):
    return C.material(name, hexc, 0.4, emission=(hexc, s))


M = {
    "wall": TR.pbr("M_fs_wall", TR.plaster("#efe6d2", seed=301), normal=0.1, relief=2),
    "wall_w": TR.pbr("M_fs_wall_white", TR.plaster("#f4f1ea", seed=302), normal=0.1, relief=2),
    "wall_o": TR.pbr("M_fs_wall_ochre", TR.plaster("#e2c48f", seed=303), normal=0.1, relief=2),
    "wall_m": TR.pbr("M_fs_wall_mint", TR.plaster("#bcd3c0", seed=304), normal=0.1, relief=2),
    "wall_p": TR.pbr("M_fs_wall_peach", TR.plaster("#ecc7a8", seed=305), normal=0.1, relief=2),
    "wall_r": TR.pbr("M_fs_wall_red", TR.plaster("#a63a30", seed=306), normal=0.1, relief=2),
    "conc": TR.pbr("M_fs_concrete", TR.concrete("#c7c2b8", 512, seed=307, stain=0.07, speck=0.05), normal=0.3, relief=3),
    "conc_dk": TR.pbr("M_fs_concrete_dark", TR.concrete("#9d978c", 512, seed=308, stain=0.12, speck=0.06), normal=0.3, relief=3),
    "paving": TR.pbr("M_fs_paving", TR.concrete("#c2ae92", 512, seed=309, stain=0.06, speck=0.15), normal=0.4, relief=4),
    "asph": TR.pbr("M_fs_asphalt", TR.asphalt(512, seed=310, clean=True), normal=0.3, relief=3),
    "grass": TR.pbr("M_fs_grass", TR.grass([0.44, 0.54, 0.22], 512, seed=311, lush=1.0, dry_amt=0.25), normal=0.4, relief=4),
    "tile_red": TR.pbr("M_fs_roof_tile", TR.roof_tiles("#b4553b", 512, seed=312, rows=10, cols=10), normal=0.4, relief=5),
    "tile_slate": TR.pbr("M_fs_roof_slate", TR.roof_tiles("#5d6c78", 512, seed=313, rows=10, cols=10, slate=True), normal=0.4, relief=5),
    "tile_green": TR.pbr("M_fs_roof_glazed_green", TR.roof_tiles("#4f7a5c", 512, seed=314, rows=12, cols=12, moss=0.0, clean=True), normal=0.4, relief=5),
    "tile_dkred": TR.pbr("M_fs_roof_dark_red", TR.roof_tiles("#8a3b2e", 512, seed=315, rows=10, cols=10), normal=0.4, relief=5),
    "wood": TR.pbr("M_fs_wood", TR.wood("#8a6a48", seed=316), normal=0.3, relief=3),
    "brick": C.material("M_fs_brick", "#b0603f", 0.85, image=C.tex_noise("T_fs_brick", "#b0603f", amount=0.1, seed=317, blur=1)),
    "stone": C.material("M_fs_stone", "#8f8b80", 0.85, image=C.tex_noise("T_fs_stone", "#8f8b80", amount=0.12, seed=318, blur=1)),
    "ijuk": C.material("M_fs_ijuk_thatch", "#2f2a24", 0.95, image=C.tex_noise("T_fs_ijuk", "#2f2a24", amount=0.15, seed=319, blur=1, streaks=0.6)),
    "glass": C.material("M_fs_glass", "#9fb6bf", 0.08, 0.1),
    "glass_dk": C.material("M_fs_glass_dark", "#34444f", 0.1, 0.2),
    "frame": C.material("M_fs_frame", "#ece8de", 0.5),
    "alu": C.material("M_fs_alu", "#b7bcc0", 0.35, 0.6),
    "steel": C.material("M_fs_steel", "#8d9296", 0.4, 0.7),
    "steel_dk": C.material("M_fs_steel_dark", "#4d5257", 0.45, 0.6),
    "roof_metal": TR.pbr("M_fs_roof_metal", TR.concrete("#d3d6d4", 512, seed=320, stain=0.04, speck=0.02), normal=0.2, relief=2),
    "navy": C.material("M_fs_navy", "#2c3e63", 0.5),
    "gold": C.material("M_fs_gold", "#d2ac4a", 0.35, 0.6),
    "red": C.material("M_fs_red", "#b8433a", 0.5),
    "red_dk": C.material("M_fs_red_dark", "#8f2f28", 0.5),
    "orange": C.material("M_fs_orange", "#d9772e", 0.5),
    "green": C.material("M_fs_green", "#2f7a5a", 0.5),
    "teal": C.material("M_fs_dome_teal", "#3f7d6e", 0.35, 0.2),
    "yellow": C.material("M_fs_yellow", "#e2b84a", 0.5),
    "white": C.material("M_fs_white", "#eeeae2", 0.55),
    "dark": C.material("M_fs_dark", "#26282b", 0.6),
    "grey": C.material("M_fs_grey", "#8b8f92", 0.6),
    "door": C.material("M_fs_door_wood", "#6b4a2e", 0.6),
    "shutter": C.material("M_fs_shutter", "#a9adb0", 0.5, 0.5),
    "txt_w": C.material("M_fs_text_white", "#f4f1e8", 0.5, emission=("#f4f1e8", 0.25)),
    "txt_k": C.material("M_fs_text_dark", "#1f2328", 0.5),
    "led": em("M_fs_led", "#fff1d0", 2.0),
    "lamp_r": em("M_fs_lamp_red", "#e0443a", 1.5),
    "lamp_b": em("M_fs_lamp_blue", "#3a7be0", 1.5),
    "lantern": em("M_fs_lantern_red", "#d8402e", 0.6),
    "train": C.material("M_fs_train_body", "#eceeed", 0.3, 0.1),
    "band1": C.material("M_fs_train_band_navy", "#29497a", 0.4),
    "band2": C.material("M_fs_train_band_sky", "#5a9cc4", 0.4),
    "band3": C.material("M_fs_mono_band_orange", "#d9772e", 0.4),
    "twin": C.material("M_fs_train_window", "#26333f", 0.12, 0.2),
    "troof": C.material("M_fs_train_roof", "#9fa5a8", 0.6, 0.3),
    "bogie": C.material("M_fs_bogie", "#3b3b3b", 0.7, 0.4),
    "rail": C.material("M_fs_rail", "#6e6a66", 0.35, 0.85),
    "track": C.material("M_fs_slab_track", "#8e8a83", 0.9),
    "tire": C.material("M_fs_tire", "#1d1d1d", 0.8),
    "rim": C.material("M_fs_rim", "#b9bcbf", 0.35, 0.7),
    "trash": TR.pbr("M_fs_trash_pile", TR.concrete("#7a6f5c", 512, seed=321, stain=0.4, speck=0.9), normal=0.8, relief=8),
    "bin_g": C.material("M_fs_bin_green", "#3f7a45", 0.6),
    "bin_y": C.material("M_fs_bin_yellow", "#d9a933", 0.6),
    "bin_b": C.material("M_fs_bin_blue", "#3a6f9a", 0.6),
    "leaf": C.material("M_fs_leaf", "#4f7f2f", 0.85, image=C.tex_noise("T_fs_leaf", "#4f7f2f", amount=0.14, seed=322, blur=1)),
    "pot": C.material("M_fs_pot", "#a8583a", 0.85),
}
LAUNDRY = [C.material("M_fs_cloth_%d" % i, h, 0.9) for i, h in enumerate(("#d9544a", "#e9c44f", "#5b8fc9", "#f2efe8", "#7fb26b", "#d987a8"))]
ASSETS = []


def new_asset(key, tex_m=4.0):
    col = bpy.data.collections.new(key)
    sc.collection.children.link(col)
    return col, C.MB(key + "_visual", tex_m=tex_m)


def done(key, col, mb, group):
    ob = mb.finish(col)
    ob.name = key + "_visual"
    cl = C.make_collider(ob, key + "_collider", col)
    cl.hide_render = True
    cl.hide_viewport = True
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    ASSETS.append((key, col, tris, group))
    return ob


# ------------------------------------------------------------------ helper
def T(x, y, z):
    return Matrix.Translation((x, y, z))


def RZ(d):
    return Matrix.Rotation(math.radians(d), 4, "Z")


def RY(d):
    return Matrix.Rotation(math.radians(d), 4, "Y")


RX90 = Matrix.Rotation(math.radians(90), 4, "X")


def S3(x, y, z):
    return Matrix.Diagonal((x, y, z, 1.0))


def txt(mb, text, size, m, Mx):
    me = C.text_mesh(text, size=size, extrude=0.02)
    mb.add_mesh(me, m, Mx)
    bpy.data.meshes.remove(me)


def sign(mb, cx, y, z, w, h, text, size, bg, fg, back=False, depth=0.15):
    """Papan nama menghadap -Y (back=True: menghadap +Y), y = muka dinding."""
    if back:
        mb.box(cx - w / 2, y, z, cx + w / 2, y + depth, z + h, bg, sides="-y+y+x-x")
        txt(mb, text, size, fg, T(cx, y + depth + 0.01, z + h / 2) @ RZ(180) @ RX90)
    else:
        mb.box(cx - w / 2, y - depth, z, cx + w / 2, y, z + h, bg, sides="-y+y+x-x")
        txt(mb, text, size, fg, T(cx, y - depth - 0.01, z + h / 2) @ RX90)


def beam(mb, p0, p1, w, m):
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    u = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
    a = d.cross(u).normalized() * w / 2
    b = d.cross(a).normalized() * w / 2
    c0 = [p0 + a + b, p0 - a + b, p0 - a - b, p0 + a - b]
    c1 = [p1 + a + b, p1 - a + b, p1 - a - b, p1 + a - b]
    for i in range(4):
        j = (i + 1) % 4
        mb.face([tuple(c0[i]), tuple(c0[j]), tuple(c1[j]), tuple(c1[i])], m)


def facade(side, x0, y0, x1, y1):
    """Matriks fasad: u sepanjang dinding (0 = tengah), -y = keluar, z naik. Kembalikan (F, panjang)."""
    w, d = x1 - x0, y1 - y0
    ang, t = {"front": (0, (0, -d / 2, 0)), "right": (90, (w / 2, 0, 0)),
              "back": (180, (0, d / 2, 0)), "left": (-90, (-w / 2, 0, 0))}[side]
    return T((x0 + x1) / 2 + t[0], (y0 + y1) / 2 + t[1], 0) @ RZ(ang), (w if side in ("front", "back") else d)


def windows(mb, x0, y0, x1, y1, z0, floors, fh, bay=3.0, ww=1.4, wh=1.5, sill=0.9, sides=("front", "right", "back", "left"),
            mg=None, mf=None, skip=None):
    mg, mf = mg or M["glass"], mf or M["frame"]
    for side in sides:
        F, L = facade(side, x0, y0, x1, y1)
        n = max(1, int(L / bay))
        for k in range(n):
            u = -L / 2 + (k + 0.5) * L / n
            if skip and skip(side, u):
                continue
            for f in range(floors):
                z = z0 + f * fh + sill
                mb.box(u - ww / 2 - 0.08, -0.06, z - 0.08, u + ww / 2 + 0.08, 0.0, z + wh + 0.08, mf, F, sides="-y+x-x")
                mb.box(u - ww / 2, -0.09, z, u + ww / 2, -0.06, z + wh, mg, F, sides="-y", top=False)


def door(mb, F, u, z0, w=1.0, h=2.2, m=None):
    mb.box(u - w / 2 - 0.1, -0.06, z0, u + w / 2 + 0.1, 0.0, z0 + h + 0.1, M["frame"], F, sides="-y+x-x")
    mb.box(u - w / 2, -0.09, z0, u + w / 2, -0.06, z0 + h, m or M["door"], F, sides="-y", top=False)


def flat_roof(mb, x0, y0, x1, y1, z, par=0.8, m_par=None):
    mb.box(x0 - 0.1, y0 - 0.1, z, x1 + 0.1, y1 + 0.1, z + 0.15, M["conc"], bottom=True)
    t = 0.2
    mp = m_par or M["wall_w"]
    for (a, b, c, d) in ((x0 - 0.1, y0 - 0.1, x1 + 0.1, y0 + t), (x0 - 0.1, y1 - t, x1 + 0.1, y1 + 0.1),
                         (x0 - 0.1, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1 + 0.1, y1 - t)):
        mb.box(a, b, z + 0.15, c, d, z + 0.15 + par, mp)


def hip_roof(mb, x0, y0, x1, y1, z0, z1, m, ridge=0.0, soffit=True):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    alongx = (x1 - x0) >= (y1 - y0)
    if alongx:
        a, b = (cx - ridge / 2, cy, z1), (cx + ridge / 2, cy, z1)
    else:
        a, b = (cx, cy - ridge / 2, z1), (cx, cy + ridge / 2, z1)
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    if ridge <= 0:
        for i in range(4):
            mb.face([p[i], p[(i + 1) % 4], a], m)
    elif alongx:
        mb.face([p[0], p[1], b, a], m); mb.face([p[1], p[2], b], m); mb.face([p[2], p[3], a, b], m); mb.face([p[3], p[0], a], m)
    else:
        mb.face([p[0], p[1], a], m); mb.face([p[1], p[2], b, a], m); mb.face([p[2], p[3], b], m); mb.face([p[3], p[0], a, b], m)
    if soffit:
        mb.face([p[0], p[3], p[2], p[1]], M["frame"])


def frustum(mb, x0, y0, x1, y1, ins, z0, z1, m):
    """Atap terpancung (tingkat bawah joglo / meru): tepi luar di z0, tepi dalam (masuk 'ins') di z1."""
    o = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    i_ = [(x0 + ins, y0 + ins, z1), (x1 - ins, y0 + ins, z1), (x1 - ins, y1 - ins, z1), (x0 + ins, y1 - ins, z1)]
    for k in range(4):
        j = (k + 1) % 4
        mb.face([o[k], o[j], i_[j], i_[k]], m)
    mb.face([o[0], o[3], o[2], o[1]], M["frame"])


def gable_roof(mb, x0, y0, x1, y1, z0, z1, m, mend):
    """Atap pelana, bubungan sepanjang X."""
    cy = (y0 + y1) / 2
    mb.face([(x0, y0, z0), (x1, y0, z0), (x1, cy, z1), (x0, cy, z1)], m)
    mb.face([(x1, y1, z0), (x0, y1, z0), (x0, cy, z1), (x1, cy, z1)], m)
    if mend:
        mb.face([(x0, y1, z0), (x0, y0, z0), (x0, cy, z1)], mend)
        mb.face([(x1, y0, z0), (x1, y1, z0), (x1, cy, z1)], mend)


def dome(mb, cx, cy, z0, r, h, m, seg=20, rings=7, onion=0.0):
    prev = None
    for i in range(rings + 1):
        t = i / rings
        a = t * math.pi / 2
        rad = r * (math.cos(a) + onion * math.sin(2 * a) * (1 - t))
        z = z0 + h * math.sin(a)
        ring_ = [(cx + rad * math.cos(2 * math.pi * k / seg), cy + rad * math.sin(2 * math.pi * k / seg), z) for k in range(seg)]
        if prev:
            for k in range(seg):
                j = (k + 1) % seg
                f = mb.face([prev[k], prev[j], ring_[j], ring_[k]], m)
                f.smooth = True
        prev = ring_


def extrude(mb, prof, axis, a0, a1, m, mlist=None, M_=None, caps=True):
    """Ekstrusi profil 2D. axis 'x': profil (y, z) diekstrusi sepanjang X; axis 'y': profil (x, z) sepanjang Y."""
    n = len(prof)
    P = (lambda a, p: (a, p[0], p[1])) if axis == "x" else (lambda a, p: (p[0], a, p[1]))
    for i in range(n):
        p, q = prof[i], prof[(i + 1) % n]
        mm = mlist[i] if mlist and mlist[i] is not None else m
        mb.face([P(a0, p), P(a0, q), P(a1, q), P(a1, p)], mm, M_)
    if caps:
        mb.face([P(a0, p) for p in reversed(prof)], m, M_)
        mb.face([P(a1, p) for p in prof], m, M_)


def trap_x(mb, x0, x1, hb, ht, z0, z1, m, cy=0.0):
    """Penampang trapesium (lebar-setengah hb di z0, ht di z1) diekstrusi sepanjang X (gelagar, kepala pilar)."""
    extrude(mb, [(cy - hb, z0), (cy + hb, z0), (cy + ht, z1), (cy - ht, z1)], "x", x0, x1, m)


def stairs_x(mb, xa, xb, y0, y1, z0, z1, m, n=None, side_m=None):
    """Tangga naik dari x = xa (z0) ke x = xb (z1)."""
    n = n or max(2, int(abs(z1 - z0) / 0.2))
    s = 1 if xb > xa else -1
    run = (xb - xa) / n
    for i in range(n):
        xs = xa + i * run
        zt = z0 + (i + 1) * (z1 - z0) / n
        lo, hi = sorted((xs, xs + run))
        mb.box(lo, y0, zt - (z1 - z0) / n, hi, y1, zt, m, sides=("-x" if s > 0 else "+x"))
    # pipi tangga (miring)
    for (ya, yb) in ((y0 - 0.15, y0), (y1, y1 + 0.15)):
        extrude(mb, [(xa, z0 - 0.4), (xb, z1 - 0.4), (xb, z1 + 1.0), (xa, z0 + 1.0)] if s > 0 else
                [(xb, z1 - 0.4), (xa, z0 - 0.4), (xa, z0 + 1.0), (xb, z1 + 1.0)], "y", ya, yb, side_m or M["conc"])


def wheel(mb, x, y, r, w, axis="x"):
    Mx = T(x, y, r) @ (RY(90) if axis == "x" else Matrix.Rotation(math.radians(90), 4, "X"))
    mb.cyl(r, -w / 2, w / 2, M["tire"], seg=14, M=Mx, top=True, bottom=True)
    mb.cyl(r * 0.6, w / 2, w / 2 + 0.01, M["rim"], seg=10, M=Mx, top=True)
    mb.cyl(r * 0.6, -w / 2 - 0.01, -w / 2, M["rim"], seg=10, M=Mx, top=False, bottom=True)


def flagpole(mb, x, y, h=9.0):
    mb.box(x - 0.6, y - 0.6, 0, x + 0.6, y + 0.6, 0.35, M["conc"])
    mb.cyl(0.06, 0.35, h, M["steel"], seg=8, M=T(x, y, 0))
    mb.box(x + 0.06, y - 0.01, h - 1.1, x + 1.6, y + 0.01, h - 0.6, M["red"], sides="-y+y+x")
    mb.box(x + 0.06, y - 0.01, h - 1.6, x + 1.6, y + 0.01, h - 1.1, M["white"], sides="-y+y+x", top=False)


def shrub(mb, x, y, s=1.0, seed=0):
    mb.blob((x, y, 0.55 * s), 0.75 * s, M["leaf"], subdiv=1, jitter=0.25, squash=0.8, seed=seed)


def tree(mb, x, y, s=1.0, seed=0):
    mb.cyl(0.18 * s, 0, 2.4 * s, M["wood"], seg=7, M=T(x, y, 0), r_top=0.12 * s)
    mb.blob((x, y, 3.4 * s), 1.8 * s, M["leaf"], subdiv=2, jitter=0.22, squash=0.85, seed=seed)


def plot(mb, x0, y0, x1, y1, m=None, z=0.08):
    mb.box(x0, y0, 0, x1, y1, z, m or M["paving"], bottom=False)


def low_fence(mb, x0, y0, x1, y1, gate=(None, 0.0), h=1.2):
    """Pagar rendah (dinding + teralis) keliling; gate=(x_tengah, lebar) di sisi depan (-Y)."""
    gx, gw = gate
    segs = [((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))]
    if gx is None:
        segs.append(((x0, y0), (x1, y0)))
    else:
        segs += [((x0, y0), (gx - gw / 2, y0)), ((gx + gw / 2, y0), (x1, y0))]
    for (a, b) in segs:
        xa, ya = a; xb, yb = b
        lo_x, hi_x = min(xa, xb) - 0.1, max(xa, xb) + 0.1
        lo_y, hi_y = min(ya, yb) - 0.1, max(ya, yb) + 0.1
        mb.box(lo_x, lo_y, 0, hi_x, hi_y, 0.5, M["wall_w"])
        mb.box(lo_x + 0.04, lo_y + 0.04, 0.5, hi_x - 0.04, hi_y - 0.04, h, M["steel_dk"], top=True)
    if gx is not None:
        for sx in (-1, 1):
            mb.box(gx + sx * gw / 2 - 0.25, y0 - 0.25, 0, gx + sx * gw / 2 + 0.25, y0 + 0.25, 1.6, M["wall_w"])


# ================================================================== TRANSIT: MRT layang
def ocs_pole(mb, x, s):
    """Tiang listrik aliran atas di tepi dek (s = -1/+1), lengan ke atas jalur."""
    y = s * 4.45
    mb.box(x - 0.12, y - 0.12, DECK_Z, x + 0.12, y + 0.12, DECK_Z + 6.6, M["galv"] if "galv" in M else M["steel"])
    beam(mb, (x, y, DECK_Z + 6.2), (x, s * (TRK_Y - 0.8), DECK_Z + 6.2), 0.12, M["steel"])
    beam(mb, (x, y, DECK_Z + 5.6), (x, s * (TRK_Y - 0.8), DECK_Z + 6.15), 0.08, M["steel"])


def mrt_deck(mb, x0, x1, poles=True, parapet=True):
    trap_x(mb, x0, x1, 3.0, 4.6, DECK_Z - 1.6, DECK_Z, M["conc"])                       # gelagar box
    if parapet:
        for s in (-1, 1):
            mb.box(x0, s * 4.6 - (0.25 if s > 0 else 0), DECK_Z, x1, s * 4.6 + (0.0 if s > 0 else 0.25), DECK_Z + 1.3,
                   M["conc"], sides="-y+y")
            lo, hi = sorted((s * 4.6, s * 4.35))
            mb.box(x0, lo, DECK_Z + 1.3, x1, hi, DECK_Z + 1.4, M["conc_dk"], sides="", top=True)
    for yc in (-TRK_Y, TRK_Y):
        mb.box(x0, yc - 1.3, DECK_Z, x1, yc + 1.3, DECK_Z + 0.25, M["track"], sides="-y+y")
        for yo in (-0.72, 0.72):
            mb.box(x0, yc + yo - 0.04, DECK_Z + 0.25, x1, yc + yo + 0.04, RAIL_Z, M["rail"], sides="-y+y")
        mb.box(x0, yc - 0.05, DECK_Z + 5.6, x1, yc + 0.05, DECK_Z + 5.66, M["steel_dk"], sides="-y+y", bottom=True)   # kawat
    mb.box(x0, -0.4, DECK_Z, x1, 0.4, DECK_Z + 0.35, M["conc_dk"], sides="-y+y")       # walkway tengah
    if poles:
        for x in (x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75):
            for s in (-1, 1):
                ocs_pole(mb, x, s)


def mrt_pier(mb, x=0.0):
    mb.box(x - 2.0, -2.0, 0, x + 2.0, 2.0, 0.3, M["conc_dk"])
    mb.cyl(1.15, 0.3, DECK_Z - 2.6, M["conc"], seg=16, M=T(x, 0, 0) @ S3(0.85, 1.0, 1.0), top=False)
    trap_x(mb, x - 1.2, x + 1.2, 1.2, 4.0, DECK_Z - 2.9, DECK_Z - 1.6, M["conc"])        # kepala pilar (hammerhead)
    mb.box(x - 1.2, -4.0, DECK_Z - 2.9, x + 1.2, 4.0, DECK_Z - 2.89, M["conc"], sides="", top=False, bottom=True)


for key, pier in (("mrt_viaduct_a", True), ("mrt_viaduct_b", False)):
    col, mb = new_asset(key)
    mrt_deck(mb, -15.0, 15.0)
    if pier:
        mrt_pier(mb, 0.0)
    done(key, col, mb, "transit")

# ---- stasiun MRT layang
col, mb = new_asset("mrt_station_a")
SL = 45.0
mrt_deck(mb, -SL, SL, poles=False, parapet=False)
for x in (-37.5, -22.5, -7.5, 7.5, 22.5, 37.5):                                          # kolom portal
    for s in (-1, 1):
        mb.box(x - 0.6, s * 9.0 - 0.6, 0, x + 0.6, s * 9.0 + 0.6, PLAT_Z - 0.35, M["conc"])
    mb.box(x - 0.7, -10.0, PLAT_Z - 1.4, x + 0.7, 10.0, PLAT_Z - 0.35, M["conc"])       # balok portal
for s in (-1, 1):                                                                        # peron samping
    lo, hi = sorted((s * 3.65, s * 10.6))
    mb.box(-SL, lo, PLAT_Z - 0.35, SL, hi, PLAT_Z, M["conc"], bottom=True)
    mb.box(-SL, lo, PLAT_Z, SL, hi, PLAT_Z + 0.01, M["paving"], sides="")
    yp = s * 3.75                                                                        # pintu peron (PSD)
    mb.box(-SL + 2, yp - 0.04, PLAT_Z, SL - 2, yp + 0.04, PLAT_Z + 2.1, M["glass"], top=True)
    for k in range(31):
        x = -SL + 2 + k * (2 * SL - 4) / 30
        mb.box(x - 0.08, yp - 0.1, PLAT_Z, x + 0.08, yp + 0.1, PLAT_Z + 2.3, M["alu"])
    yr = s * 10.5                                                                        # pagar kaca tepi peron
    mb.box(-SL, yr - 0.04, PLAT_Z, SL, yr + 0.04, PLAT_Z + 1.2, M["glass"])
    mb.box(-SL, yr - 0.07, PLAT_Z + 1.2, SL, yr + 0.07, PLAT_Z + 1.28, M["alu"])
    for x in (-37.5, -22.5, -7.5, 7.5, 22.5, 37.5):                                      # tiang atap
        mb.box(x - 0.18, s * 10.0 - 0.18, PLAT_Z, x + 0.18, s * 10.0 + 0.18, PLAT_Z + 5.8, M["steel"])
    for x in (-30, 0, 30):                                                               # bangku & papan info
        mb.box(x - 1.5, s * 8.6 - 0.3, PLAT_Z + 0.42, x + 1.5, s * 8.6 + 0.3, PLAT_Z + 0.48, M["wood"])
        mb.box(x + 4.0, s * 6.0 - 0.05, PLAT_Z + 2.4, x + 6.0, s * 6.0 + 0.05, PLAT_Z + 3.0, M["navy"])
# atap lengkung
NR = 12
for i in range(NR):
    for (ya, yb) in ((-11.5 + 23.0 * i / NR, -11.5 + 23.0 * (i + 1) / NR),):
        za = PLAT_Z + 5.8 + 3.0 * math.cos(math.pi * (ya / 23.0))
        zb = PLAT_Z + 5.8 + 3.0 * math.cos(math.pi * (yb / 23.0))
        f = mb.face([(-SL - 1, ya, za), (SL + 1, ya, za), (SL + 1, yb, zb), (-SL - 1, yb, zb)], M["roof_metal"])
        f.smooth = True
for x in (-SL - 1, SL + 1):                                                              # tepi lengkung (fascia)
    for i in range(NR):
        ya, yb = -11.5 + 23.0 * i / NR, -11.5 + 23.0 * (i + 1) / NR
        za = PLAT_Z + 5.8 + 3.0 * math.cos(math.pi * (ya / 23.0))
        zb = PLAT_Z + 5.8 + 3.0 * math.cos(math.pi * (yb / 23.0))
        mb.face([(x, ya, za - 0.6), (x, yb, zb - 0.6), (x, yb, zb), (x, ya, za)], M["alu"])
for k in range(9):                                                                       # skylight
    x = -36 + k * 9
    mb.box(x - 2.0, -1.5, PLAT_Z + 8.8, x + 2.0, 1.5, PLAT_Z + 8.95, M["glass"], bottom=True)
# concourse
CX = 30.0
mb.box(-CX, -11.0, CON_Z - 0.6, CX, 11.0, CON_Z, M["conc"], bottom=True)
mb.box(-CX, -11.0, CON_Z, CX, 11.0, PLAT_Z - 1.5, M["glass"], top=False)
for k in range(21):
    x = -CX + k * 3.0
    for s in (-1, 1):
        mb.box(x - 0.1, s * 11.0 - 0.1, CON_Z, x + 0.1, s * 11.0 + 0.1, PLAT_Z - 1.5, M["alu"])
for s in (-1, 1):
    lo, hi = sorted((s * 11.0, s * 11.25))
    mb.box(-CX, lo, PLAT_Z - 2.6, CX, hi, PLAT_Z - 1.4, M["wall_w"])
sign(mb, 0, -11.25, PLAT_Z - 2.5, 18.0, 1.0, "STASIUN MRT NUSA", 0.75, M["navy"], M["txt_w"])
sign(mb, 0, 11.25, PLAT_Z - 2.5, 18.0, 1.0, "STASIUN MRT NUSA", 0.75, M["navy"], M["txt_w"], back=True)
for sx in (-1, 1):                                                                       # tangga masuk (4)
    for sy in (-1, 1):
        ylo, yhi = sorted((sy * 7.6, sy * 10.6))
        xa, xb = sx * (CX + 13.0), sx * CX
        stairs_x(mb, xa, xb, ylo, yhi, 0.0, CON_Z, M["conc"])
        # kanopi
        mb.face([(xa, ylo - 0.3, 3.0), (xb, ylo - 0.3, CON_Z + 3.0), (xb, yhi + 0.3, CON_Z + 3.0), (xa, yhi + 0.3, 3.0)][::(1 if sx < 0 else -1)],
                M["roof_metal"])
        for t in (0.0, 0.5, 1.0):
            x = xa + (xb - xa) * t
            for yy in (ylo - 0.2, yhi + 0.2):
                mb.box(x - 0.08, yy - 0.08, t * CON_Z, x + 0.08, yy + 0.08, t * CON_Z + 3.0, M["steel"])
        mb.box(xa - sx * 1.6, ylo - 0.3, 0, xa, yhi + 0.3, 0.06, M["paving"], sides="")
        mb.box(xa - sx * 0.3, ylo - 0.5, 0, xa - sx * 0.1, ylo - 0.3, 2.6, M["navy"])  # totem M
        mb.box(xa - sx * 0.45, ylo - 0.55, 2.0, xa + sx * 0.05, ylo - 0.25, 2.6, M["navy"])
        txt(mb, "M", 0.45, M["txt_w"], T(xa - sx * 0.2, ylo - 0.56, 2.3) @ RX90)
mb.box(-4, -11.0, 0, 4, -7.0, CON_Z - 0.6, M["conc_dk"])                                 # inti lift/utilitas
mb.box(-4, 7.0, 0, 4, 11.0, CON_Z - 0.6, M["conc_dk"])
done("mrt_station_a", col, mb, "transit")


# ---- kereta MRT (sepanjang X, pivot = atas rel)
def mrt_car(key, head):
    col, mb = new_asset(key)
    a, b = -10.0, 10.0
    if head:
        prof = [(a, 0.95), (b - 0.8, 0.95), (b, 1.5), (b + 0.15, 2.5), (b - 0.45, 3.55), (b - 1.1, 3.9), (a, 3.9)]
        ml = [M["bogie"], M["band1"], M["band1"], M["twin"], M["train"], M["troof"], M["train"]]
    else:
        prof = [(a, 0.95), (b, 0.95), (b, 3.9), (a, 3.9)]
        ml = [M["bogie"], M["train"], M["troof"], M["train"]]
    extrude(mb, prof, "y", -1.45, 1.45, M["train"], mlist=ml)
    for s in (-1, 1):
        lo, hi = sorted((s * 1.45, s * 1.47))
        xe = b - 1.2 if head else b
        mb.box(a, lo, 1.35, xe, hi, 1.75, M["band1"], sides="-y+y", top=False)
        mb.box(a, lo, 1.8, xe, hi, 1.92, M["band2"], sides="-y+y", top=False)
        mb.box(a + 0.5, lo, 2.35, xe - 0.6, hi, 3.2, M["twin"], sides="-y+y", top=False)
        lo2, hi2 = sorted((s * 1.47, s * 1.49))
        for dx in (2.6, 7.6, 12.6, 17.4):
            mb.box(a + dx - 0.7, lo2, 1.05, a + dx + 0.7, hi2, 3.3, M["troof"], sides="-y+y", top=False)
            mb.box(a + dx - 0.55, lo2 - 0.005 * s, 2.3, a + dx + 0.55, hi2 + 0.005 * s, 3.15, M["twin"], sides="-y+y", top=False)
    if head:
        mb.box(b - 0.2, -1.0, 1.15, b + 0.02, -0.6, 1.35, M["led"], sides="+x")
        mb.box(b - 0.2, 0.6, 1.15, b + 0.02, 1.0, 1.35, M["led"], sides="+x")
    for xb in (a + 3.2, b - 3.2):
        mb.box(xb - 1.4, -1.2, 0.35, xb + 1.4, 1.2, 0.95, M["bogie"])
        for xw in (xb - 0.95, xb + 0.95):
            for sy in (-1, 1):
                mb.cyl(0.42, -0.06, 0.06, M["bogie"], seg=10, M=T(xw, sy * 0.72, 0.42) @ Matrix.Rotation(math.radians(90), 4, "X"))
    mb.box(a + 4, -0.6, 3.9, a + 7, 0.6, 4.15, M["troof"])                                # AC
    mb.box(b - 7, -0.6, 3.9, b - 4, 0.6, 4.15, M["troof"])
    if not head:
        mb.box(-0.2, -0.15, 3.9, 0.2, 0.15, 4.6, M["rail"])                              # pantograf
        mb.box(-1.4, -0.7, 4.6, 1.4, 0.7, 4.68, M["rail"])
    done(key, col, mb, "transit")


mrt_car("mrt_train_a", True)
mrt_car("mrt_train_b", False)


# ================================================================== TRANSIT: monorel
def mono_beams(mb, x0, x1):
    for s in (-1, 1):
        mb.box(x0, s * BEAM_Y - 0.42, BEAM_TOP - 1.6, x1, s * BEAM_Y + 0.42, BEAM_TOP, M["conc"], sides="-y+y", bottom=True)
        mb.box(x0, s * BEAM_Y - 0.45, BEAM_TOP - 0.25, x1, s * BEAM_Y + 0.45, BEAM_TOP - 0.15, M["steel_dk"], sides="-y+y", top=False)


def mono_pier(mb, x=0.0):
    mb.box(x - 1.6, -1.6, 0, x + 1.6, 1.6, 0.3, M["conc_dk"])
    mb.cyl(0.95, 0.3, BEAM_TOP - 2.8, M["conc"], seg=14, M=T(x, 0, 0), r_top=0.75, top=False)
    trap_x(mb, x - 0.9, x + 0.9, 0.8, BEAM_Y + 0.8, BEAM_TOP - 3.2, BEAM_TOP - 1.6, M["conc"])
    mb.box(x - 0.9, -BEAM_Y - 0.8, BEAM_TOP - 3.2, x + 0.9, BEAM_Y + 0.8, BEAM_TOP - 3.19, M["conc"], sides="", top=False, bottom=True)


for key, pier in (("monorail_beam_a", True), ("monorail_beam_b", False)):
    col, mb = new_asset(key)
    mono_beams(mb, -12.0, 12.0)
    if pier:
        mono_pier(mb, 0.0)
    done(key, col, mb, "transit")

col, mb = new_asset("monorail_station_a")
SL2 = 24.0
mono_beams(mb, -SL2, SL2)
PZ = BEAM_TOP + 0.4
for x in (-18.0, 0.0, 18.0):
    for s in (-1, 1):
        mb.box(x - 0.55, s * 6.5 - 0.55, 0, x + 0.55, s * 6.5 + 0.55, PZ - 0.4, M["conc"])
    mb.box(x - 0.6, -9.0, PZ - 1.3, x + 0.6, 9.0, PZ - 0.4, M["conc"])
    mb.box(x - 0.6, -3.2, BEAM_TOP - 3.2, x + 0.6, 3.2, BEAM_TOP - 1.6, M["conc"])
    mb.box(x - 0.4, -0.4, PZ - 1.3, x + 0.4, 0.4, BEAM_TOP - 1.6, M["conc"])
for s in (-1, 1):
    lo, hi = sorted((s * 4.0, s * 9.0))
    mb.box(-SL2, lo, PZ - 0.4, SL2, hi, PZ, M["conc"], bottom=True)
    mb.box(-SL2, lo, PZ, SL2, hi, PZ + 0.01, M["paving"], sides="")
    yr = s * 8.9
    mb.box(-SL2, yr - 0.04, PZ, SL2, yr + 0.04, PZ + 1.2, M["glass"])
    ye = s * 4.05
    mb.box(-SL2 + 1, ye - 0.03, PZ, SL2 - 1, ye + 0.03, PZ + 1.1, M["yellow"], top=True)
    for x in (-18.0, -6.0, 6.0, 18.0):
        mb.box(x - 0.15, s * 8.6 - 0.15, PZ, x + 0.15, s * 8.6 + 0.15, PZ + 4.6, M["steel"])
mb.box(-SL2 - 0.5, -9.6, PZ + 4.6, SL2 + 0.5, 9.6, PZ + 4.9, M["roof_metal"], bottom=True)   # atap datar
mb.box(-SL2 - 0.5, -9.65, PZ + 4.3, SL2 + 0.5, -9.6, PZ + 4.9, M["band3"], sides="-y")
mb.box(-SL2 - 0.5, 9.6, PZ + 4.3, SL2 + 0.5, 9.65, PZ + 4.9, M["band3"], sides="+y")
mb.box(-14.0, -9.0, CON_Z - 0.5, 14.0, 9.0, CON_Z, M["conc"], bottom=True)                    # concourse
mb.box(-14.0, -9.0, CON_Z, 14.0, 9.0, CON_Z + 3.6, M["glass"])
for k in range(15):
    x = -14.0 + k * 2.0
    for s in (-1, 1):
        mb.box(x - 0.08, s * 9.0 - 0.08, CON_Z, x + 0.08, s * 9.0 + 0.08, CON_Z + 3.6, M["alu"])
sign(mb, 0, -9.6, PZ + 4.95, 14.0, 1.1, "MONOREL NUSA", 0.8, M["band3"], M["txt_w"])
sign(mb, 0, 9.6, PZ + 4.95, 14.0, 1.1, "MONOREL NUSA", 0.8, M["band3"], M["txt_w"], back=True)
for sx in (-1, 1):
    ylo, yhi = (-8.8, -6.2) if sx < 0 else (6.2, 8.8)
    stairs_x(mb, sx * 26.0, sx * 14.0, ylo, yhi, 0.0, CON_Z, M["conc"])
    mb.face([(sx * 26.0, ylo - 0.3, 3.0), (sx * 14.0, ylo - 0.3, CON_Z + 3.0), (sx * 14.0, yhi + 0.3, CON_Z + 3.0), (sx * 26.0, yhi + 0.3, 3.0)][::(1 if sx < 0 else -1)],
            M["roof_metal"])
    mb.box(-sx * 14.0 - 0.0 - (3.0 if sx > 0 else 0), -1.5, CON_Z, -sx * 14.0 + (3.0 if sx < 0 else 0), 1.5, PZ, M["conc_dk"])   # inti tangga ke peron
done("monorail_station_a", col, mb, "transit")


def mono_car(key, head):
    col, mb = new_asset(key)
    a, b = -6.0, 6.0
    if head:
        prof = [(a, 0.25), (b - 1.0, 0.25), (b - 0.1, 0.6), (b + 0.3, 1.4), (b + 0.2, 2.3), (b - 0.4, 3.0), (b - 1.2, 3.3), (a, 3.3)]
        ml = [M["troof"], M["band3"], M["band3"], M["train"], M["twin"], M["train"], M["troof"], M["train"]]
    else:
        prof = [(a, 0.25), (b, 0.25), (b, 3.3), (a, 3.3)]
        ml = [M["troof"], M["train"], M["troof"], M["train"]]
    extrude(mb, prof, "y", -1.5, 1.5, M["train"], mlist=ml)
    for s in (-1, 1):
        lo, hi = sorted((s * 0.55, s * 1.5))
        mb.box(a + 0.6, lo, -1.15, (b - 1.0) if head else b - 0.6, hi, 0.25, M["train"])             # rok mengangkangi balok
        lo, hi = sorted((s * 1.5, s * 1.52))
        xe = b - 1.3 if head else b
        mb.box(a, lo, 0.65, xe, hi, 1.05, M["band3"], sides="-y+y", top=False)
        mb.box(a + 0.4, lo, 1.55, xe - 0.4, hi, 2.6, M["twin"], sides="-y+y", top=False)
        for dx in (3.0, 8.0):
            mb.box(a + dx - 0.6, lo - 0.005 * s, 0.4, a + dx + 0.6, hi + 0.005 * s, 2.75, M["troof"], sides="-y+y", top=False)
    mb.box(a + 2.0, -0.6, 3.3, a + 4.5, 0.6, 3.5, M["troof"])
    if head:
        mb.box(b + 0.1, -1.0, 0.9, b + 0.32, -0.6, 1.1, M["led"], sides="+x")
        mb.box(b + 0.1, 0.6, 0.9, b + 0.32, 1.0, 1.1, M["led"], sides="+x")
    done(key, col, mb, "transit")


mono_car("monorail_train_a", True)
mono_car("monorail_train_b", False)


# ================================================================== FASUM
# ---- kantor polisi (polsek)
col, mb = new_asset("kantor_polisi_a")
plot(mb, -13, -12, 13, 10)
mb.box(-12, -11.5, 0.08, 4, -4.5, 0.1, M["asph"], sides="")
x0, y0, x1, y1 = -9.0, -2.0, 9.0, 8.0
mb.box(x0, y0, 0.08, x1, y1, 7.2, M["wall_w"], top=False)
mb.box(x0 - 0.03, y0 - 0.03, 0.08, x1 + 0.03, y1 + 0.03, 0.9, M["navy"], top=False)
mb.box(x0 - 0.03, y0 - 0.03, 3.55, x1 + 0.03, y1 + 0.03, 3.75, M["navy"], top=False)
windows(mb, x0, y0, x1, y1, 0.08, 2, 3.6, bay=3.0, ww=1.5, wh=1.6, skip=lambda s, u: s == "front" and abs(u) < 3.5)
F, _ = facade("front", x0, y0, x1, y1)
door(mb, F, 0.0, 0.08, w=2.0, h=2.6, m=M["glass_dk"])
mb.box(-3.5, y0 - 3.5, 3.6, 3.5, y0, 3.85, M["wall_w"], bottom=True)                    # portico
for sx in (-3.1, -1.2, 1.2, 3.1):
    mb.cyl(0.22, 0.08, 3.6, M["wall_w"], seg=10, M=T(sx, y0 - 3.1, 0), top=False)
mb.box(-3.5, y0 - 3.5, 0.08, 3.5, y0, 0.3, M["conc"])
sign(mb, 0, y0 - 3.5, 3.9, 6.8, 0.9, "POLSEK NUSA", 0.6, M["navy"], M["gold"])
hip_roof(mb, x0 - 0.8, y0 - 0.8, x1 + 0.8, y1 + 0.8, 7.2, 10.2, M["tile_slate"], ridge=8.0)
flagpole(mb, 8.0, -9.0)
low_fence(mb, -13, -12, 13, 10, gate=(-4.0, 6.0))
for k in range(3):
    shrub(mb, 6.0 + k * 2.0, -4.0, 0.8, seed=k)
done("kantor_polisi_a", col, mb, "fasum")

# ---- pemadam kebakaran
col, mb = new_asset("damkar_a")
plot(mb, -14, -13, 14, 10, M["conc"])
x0, y0, x1, y1 = -10.0, -3.0, 10.0, 8.0
mb.box(x0, y0, 0.08, x1, y1, 6.4, M["wall_w"], top=False)
mb.box(x0 - 0.03, y0 - 0.03, 5.6, x1 + 0.03, y1 + 0.03, 6.4, M["red"], top=False)
F, _ = facade("front", x0, y0, x1, y1)
for u in (-6.2, 0.0, 6.2):
    mb.box(u - 2.3, -0.08, 0.08, u + 2.3, 0.0, 4.9, M["wall_w"], F, sides="-y+x-x")
    mb.box(u - 2.0, -0.12, 0.08, u + 2.0, -0.08, 4.6, M["red_dk"], F, sides="-y", top=False)
    for k in range(9):
        z = 0.4 + k * 0.48
        mb.box(u - 2.0, -0.14, z, u + 2.0, -0.12, z + 0.05, M["red"], F, sides="-y", top=False)
flat_roof(mb, x0, y0, x1, y1, 6.4, par=0.9, m_par=M["red"])
windows(mb, x0, y0, x1, y1, 0.08, 2, 3.2, bay=3.2, ww=1.2, wh=1.3, sides=("right", "back", "left"))
sign(mb, 0, y0, 5.65, 12.0, 0.7, "PEMADAM KEBAKARAN", 0.5, M["red"], M["txt_w"], depth=0.05)
tx, ty = -12.0, 4.0                                                                      # menara selang
mb.box(tx - 1.6, ty - 1.6, 0.08, tx + 1.6, ty + 1.6, 15.0, M["wall_w"])
mb.box(tx - 1.65, ty - 1.65, 12.5, tx + 1.65, ty + 1.65, 13.3, M["red"])
mb.box(tx - 2.0, ty - 2.0, 15.0, tx + 2.0, ty + 2.0, 15.3, M["conc"], bottom=True)
for zz in (4.0, 8.0):
    mb.box(tx - 0.5, ty - 1.65, zz, tx + 0.5, ty - 1.6, zz + 1.2, M["glass"], sides="-y")
mb.box(tx - 1.7, ty - 1.7, 15.3, tx + 1.7, ty + 1.7, 16.1, M["steel_dk"], top=False)
mb.cyl(0.35, 15.3, 16.6, M["lamp_r"], seg=8, M=T(tx + 1.0, ty + 1.0, 0))               # sirene
for u in (-6.2, 0.0, 6.2):                                                               # garis apron
    mb.box(u - 2.2, -12.5, 0.08, u - 2.05, y0, 0.09, M["yellow"], sides="")
    mb.box(u + 2.05, -12.5, 0.08, u + 2.2, y0, 0.09, M["yellow"], sides="")
done("damkar_a", col, mb, "fasum")

# ---- kantor pos
col, mb = new_asset("kantor_pos_a")
plot(mb, -10, -10, 10, 8)
x0, y0, x1, y1 = -8.0, -4.0, 8.0, 6.0
mb.box(x0, y0, 0.08, x1, y1, 4.6, M["wall"], top=False)
mb.box(x0 - 0.03, y0 - 0.03, 3.8, x1 + 0.03, y1 + 0.03, 4.6, M["orange"], top=False)
windows(mb, x0, y0, x1, y1, 0.08, 1, 4.0, bay=2.8, ww=1.6, wh=1.8, skip=lambda s, u: s == "front" and abs(u) < 2.0)
F, _ = facade("front", x0, y0, x1, y1)
door(mb, F, 0.0, 0.08, w=1.8, h=2.5, m=M["glass_dk"])
mb.box(-3.0, y0 - 2.5, 3.0, 3.0, y0, 3.2, M["orange"], bottom=True)
sign(mb, 0, y0, 3.85, 6.0, 0.7, "KANTOR POS", 0.55, M["orange"], M["txt_w"], depth=0.05)
hip_roof(mb, x0 - 0.8, y0 - 0.8, x1 + 0.8, y1 + 0.8, 4.6, 7.4, M["tile_red"], ridge=6.0)
mb.cyl(0.35, 0.08, 1.3, M["orange"], seg=12, M=T(-5.0, -8.0, 0))                        # bis surat
dome(mb, -5.0, -8.0, 1.3, 0.35, 0.25, M["orange"], seg=12, rings=3)
for k in range(2):
    shrub(mb, 5.5 + k * 1.8, -7.5, 0.7, seed=10 + k)
done("kantor_pos_a", col, mb, "fasum")

# ---- puskesmas
col, mb = new_asset("puskesmas_a")
plot(mb, -16, -12, 16, 12)
mb.box(-15, -11.5, 0.08, -2, -6.0, 0.1, M["asph"], sides="")
x0, y0, x1, y1 = -13.0, -3.0, 13.0, 6.0
mb.box(x0, y0, 0.08, x1, y1, 4.0, M["wall_w"], top=False)
mb.box(x0 - 0.03, y0 - 0.03, 0.08, x1 + 0.03, y1 + 0.03, 0.8, M["green"], top=False)
windows(mb, x0, y0, x1, y1, 0.08, 1, 4.0, bay=2.6, ww=1.3, wh=1.5, skip=lambda s, u: s == "front" and abs(u) < 2.5)
hip_roof(mb, x0 - 0.9, y0 - 0.9, x1 + 0.9, y1 + 0.9, 4.0, 6.8, M["tile_red"], ridge=18.0)
wx0, wy0, wx1, wy1 = 4.0, 6.0, 13.0, 11.0                                               # sayap belakang (rawat inap)
mb.box(wx0, wy0, 0.08, wx1, wy1, 4.0, M["wall_w"], top=False)
windows(mb, wx0, wy0, wx1, wy1, 0.08, 1, 4.0, bay=2.6, ww=1.3, wh=1.5, sides=("right", "back", "left"))
hip_roof(mb, wx0 - 0.8, wy0, wx1 + 0.8, wy1 + 0.8, 4.0, 6.0, M["tile_red"], ridge=5.0)
F, _ = facade("front", x0, y0, x1, y1)
door(mb, F, 0.0, 0.08, w=2.2, h=2.5, m=M["glass_dk"])
mb.box(-4.0, y0 - 4.0, 3.2, 4.0, y0, 3.45, M["wall_w"], bottom=True)                   # kanopi drop-off
for sx in (-3.6, 3.6):
    mb.box(sx - 0.15, y0 - 3.8, 0.08, sx + 0.15, y0 - 3.5, 3.2, M["wall_w"])
sign(mb, 0, y0 - 4.0, 3.5, 7.6, 0.85, "PUSKESMAS NUSA", 0.55, M["green"], M["txt_w"])
mb.box(-0.7, y0 - 4.05, 4.45, 0.7, y0 - 3.95, 4.65, M["green"])                         # tanda plus
mb.box(-0.1, y0 - 4.05, 3.85, 0.1, y0 - 3.95, 5.25, M["green"])
for k in range(4):
    tree(mb, -14.0 + k * 0.1, 8.0 - k * 4.5, 0.8, seed=20 + k) if k % 2 == 0 else shrub(mb, 9.0 + k, -9.0, 0.8, seed=20 + k)
low_fence(mb, -16, -12, 16, 12, gate=(-8.5, 7.0))
done("puskesmas_a", col, mb, "fasum")

# ---- kantor kecamatan (pendopo joglo + kantor)
col, mb = new_asset("kantor_kecamatan_a")
plot(mb, -18, -18, 18, 14)
mb.box(-17.5, -17.5, 0.08, 17.5, -14.0, 0.1, M["asph"], sides="")
mb.box(-8, -13, 0.08, 8, 0, 0.1, M["grass"], sides="")
px0, py0, px1, py1 = -7.0, -11.0, 7.0, -1.0                                              # pendopo
mb.box(px0, py0, 0.08, px1, py1, 0.7, M["stone"])
for x in (-6.2, -2.1, 2.1, 6.2):
    for y in (-10.2, -6.0, -1.8):
        mb.box(x - 0.18, y - 0.18, 0.7, x + 0.18, y + 0.18, 3.6, M["wood"])
for x in (-1.6, 1.6):                                                                    # soko guru
    for y in (-7.6, -4.4):
        mb.box(x - 0.25, y - 0.25, 0.7, x + 0.25, y + 0.25, 5.8, M["wood"])
frustum(mb, px0 - 1.6, py0 - 1.6, px1 + 1.6, py1 + 1.6, 3.6, 3.6, 5.6, M["tile_dkred"])
hip_roof(mb, -3.8, -9.8, 3.8, -2.2, 5.6, 9.6, M["tile_dkred"], ridge=1.6, soffit=False)
x0, y0, x1, y1 = -15.0, 1.0, 15.0, 11.0                                                   # kantor 2 lantai
mb.box(x0, y0, 0.08, x1, y1, 7.4, M["wall"], top=False)
mb.box(x0 - 0.03, y0 - 0.03, 0.08, x1 + 0.03, y1 + 0.03, 0.7, M["stone"], top=False)
windows(mb, x0, y0, x1, y1, 0.08, 2, 3.6, bay=3.0, ww=1.4, wh=1.7, skip=lambda s, u: s == "front" and abs(u) < 2.0)
F, _ = facade("front", x0, y0, x1, y1)
door(mb, F, 0.0, 0.08, w=2.0, h=2.6)
hip_roof(mb, x0 - 0.9, y0 - 0.9, x1 + 0.9, y1 + 0.9, 7.4, 10.6, M["tile_red"], ridge=20.0)
sign(mb, 0, y0, 4.0, 12.0, 0.9, "KANTOR KECAMATAN NUSA", 0.5, M["wood"], M["txt_w"], depth=0.08)
flagpole(mb, -12.0, -12.0, h=11.0)
mb.box(9.0, -16.5, 0.08, 15.0, -15.5, 1.4, M["stone"])                                   # prasasti nama depan
txt(mb, "KECAMATAN NUSA", 0.45, M["gold"], T(12.0, -16.52, 0.75) @ RX90)
for k in range(5):
    tree(mb, -16.0, -10.0 + k * 5.0, 0.9, seed=30 + k)
done("kantor_kecamatan_a", col, mb, "fasum")

# ---- masjid raya
col, mb = new_asset("masjid_raya_a")
plot(mb, -26, -28, 26, 24, M["paving"])
x0, y0, x1, y1 = -15.0, -9.0, 15.0, 19.0
mb.box(x0 - 1.0, y0 - 1.0, 0.08, x1 + 1.0, y1 + 1.0, 1.0, M["stone"])                     # podium
mb.box(x0, y0, 1.0, x1, y1, 11.0, M["wall_w"], top=False)
for side in ("front", "right", "back", "left"):                                          # jendela lengkung tinggi
    F, L = facade(side, x0, y0, x1, y1)
    n = 7
    for k in range(n):
        u = -L / 2 + (k + 0.5) * L / n
        if side == "front" and abs(u) < 3:
            continue
        mb.box(u - 1.0, -0.06, 2.4, u + 1.0, 0.0, 8.4, M["frame"], F, sides="-y+x-x")
        mb.box(u - 0.8, -0.09, 2.6, u + 0.8, -0.06, 7.6, M["glass"], F, sides="-y", top=False)
        mb.cyl(0.8, -0.09, -0.06, M["glass"], seg=12, M=F @ T(u, 0, 7.6) @ RX90, top=False, bottom=True)
mb.box(x0 - 0.3, y0 - 0.3, 10.4, x1 + 0.3, y1 + 0.3, 11.4, M["gold"], top=False)
flat_roof(mb, x0, y0, x1, y1, 11.4, par=0.6, m_par=M["wall_w"])
cx, cy = 0.0, 5.0
mb.cyl(8.0, 11.5, 14.5, M["wall_w"], seg=24, M=T(cx, cy, 0), top=False)                  # drum
for k in range(16):
    a = 2 * math.pi * (k + 0.5) / 16
    mb.box(-0.4, -0.05, 12.2, 0.4, 0.05, 13.9, M["glass"], T(cx + 8.02 * math.cos(a), cy + 8.02 * math.sin(a), 0) @ RZ(math.degrees(a) + 90))
mb.cyl(8.3, 14.5, 14.9, M["gold"], seg=24, M=T(cx, cy, 0), top=False)
dome(mb, cx, cy, 14.9, 8.3, 8.0, M["teal"], seg=24, rings=8, onion=0.12)
mb.cyl(0.25, 22.8, 25.0, M["gold"], seg=8, M=T(cx, cy, 0), r_top=0.05)
for (dx, dy) in ((-11.5, -5.5), (11.5, -5.5), (-11.5, 15.5), (11.5, 15.5)):              # kubah kecil
    mb.cyl(2.4, 11.5, 13.0, M["wall_w"], seg=14, M=T(dx, dy, 0), top=False)
    dome(mb, dx, dy, 13.0, 2.6, 2.6, M["teal"], seg=14, rings=5, onion=0.12)
    mb.cyl(0.1, 15.5, 16.6, M["gold"], seg=6, M=T(dx, dy, 0), r_top=0.02)
sx0, sy0, sx1, sy1 = -15.0, -17.0, 15.0, -9.0                                            # serambi
mb.box(sx0 - 0.5, sy0 - 0.5, 0.08, sx1 + 0.5, sy1, 1.0, M["stone"])
for k in range(8):
    x = sx0 + 0.6 + k * (sx1 - sx0 - 1.2) / 7
    mb.cyl(0.35, 1.0, 6.4, M["wall_w"], seg=10, M=T(x, sy0 + 0.6, 0), top=False)
mb.box(sx0, sy0, 6.4, sx1, sy1, 7.2, M["wall_w"], bottom=True)
mb.box(sx0 - 0.05, sy0 - 0.05, 6.4, sx1 + 0.05, sy1, 6.7, M["gold"], top=False, sides="-y+x-x")
for k in range(6):                                                                       # lengkung serambi
    x = sx0 + 0.6 + (k + 0.5) * (sx1 - sx0 - 1.2) / 7
    mb.box(x - 1.5, sy0 + 0.3, 5.6, x + 1.5, sy0 + 0.9, 6.4, M["wall_w"], sides="-y", top=False, bottom=True)
sign(mb, 0, sy0, 7.3, 14.0, 1.0, "MASJID RAYA NUSA", 0.7, M["teal"], M["gold"])
F, _ = facade("front", x0, y0, x1, y1)
door(mb, F, 0.0, 1.0, w=3.2, h=4.0)
mx, my = 21.0, -20.0                                                                     # menara
mb.box(mx - 2.0, my - 2.0, 0.08, mx + 2.0, my + 2.0, 1.2, M["stone"])
mb.cyl(1.5, 1.2, 34.0, M["wall_w"], seg=12, M=T(mx, my, 0), r_top=1.2, top=False)
for zz in (14.0, 26.0):
    mb.cyl(2.2, zz, zz + 0.4, M["gold"], seg=12, M=T(mx, my, 0), bottom=True)
    mb.cyl(2.2, zz + 0.4, zz + 1.4, M["steel_dk"], seg=12, M=T(mx, my, 0), top=False)
mb.cyl(1.5, 34.0, 36.0, M["wall_w"], seg=12, M=T(mx, my, 0), top=False)
dome(mb, mx, my, 36.0, 1.7, 2.6, M["teal"], seg=12, rings=5, onion=0.2)
mb.cyl(0.08, 38.5, 40.0, M["gold"], seg=6, M=T(mx, my, 0), r_top=0.02)
for k in range(6):                                                                       # tempat wudhu & taman
    shrub(mb, -23.0, -24.0 + k * 8.0, 1.0, seed=40 + k)
mb.box(-24.0, 0, 0.08, -18.5, 12, 3.0, M["wall_w"], top=False)
hip_roof(mb, -24.6, -0.6, -17.9, 12.6, 3.0, 4.6, M["tile_green"], ridge=8.0)
done("masjid_raya_a", col, mb, "fasum")

# ---- gereja
col, mb = new_asset("gereja_a")
plot(mb, -12, -20, 12, 18, M["paving"])
x0, y0, x1, y1 = -7.0, -10.0, 7.0, 16.0
mb.box(x0, y0, 0.08, x1, y1, 8.5, M["wall_w"], top=False)
mb.box(x0 - 0.03, y0 - 0.03, 0.08, x1 + 0.03, y1 + 0.03, 0.9, M["stone"], top=False)
for side in ("right", "left"):
    F, L = facade(side, x0, y0, x1, y1)
    for k in range(6):
        u = -L / 2 + (k + 0.5) * L / 6
        mb.box(u - 0.7, -0.06, 2.2, u + 0.7, 0.0, 7.0, M["frame"], F, sides="-y+x-x")
        mb.box(u - 0.55, -0.09, 2.35, u + 0.55, -0.06, 6.85, M["glass_dk"], F, sides="-y", top=False)
        mb.box(-0.5 + u, -0.4, 0.08, 0.5 + u, 0.0, 6.0, M["wall_w"], F) if k % 2 else None
# atap pelana (bubungan sepanjang Y): rotasi gable
Rg = T(0, (y0 + y1) / 2, 0) @ RZ(90)
for (a, b) in (((-(y1 - y0) / 2 - 0.6, -x1 - 1.0), ((y1 - y0) / 2 + 0.6, x1 + 1.0)),):
    pass
gy0, gy1 = y0 - 0.6, y1 + 0.6
mb.face([(x0 - 1.0, gy1, 8.5), (x0 - 1.0, gy0, 8.5), (0, gy0, 14.0), (0, gy1, 14.0)], M["tile_dkred"])
mb.face([(x1 + 1.0, gy0, 8.5), (x1 + 1.0, gy1, 8.5), (0, gy1, 14.0), (0, gy0, 14.0)], M["tile_dkred"])
mb.face([(x0, y1, 8.5), (x1, y1, 8.5), (0, y1, 13.6)], M["wall_w"])
mb.face([(x1, y0, 8.5), (x0, y0, 8.5), (0, y0, 13.6)], M["wall_w"])
mb.cyl(1.6, -0.08, -0.04, M["glass_dk"], seg=16, M=T(0, y0, 10.6) @ RX90, top=False, bottom=True)   # jendela bundar
tx0, ty0 = -3.0, y0 - 6.0                                                                # menara lonceng
mb.box(tx0, ty0, 0.08, tx0 + 6.0, y0, 17.0, M["wall_w"])
mb.box(tx0 - 0.05, ty0 - 0.05, 0.08, tx0 + 6.05, y0, 1.0, M["stone"], top=False, sides="-y+x-x")
F, _ = facade("front", tx0, ty0, tx0 + 6.0, y0)
door(mb, F, 0.0, 0.08, w=2.2, h=3.6)
mb.cyl(1.1, -0.04, 0.0, M["door"], seg=12, M=F @ T(0, 0, 3.6) @ RX90, top=False, bottom=True)
for side in ("front", "right", "left", "back"):
    F, _ = facade(side, tx0, ty0, tx0 + 6.0, y0)
    mb.box(-1.0, -0.06, 13.0, 1.0, 0.0, 16.0, M["dark"], F, sides="-y")
    mb.box(-0.6, -0.08, 8.0, 0.6, -0.02, 10.0, M["glass_dk"], F, sides="-y") if side != "back" else None
hip_roof(mb, tx0 - 0.3, ty0 - 0.3, tx0 + 6.3, y0 + 0.3, 17.0, 25.0, M["tile_slate"], soffit=True)
cxx, cyy = tx0 + 3.0, (ty0 + y0) / 2
mb.box(cxx - 0.1, cyy - 0.1, 25.0, cxx + 0.1, cyy + 0.1, 27.6, M["gold"])
mb.box(cxx - 0.7, cyy - 0.1, 26.5, cxx + 0.7, cyy + 0.1, 26.7, M["gold"])
mb.box(-0.08, y0 - 0.1, 13.4, 0.08, y0 + 0.1, 15.2, M["white"]) if False else None
mb.box(-0.12, y1 - 0.1, 13.6, 0.12, y1 + 0.1, 15.6, M["white"])                         # salib belakang
mb.box(-0.7, y1 - 0.1, 14.6, 0.7, y1 + 0.1, 14.85, M["white"])
txt(mb, "GEREJA NUSA KASIH", 0.55, M["gold"], T(cxx, ty0 - 0.02, 4.6) @ RX90)
for k in range(4):
    tree(mb, -10.0, -14.0 + k * 9.0, 0.85, seed=50 + k)
    tree(mb, 10.0, -14.0 + k * 9.0, 0.85, seed=60 + k)
done("gereja_a", col, mb, "fasum")

# ---- klenteng
col, mb = new_asset("klenteng_a")
plot(mb, -13, -14, 13, 12, M["paving"])
x0, y0, x1, y1 = -8.0, -1.0, 8.0, 9.0
mb.box(x0 - 0.6, y0 - 3.6, 0.08, x1 + 0.6, y1 + 0.6, 0.8, M["stone"])
mb.box(x0, y0, 0.8, x1, y1, 5.4, M["wall_r"], top=False)
F, _ = facade("front", x0, y0, x1, y1)
for u in (-4.5, 0.0, 4.5):
    mb.box(u - 1.1, -0.08, 0.8, u + 1.1, 0.0, 3.8, M["red_dk"], F, sides="-y+x-x")
    mb.box(u - 0.04, -0.1, 0.8, u + 0.04, -0.08, 3.8, M["gold"], F, sides="-y")
for k in range(6):                                                                       # tiang serambi merah
    x = x0 + 0.6 + k * (x1 - x0 - 1.2) / 5
    mb.cyl(0.25, 0.8, 5.0, M["red"], seg=10, M=T(x, y0 - 3.0, 0), top=False)
    mb.blob((x, y0 - 3.0 + (0 if k % 2 else 0), 4.3), 0.32, M["lantern"], subdiv=1, jitter=0.0, squash=1.2, seed=k) if 0 < k < 5 else None
mb.box(x0 - 0.4, y0 - 3.5, 5.0, x1 + 0.4, y0, 5.3, M["red_dk"], bottom=True)
mb.face([(x0 - 1.4, y0 - 4.4, 5.2), (x1 + 1.4, y0 - 4.4, 5.2), (x1 + 0.4, y0, 6.4), (x0 - 0.4, y0, 6.4)], M["tile_green"])
gable_roof(mb, x0 - 1.2, y0 - 1.2, x1 + 1.2, y1 + 1.2, 5.4, 8.8, M["tile_green"], M["wall_r"])
cy_ = (y0 + y1) / 2
mb.box(x0 - 1.2, cy_ - 0.3, 8.7, x1 + 1.2, cy_ + 0.3, 9.2, M["tile_green"])               # bubungan
for s in (-1, 1):                                                                        # ujung melengkung (ekor walet)
    beam(mb, (s * (x1 + 1.1), cy_, 8.95), (s * (x1 + 2.2), cy_, 10.2), 0.45, M["tile_green"])
    beam(mb, (s * (x1 + 2.2), cy_, 10.2), (s * (x1 + 2.6), cy_, 10.0), 0.35, M["tile_green"])
mb.blob((0, cy_, 9.6), 0.6, M["gold"], subdiv=1, jitter=0.1, squash=0.8, seed=3)          # mutiara bubungan
mb.box(-7.0, y0 - 0.12, 3.9, 7.0, y0 - 0.02, 4.9, M["gold"], sides="-y")
txt(mb, "KLENTENG NUSA", 0.5, M["red_dk"], T(0, y0 - 0.14, 4.4) @ RX90)
gx, gy = 0.0, -11.0                                                                      # gapura
for sx in (-1, 1):
    mb.cyl(0.3, 0.08, 5.0, M["red"], seg=10, M=T(sx * 3.0, gy, 0), top=False)
    mb.box(sx * 3.0 - 0.5, gy - 0.5, 0.08, sx * 3.0 + 0.5, gy + 0.5, 0.6, M["stone"])
mb.box(-3.6, gy - 0.25, 4.2, 3.6, gy + 0.25, 4.8, M["red_dk"])
gable_roof(mb, -4.4, gy - 0.9, 4.4, gy + 0.9, 4.9, 5.9, M["tile_green"], M["red_dk"])
mb.box(-1.6, gy - 0.3, 3.4, 1.6, gy - 0.26, 4.1, M["gold"], sides="-y")
mb.cyl(0.9, 0.08, 1.1, M["gold"], seg=12, M=T(0, -5.5, 0), r_top=1.1)                    # hiolo
mb.cyl(0.08, 1.1, 1.8, M["dark"], seg=6, M=T(0.3, -5.5, 0))
for sx in (-1, 1):
    mb.blob((sx * 2.0, -9.5, 0.9), 0.55, M["stone"], subdiv=1, jitter=0.2, squash=1.3, seed=5 + sx)   # singa batu
done("klenteng_a", col, mb, "fasum")

# ---- pura
col, mb = new_asset("pura_a")
plot(mb, -14, -16, 14, 14, M["paving"])
W0, Y0, W1, Y1 = -13.0, -12.0, 13.0, 13.0
for (a, b, c, d) in ((W0, Y1 - 0.6, W1, Y1), (W0, Y0, W0 + 0.6, Y1), (W1 - 0.6, Y0, W1, Y1), (W0, Y0, -2.0, Y0 + 0.6), (2.0, Y0, W1, Y0 + 0.6)):
    mb.box(a, b, 0.08, c, d, 2.2, M["brick"])
    mb.box(a - 0.1, b - 0.1, 2.2, c + 0.1, d + 0.1, 2.45, M["stone"])
for sx in (-1, 1):                                                                       # candi bentar (gerbang terbelah)
    wk = 3.2
    for k in range(7):
        h0, h1 = k * 1.3, (k + 1) * 1.3
        w = wk * (1 - k * 0.11)
        inner = sx * 1.6
        lo, hi = sorted((inner, inner + sx * w))
        dd = 2.2 * (1 - k * 0.1)
        mb.box(lo, Y0 + 0.3 - dd / 2, h0, hi, Y0 + 0.3 + dd / 2, h1 - 0.15, M["brick"])
        mb.box(lo - 0.05 if sx < 0 else lo, Y0 + 0.3 - dd / 2 - 0.08, h1 - 0.15, hi if sx < 0 else hi + 0.05, Y0 + 0.3 + dd / 2 + 0.08, h1, M["stone"])
mb.box(-3.0, Y0 - 3.0, 0.08, 3.0, Y0, 0.4, M["stone"])
mx, my = 6.0, 6.0                                                                        # meru 5 tingkat
mb.box(mx - 3.0, my - 3.0, 0.08, mx + 3.0, my + 3.0, 1.4, M["stone"])
mb.box(mx - 2.0, my - 2.0, 1.4, mx + 2.0, my + 2.0, 3.6, M["brick"])
z = 3.6
for k in range(5):
    s = 3.4 * (1 - k * 0.15)
    frustum(mb, mx - s, my - s, mx + s, my + s, s * 0.62, z, z + 0.9, M["ijuk"])
    ins = s * 0.38
    mb.box(mx - ins, my - ins, z + 0.9, mx + ins, my + ins, z + 1.6, M["wood"])
    z += 1.6
mb.cyl(0.35, z, z + 0.9, M["ijuk"], seg=8, M=T(mx, my, 0), r_top=0.05)
px, py = -6.5, 6.0                                                                       # padmasana (batu)
for k in range(5):
    s = 2.0 * (1 - k * 0.12)
    mb.box(px - s, py - s, k * 1.0, px + s, py + s, k * 1.0 + 0.9, M["stone"] if k % 2 == 0 else M["brick"])
mb.box(px - 0.9, py - 0.9, 5.0, px + 0.9, py + 0.9, 5.4, M["stone"])
mb.box(px - 0.9, py + 0.6, 5.4, px + 0.9, py + 0.9, 6.4, M["stone"])
bx0, by0, bx1, by1 = -7.0, -6.0, 3.0, -1.0                                               # bale terbuka
mb.box(bx0, by0, 0.08, bx1, by1, 0.8, M["stone"])
for x in (bx0 + 0.4, (bx0 + bx1) / 2, bx1 - 0.4):
    for y in (by0 + 0.4, by1 - 0.4):
        mb.box(x - 0.15, y - 0.15, 0.8, x + 0.15, y + 0.15, 3.0, M["wood"])
hip_roof(mb, bx0 - 0.8, by0 - 0.8, bx1 + 0.8, by1 + 0.8, 3.0, 4.8, M["ijuk"], ridge=5.0)
for k in range(4):
    tree(mb, 10.5, -9.0 + k * 3.5, 0.75, seed=70 + k) if k % 2 else shrub(mb, 10.5, -9.0 + k * 3.5, 0.9, seed=70 + k)
mb.box(-2.6, -9.5, 0.08, -2.2, -9.1, 2.6, M["wood"])                                     # penjor
beam(mb, (-2.4, -9.3, 2.6), (-0.6, -9.3, 6.0), 0.12, M["yellow"])
done("pura_a", col, mb, "fasum")

# ---- perpustakaan
col, mb = new_asset("perpustakaan_a")
plot(mb, -13, -12, 13, 10)
x0, y0, x1, y1 = -11.0, -3.0, 11.0, 8.0
mb.box(x0, y0, 0.08, x1, y1, 8.0, M["wall_w"], top=False)
mb.box(x0 + 1.0, y0 - 0.1, 0.08, x1 - 1.0, y0, 7.4, M["glass"], sides="-y", top=False)
for k in range(21):
    x = x0 + 1.0 + k * (x1 - x0 - 2.0) / 20
    mb.box(x - 0.08, y0 - 0.6, 0.08, x + 0.08, y0 - 0.1, 7.6, M["wood"])
mb.box(x0, y0 - 0.12, 3.8, x1, y0, 4.1, M["wall_w"], sides="-y", top=False)
windows(mb, x0, y0, x1, y1, 0.08, 2, 4.0, bay=3.0, ww=1.6, wh=2.0, sides=("right", "back", "left"))
flat_roof(mb, x0, y0, x1, y1, 8.0, par=1.0)
mb.box(-12.0, y0 - 1.8, 7.6, 12.0, y0, 8.0, M["wall_w"], bottom=True)                  # tritisan
sign(mb, 0, y0 - 1.8, 8.05, 12.0, 0.9, "PERPUSTAKAAN DAERAH", 0.55, M["navy"], M["txt_w"])
F, _ = facade("front", x0, y0, x1, y1)
door(mb, F, 0.0, 0.08, w=2.4, h=2.8, m=M["glass_dk"])
for k in range(4):                                                                       # plaza: bangku & pohon pot
    x = -9.0 + k * 6.0
    mb.box(x - 1.0, -8.0, 0.08, x + 1.0, -7.5, 0.5, M["wood"])
    tree(mb, x + 3.0, -9.0, 0.7, seed=80 + k) if k < 3 else None
done("perpustakaan_a", col, mb, "fasum")

# ---- SMP
col, mb = new_asset("sekolah_smp_a")
plot(mb, -24, -20, 24, 18)
mb.box(-15, -15, 0.08, 15, -2, 0.1, M["conc"], sides="")                                  # lapangan upacara
mb.box(-12, -13, 0.1, 12, -4, 0.11, M["white"], sides="") if False else None
for (ax0, ay0, ax1, ay1) in ((-20.0, 2.0, 20.0, 11.0), (-22.0, -16.0, -13.0, 2.0), (13.0, -16.0, 22.0, 2.0)):
    mb.box(ax0, ay0, 0.08, ax1, ay1, 7.0, M["wall"], top=False)
    mb.box(ax0 - 0.03, ay0 - 0.03, 0.08, ax1 + 0.03, ay1 + 0.03, 0.9, M["wall_o"], top=False)
    windows(mb, ax0, ay0, ax1, ay1, 0.08, 2, 3.5, bay=3.0, ww=1.6, wh=1.4)
    hip_roof(mb, ax0 - 1.8, ay0 - 1.8, ax1 + 1.8, ay1 + 1.8, 7.0, 9.6, M["tile_red"], ridge=max(ax1 - ax0, ay1 - ay0) - 8)
for (ax0, ay0, ax1, ay1, side) in ((-13.0, 0.2, 13.0, 2.0, "y"), (-13.0, -16.0, -11.2, 0.2, "x"), (11.2, -16.0, 13.0, 0.2, "x")):  # selasar
    mb.box(ax0, ay0, 3.3, ax1, ay1, 3.5, M["conc"], bottom=True)
    if side == "y":
        mb.box(ax0, ay0, 4.4, ax1, ay0 + 0.08, 4.45, M["steel_dk"])
        mb.box(ax0, ay0, 3.5, ax1, ay0 + 0.06, 4.4, M["wall_o"])
        for k in range(14):
            x = ax0 + k * (ax1 - ax0) / 13
            mb.box(x - 0.12, ay0 - 0.0, 0.08, x + 0.12, ay0 + 0.24, 7.0, M["wall"])
    else:
        xx = ax1 if ax0 < 0 else ax0
        mb.box(xx - 0.06, ay0, 3.5, xx + 0.06, ay1, 4.4, M["wall_o"])
        for k in range(9):
            y = ay0 + k * (ay1 - ay0) / 8
            mb.box(xx - 0.12, y - 0.12, 0.08, xx + 0.12, y + 0.12, 7.0, M["wall"])
flagpole(mb, 0.0, -8.0, h=10.0)
mb.box(-2.0, -9.0, 0.08, 2.0, -7.0, 0.4, M["conc"])
sign(mb, 0, 11.0, 4.0, 10.0, 0.9, "SMP NEGERI 1 NUSA", 0.55, M["green"], M["txt_w"], back=True)
low_fence(mb, -24, -20, 24, 18, gate=(0.0, 6.0))
mb.box(-3.2, -20.25, 1.6, 3.2, -19.75, 2.4, M["green"])
txt(mb, "SMP N 1 NUSA", 0.4, M["txt_w"], T(0, -20.27, 2.0) @ RX90)
for k in range(4):
    tree(mb, -19.0 + k * 12.5, -18.0, 0.8, seed=90 + k) if k in (0, 3) else None
done("sekolah_smp_a", col, mb, "fasum")

# ---- TPS
col, mb = new_asset("tps_a")
plot(mb, -9, -7, 9, 7, M["conc_dk"])
for k, xc in enumerate((-5.0, 0.0, 5.0)):                                                # 3 bak sekat
    mb.box(xc - 2.3, 2.0, 0.08, xc + 2.3, 2.3, 1.6, M["conc"])
    for sx in (-1, 1):
        mb.box(xc + sx * 2.3 - 0.15, -1.5, 0.08, xc + sx * 2.3 + 0.15, 2.0, 1.6, M["conc"])
    mb.blob((xc, 0.6, 0.3), 1.8, M["trash"], subdiv=2, jitter=0.35, squash=0.45, seed=100 + k)
    for j in range(5):
        mb.box(xc - 1.4 + j * 0.6, -0.6 + (j % 2) * 0.7, 0.3, xc - 1.1 + j * 0.6, -0.3 + (j % 2) * 0.7, 0.75, LAUNDRY[(j + k) % len(LAUNDRY)])
for x in (-7.6, -2.5, 2.5, 7.6):                                                         # atap seng
    mb.box(x - 0.08, 2.1, 0.08, x + 0.08, 2.3, 3.6, M["steel"])
    mb.box(x - 0.08, -1.6, 0.08, x + 0.08, -1.4, 3.1, M["steel"])
mb.face([(-7.9, -2.2, 3.0), (7.9, -2.2, 3.0), (7.9, 2.6, 3.7), (-7.9, 2.6, 3.7)], M["shutter"])
for k, (xc, m) in enumerate(((-4.0, M["bin_y"]), (3.5, M["bin_g"]))):                    # kontainer arm-roll
    mb.box(xc - 2.6, -5.6, 0.2, xc + 2.6, -3.4, 1.8, m, top=False)
    mb.box(xc - 2.6, -5.6, 0.08, xc + 2.6, -3.4, 0.2, M["steel_dk"])
for k, m in enumerate((M["bin_g"], M["bin_y"], M["bin_b"], M["red"])):                   # tong pilah
    mb.cyl(0.35, 0.08, 1.1, m, seg=10, M=T(7.6, -5.8 + k * 0.85, 0))
sign(mb, -6.5, 6.7, 1.2, 3.6, 0.9, "TPS 3R", 0.5, M["green"], M["txt_w"], back=False)
for (a, b, c, d) in ((-9, 6.8, 9, 7.0), (-9, -7, -8.8, 7), (8.8, -2, 9, 7)):
    mb.box(a, b, 0.08, c, d, 2.0, M["conc"])
done("tps_a", col, mb, "fasum")

# ---- rusun
col, mb = new_asset("rusun_a")
plot(mb, -22, -12, 22, 12)
x0, y0, x1, y1 = -18.0, -3.0, 18.0, 6.0
FL, FH = 5, 2.9
mb.box(x0, y0, 0.08, x1, y1, FL * FH + 0.3, M["wall_p"], top=False)
for f in range(1, FL):                                                                   # selasar depan per lantai
    z = f * FH
    mb.box(x0, y0 - 1.6, z - 0.2, x1, y0, z, M["conc"], bottom=True)
    mb.box(x0, y0 - 1.65, z, x1, y0 - 1.55, z + 1.0, M["wall_m"])
    for k in range(10):
        u = x0 + 1.8 + k * 3.6
        mb.box(u - 0.45, y0 - 0.04, z, u + 0.45, y0, z + 2.1, M["door"], sides="-y")
        mb.box(u + 0.8, y0 - 0.04, z + 0.9, u + 1.8, y0, z + 2.0, M["glass"], sides="-y")
        if (k + f) % 3 != 0:                                                             # jemuran
            for j in range(3):
                mb.box(u - 0.6 + j * 0.45, y0 - 1.7, z + 0.55, u - 0.3 + j * 0.45, y0 - 1.66, z + 1.15, LAUNDRY[(k * 3 + j + f) % len(LAUNDRY)], sides="-y")
for k in range(10):
    u = x0 + 1.8 + k * 3.6
    mb.box(u - 0.45, y0 - 0.04, 0.08, u + 0.45, y0, 2.2, M["door"], sides="-y")
windows(mb, x0, y0, x1, y1, 0.0, FL, FH, bay=3.6, ww=1.4, wh=1.2, sides=("back",))
windows(mb, x0, y0, x1, y1, 0.0, FL, FH, bay=3.0, ww=0.8, wh=1.0, sides=("right", "left"))
for sx in (-1, 1):                                                                       # inti tangga
    cx0 = sx * 18.0
    lo, hi = sorted((cx0, cx0 + sx * 3.5))
    mb.box(lo, y0 - 1.6, 0.08, hi, y1 - 2.0, FL * FH + 1.2, M["wall_m"])
    for f in range(FL):
        mb.box(lo + 0.6, y0 - 1.65, f * FH + 1.2, hi - 0.6, y0 - 1.6, f * FH + 2.4, M["dark"], sides="-y")
hip_roof(mb, x0 - 4.5, y0 - 2.4, x1 + 4.5, y1 + 0.8, FL * FH + 0.3, FL * FH + 3.3, M["tile_red"], ridge=30.0)
sign(mb, 0, y0 - 1.65, 1.0 * FH + 1.05, 9.0, 0.8, "RUSUNAWA NUSA", 0.5, M["navy"], M["txt_w"], depth=0.05)
for k in range(5):
    tree(mb, -20.0 + k * 10.0, -10.0, 0.85, seed=110 + k)
done("rusun_a", col, mb, "fasum")

# ---- apartemen
col, mb = new_asset("apartemen_a")
plot(mb, -18, -16, 18, 16)
px0, py0, px1, py1 = -16.0, -13.0, 16.0, 13.0
mb.box(px0, py0, 0.08, px1, py1, 8.0, M["wall_w"], top=False)
mb.box(px0 + 1.0, py0 - 0.1, 0.4, px1 - 1.0, py0, 4.4, M["glass"], sides="-y", top=False)
for k in range(11):
    x = px0 + 1.0 + k * (px1 - px0 - 2.0) / 10
    mb.box(x - 0.08, py0 - 0.18, 0.4, x + 0.08, py0 - 0.08, 4.4, M["alu"])
mb.box(px0, py0 - 2.2, 4.4, px1, py0, 4.7, M["wall_w"], bottom=True)
windows(mb, px0, py0, px1, py1, 0.08, 1, 4.0, bay=3.2, ww=2.0, wh=2.2, sides=("right", "left", "back"))
flat_roof(mb, px0, py0, px1, py1, 8.0, par=0.9)
mb.box(px0 + 1.0, py0 + 1.0, 8.15, -1.0, py1 - 1.0, 8.2, M["grass"], sides="")           # taman atap podium
tx0, ty0, tx1, ty1 = -10.0, -7.0, 10.0, 8.0
NF, FH2 = 18, 3.1
ztop = 8.0 + NF * FH2
mb.box(tx0, ty0, 8.15, tx1, ty1, ztop, M["wall_w"], top=False)
for f in range(NF):
    z = 8.15 + f * FH2
    mb.box(tx0 - 0.04, ty0 - 0.04, z + 0.9, tx1 + 0.04, ty1 + 0.04, z + 2.6, M["glass"], top=False)
    for (bx, bw) in ((-6.0, 4.0), (0.0, 4.0), (6.0, 4.0)):                               # balkon depan
        mb.box(bx - bw / 2, ty0 - 1.3, z, bx + bw / 2, ty0, z + 0.18, M["conc"], bottom=True)
        mb.box(bx - bw / 2, ty0 - 1.32, z + 0.18, bx + bw / 2, ty0 - 1.25, z + 1.1, M["glass"], sides="-y+x-x")
for x in (tx0 + 0.3, -3.0, 3.0, tx1 - 0.3):
    mb.box(x - 0.3, ty0 - 0.3, 8.15, x + 0.3, ty0 + 0.02, ztop, M["wall_o"])
flat_roof(mb, tx0, ty0, tx1, ty1, ztop, par=1.2, m_par=M["wall_o"])
mb.box(-4.0, -2.0, ztop + 0.15, 4.0, 4.0, ztop + 3.5, M["wall_w"])                        # ruang mesin lift
sign(mb, 0, ty0 - 0.02, ztop - 1.8, 10.0, 1.4, "NUSA RESIDENCE", 0.9, M["wall_o"], M["navy"], depth=0.05)
sign(mb, 0, py0 - 2.2, 4.75, 10.0, 0.8, "NUSA RESIDENCE", 0.5, M["navy"], M["txt_w"])
mb.box(-12.0, -15.5, 0.08, 12.0, -13.5, 0.1, M["asph"], sides="")
for k in range(6):
    tree(mb, -15.0 + k * 6.0, -15.0, 0.7, seed=120 + k)
done("apartemen_a", col, mb, "fasum")


# ================================================================== kendaraan dinas (depan -Y)
col, mb = new_asset("mobil_damkar_a", tex_m=2.0)
cab = [(-4.3, 0.75), (-2.4, 0.75), (-2.4, 3.0), (-3.75, 3.0), (-4.3, 2.2)]
extrude(mb, [(p[0], p[1]) for p in cab], "x", -1.25, 1.25, M["red"],
        mlist=[M["dark"], M["red"], M["red"], M["glass_dk"], M["red"]]) if False else None
extrude(mb, [(y, z) for (y, z) in cab], "x", -1.25, 1.25, M["red"], mlist=[M["dark"], M["red"], M["red"], M["glass_dk"], M["red"]])
mb.box(-1.25, -2.4, 0.75, 1.25, 4.3, 3.0, M["red"])
for s in (-1, 1):
    lo, hi = sorted((s * 1.25, s * 1.28))
    mb.box(lo, -4.1, 1.15, hi, 4.3, 1.4, M["white"], sides="-x+x", top=False)
    for k in range(3):
        y = -1.9 + k * 2.0
        mb.box(lo, y, 1.55, hi, y + 1.8, 2.85, M["shutter"], sides="-x+x", top=False)
    mb.box(lo, -3.7, 1.9, hi, -2.7, 2.7, M["glass_dk"], sides="-x+x", top=False)
for s in (-1, 1):                                                                        # tangga di atap
    mb.box(s * 0.7 - 0.06, -3.8, 3.2, s * 0.7 + 0.06, 4.6, 3.35, M["alu"])
for k in range(16):
    y = -3.6 + k * 0.53
    mb.box(-0.7, y - 0.03, 3.22, 0.7, y + 0.03, 3.3, M["alu"])
mb.box(-0.4, 3.6, 3.0, 0.4, 4.2, 3.2, M["steel_dk"])
mb.box(-0.9, -4.0, 3.0, 0.9, -3.6, 3.2, M["lamp_r"])
mb.box(-1.2, -4.32, 0.75, 1.2, -4.28, 1.2, M["alu"], sides="-y")
mb.box(-1.0, -4.32, 1.35, -0.6, -4.28, 1.6, M["led"], sides="-y")
mb.box(0.6, -4.32, 1.35, 1.0, -4.28, 1.6, M["led"], sides="-y")
for y in (-3.2, 2.2, 3.4):
    for s in (-1, 1):
        wheel(mb, s * 1.0, y, 0.5, 0.4)
for s in (-1, 1):
    txt(mb, "DAMKAR", 0.38, M["txt_w"], T(s * 1.3, -0.5, 1.1) @ RZ(90 * s) @ RX90)
done("mobil_damkar_a", col, mb, "kendaraan")

col, mb = new_asset("mobil_polisi_a", tex_m=2.0)
body = [(-2.3, 0.3), (2.3, 0.3), (2.3, 0.92), (1.7, 1.0), (-1.25, 1.0), (-2.25, 0.85)]
extrude(mb, body, "x", -0.9, 0.9, M["white"])
cabin = [(-1.15, 1.0), (1.55, 1.0), (1.0, 1.48), (-0.35, 1.48)]
extrude(mb, cabin, "x", -0.8, 0.8, M["white"], mlist=[None, M["glass_dk"], M["white"], M["glass_dk"]])
for s in (-1, 1):
    lo, hi = sorted((s * 0.8, s * 0.81))
    mb.face([(s * 0.805, -1.0, 1.05), (s * 0.805, 1.45, 1.05), (s * 0.805, 0.95, 1.42), (s * 0.805, -0.3, 1.42)][::(1 if s > 0 else -1)], M["glass_dk"])
    lo, hi = sorted((s * 0.9, s * 0.92))
    mb.box(lo, -2.0, 0.55, hi, 2.1, 0.72, M["navy"], sides="-x+x", top=False)
    txt(mb, "POLISI", 0.22, M["navy"], T(s * 0.925, 0.2, 0.85) @ RZ(90 * s) @ RX90)
mb.box(-0.55, 0.05, 1.48, 0.0, 0.35, 1.62, M["lamp_r"])
mb.box(0.0, 0.05, 1.48, 0.55, 0.35, 1.62, M["lamp_b"])
mb.box(-0.85, -2.32, 0.55, -0.5, -2.28, 0.72, M["led"], sides="-y")
mb.box(0.5, -2.32, 0.55, 0.85, -2.28, 0.72, M["led"], sides="-y")
for y in (-1.45, 1.45):
    for s in (-1, 1):
        wheel(mb, s * 0.78, y, 0.32, 0.22)
done("mobil_polisi_a", col, mb, "kendaraan")


# ================================================================== preview
cam = C.render_rig(sc)
sc.render.film_transparent = True
Rm = cam.rotation_euler.to_matrix()
right, up, fwd = Rm.col[0], Rm.col[1], Rm.col[2]
for o in bpy.data.objects:
    if o.name.startswith("RIG_GROUND"):
        o.hide_render = True
RH = Vector((right.x, right.y, 0)).normalized()
DN = -Vector((up.x, up.y, 0)).normalized()


def radius(c):
    ob = next(o for o in c.objects if o.name.endswith("_visual"))
    return max(ob.dimensions.x, ob.dimensions.y) / 2


def pack(items, ncol, gap):
    row, xs, rmax, yoff = [], 0.0, 0.0, 0.0
    for i, (key, c, tris, g) in enumerate(items):
        r = radius(c)
        if i % ncol == 0 and i:
            yoff += rmax * 2 + gap
            xs, rmax = 0.0, 0.0
        p = RH * (xs + r) + DN * (yoff + r)
        for o in c.objects:
            o.location = (p.x, p.y, 0)
        xs += 2 * r + gap
        rmax = max(rmax, r)


def shoot(objs, path, res, margin=1.06, extra=()):
    keep = set()
    for (_, cc, _, _) in objs:
        keep |= set(cc.objects[:])
    keep |= set(extra)
    for key, c, tris, g in ASSETS:
        for o in c.objects:
            o.hide_render = (o not in keep) or o.name.endswith("_collider")
    for o in extra:
        o.hide_render = False
    bpy.context.view_layer.update()
    xs, ys = [], []
    for o in keep:
        if o.name.endswith("_collider"):
            continue
        for v in o.bound_box:
            p = o.matrix_world @ Vector(v)
            xs.append(p.dot(right)); ys.append(p.dot(up))
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    sc.render.resolution_x, sc.render.resolution_y = res
    cam.data.ortho_scale = max(w, h * res[0] / res[1]) * margin
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    cam.location = right * cx + up * cy + fwd * 3000
    cam.data.clip_end = 8000
    sc.cycles.samples = 64
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


byk = {k: (k, c, t, g) for (k, c, t, g) in ASSETS}
fasum = [a for a in ASSETS if a[3] in ("fasum", "kendaraan")]
fasum = [a for a in fasum if a[0] in ("apartemen_a", "rusun_a")] + [a for a in fasum if a[0] not in ("apartemen_a", "rusun_a")]
pack(fasum, 6, 8.0)
shoot(fasum, r"D:\Blender-DigitalNusantara\renders\fasum_sheet.png", (2200, 1300), margin=1.03)


# transit: rangkai seperti di peta (viaduk + stasiun + kereta; balok monorel + stasiun + kereta)
def place(key, x, y, z=0.0, rz=0.0):
    for o in byk[key][1].objects:
        o.location = (x, y, z)
        o.rotation_euler = (0, 0, math.radians(rz))


tr = [byk[k] for k in ("mrt_viaduct_a", "mrt_viaduct_b", "mrt_station_a", "mrt_train_a", "mrt_train_b",
                       "monorail_beam_a", "monorail_beam_b", "monorail_station_a", "monorail_train_a", "monorail_train_b")]
place("mrt_viaduct_a", -60, 0); place("mrt_viaduct_b", -90, 0); place("mrt_station_a", 0, 0)
place("mrt_train_a", -43.0, -TRK_Y, RAIL_Z); place("mrt_train_b", -63.3, -TRK_Y, RAIL_Z)
place("monorail_beam_a", -36, 60); place("monorail_beam_b", -60, 60); place("monorail_station_a", 0, 60)
place("monorail_train_a", -22.0, 60 - BEAM_Y, BEAM_TOP); place("monorail_train_b", -34.3, 60 - BEAM_Y, BEAM_TOP)
shoot(tr, r"D:\Blender-DigitalNusantara\renders\transit_sheet.png", (2200, 1300), margin=1.03)

for key, c, tris, g in ASSETS:
    for o in c.objects:
        o.location = (0, 0, 0)
        o.rotation_euler = (0, 0, 0)
        o.hide_render = o.name.endswith("_collider")
bpy.ops.wm.save_as_mainfile(filepath=r"D:\Blender-DigitalNusantara\blend\fasum.blend", compress=True)
print("FASUM_OK", [(k, t) for k, c, t, g in ASSETS])
