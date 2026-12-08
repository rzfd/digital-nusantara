"""Aset lingkungan: pemandangan, olahraga, ekonomi warga (dibuat prosedural di sini, tanpa aset luar).
Jalankan:  D:\\Blender\\blender.exe -b --python scripts\\lingkungan.py
Hasil: blend\\lingkungan.blend, satu koleksi per aset (<aset>_visual + <aset>_collider), pivot tengah-bawah, depan -Y.
Preview: renders\\lingkungan_sheet.png (aset kecil) dan renders\\gunung_sheet.png (latar gunung).

Pemandangan : gunung_a (gunung api 760 m, tinggi 300 m), gunung_b (punggung dua puncak), bukit_a (bukit kebun teh)
Olahraga    : lapangan_voli_a, lapangan_basket_a, lapangan_futsal_a, pingpong_a (gazebo + meja), gor_a,
              taman_bermain_a, taman_kota_a (alun-alun + air mancur), kolam_renang_a
Produktif   : kebun_sayur_a, tambak_a (kincir), penggilingan_padi_a (lantai jemur gabah), bengkel_a, spbu_a (merek fiktif),
              menara_air_a, kandang_sapi_a, jemuran_kerupuk_a (UMKM), saung_a, traktor_tangan_a
Hidup       : layangan_a, layangan_b, bianglala_a (pasar malam)"""
import sys, os, math, random
import numpy as np
import bpy
from mathutils import Vector, Matrix

REPO = r"D:\Blender-DigitalNusantara\_repo_p0\assets-src\3d"
sys.path[:0] = [os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "lib")]
import common as C
import texreal as TR

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene


def L3(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def plane(c, size):
    return np.repeat(np.repeat(np.asarray(c, np.float32)[None, None, :], size, 0), size, 1)


# ------------------------------------------------------------------ tekstur khusus
def forest_tex(size=512, seed=1):
    rng = np.random.default_rng(seed)
    col = plane(TR.srgb("#2c4020"), size) * (0.8 + 0.35 * TR.fbm(size, seed, 4, 4))[..., None]
    pal = np.stack([TR.srgb(h) for h in ("#3d5c29", "#4b6b2e", "#587834", "#68863a", "#7a8c3a", "#456639", "#8a8a3e")])
    hh = np.zeros((size, size), np.float32)
    for (n, r0, r1) in ((700, 6, 10), (1300, 4, 7), (1900, 2.5, 4.5)):
        m, ids = TR.stamp_dots(size, rng, n, r0, r1)
        k = (ids * len(pal)).astype(int) % len(pal)
        c = pal[k] * (0.55 + 0.65 * m)[..., None]
        sel = m > 0.04
        col[sel] = c[sel]
        hh = np.maximum(hh, m)
    return {"col": col, "rough": np.full((size, size), 0.85, np.float32), "height": hh}


def tea_tex(size=512, seed=3, rows=14):
    n = TR.fbm(size, seed, 8, 5)
    yy = (np.arange(size, dtype=np.float32)[:, None] + 6 * np.sin(np.arange(size)[None, :] / 40.0)) % (size / rows) / (size / rows)
    row = TR.smooth01(yy, 0.10, 0.24) * (1 - TR.smooth01(yy, 0.74, 0.88))
    gap = plane(TR.srgb("#5e5236"), size)
    g = plane(TR.srgb("#78a23a"), size) * (0.78 + 0.45 * n)[..., None]
    col = L3(gap, g, row)
    return {"col": col, "rough": np.full((size, size), 0.8, np.float32), "height": row * 0.8 + n * 0.2}


def dots_tex(base_hex, size, seed, layers):
    """layers: [(n, rmin, rmax, [hex...]), ...] dot berwarna di atas warna dasar (daun, kerupuk, dsb)."""
    rng = np.random.default_rng(seed)
    col = plane(TR.srgb(base_hex), size) * (0.85 + 0.3 * TR.fbm(size, seed, 6, 4))[..., None]
    hh = np.zeros((size, size), np.float32)
    for (n, r0, r1, hexes) in layers:
        pal = np.stack([TR.srgb(h) for h in hexes])
        m, ids = TR.stamp_dots(size, rng, n, r0, r1)
        k = (ids * len(pal)).astype(int) % len(pal)
        c = pal[k] * (0.7 + 0.45 * m)[..., None]
        sel = m > 0.05
        col[sel] = c[sel]
        hh = np.maximum(hh, m)
    return {"col": col, "rough": np.full((size, size), 0.8, np.float32), "height": hh}


def bamboo_mesh_tex(size=256):
    n = TR.fbm(size, 9, 6, 3)
    a = (np.arange(size)[:, None] % 16 < 3) | (np.arange(size)[None, :] % 16 < 3)
    col = L3(plane(TR.srgb("#b79a62"), size), plane(TR.srgb("#8d7344"), size), a.astype(np.float32))
    return {"col": col * (0.9 + 0.2 * n)[..., None], "rough": np.full((size, size), 0.8, np.float32)}


# ------------------------------------------------------------------ material
def alpha(m, a):
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = a
    return m


def water(name, hexc, trans=0.0):
    m = C.material(name, hexc, 0.04)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["IOR"].default_value = 1.33
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
    return m


M = {
    "forest": TR.pbr("M_lk_forest", forest_tex(512, 11), normal=0.6, relief=6),
    "forest2": TR.pbr("M_lk_forest_dark", (lambda t: t | {"col": t["col"] * 0.8})(forest_tex(512, 12)), normal=0.6, relief=6),
    "slope": TR.pbr("M_lk_slope_grass", TR.grass(TR.srgb("#7d9a44"), 512, seed=13, lush=0.6, dry_amt=0.6), normal=0.4, relief=4),
    "scrub": TR.pbr("M_lk_scrub", TR.grass(TR.srgb("#a09a58"), 512, seed=14, lush=0.5, dry_amt=1.0), normal=0.4, relief=4),
    "rock": TR.pbr("M_lk_rock", TR.concrete("#8a7f70", 512, seed=15, stain=0.2, speck=0.35), normal=0.8, relief=8),
    "rock_dk": TR.pbr("M_lk_rock_dark", TR.concrete("#6a6158", 512, seed=16, stain=0.2, speck=0.3), normal=0.8, relief=8),
    "tea": TR.pbr("M_lk_tea", tea_tex(512, 17), normal=0.5, relief=5),
    "grass": TR.pbr("M_lk_grass", TR.grass([0.44, 0.54, 0.22], 512, seed=18, lush=1.0, dry_amt=0.25), normal=0.4, relief=4),
    "soil": TR.pbr("M_lk_soil", TR.soil_bank(512, seed=19), normal=0.5, relief=5),
    "conc": TR.pbr("M_lk_concrete", TR.concrete("#bdb7ab", 512, seed=20, stain=0.08, speck=0.05), normal=0.3, relief=3),
    "conc_dk": TR.pbr("M_lk_concrete_dark", TR.concrete("#9b958a", 512, seed=21, stain=0.12, speck=0.06), normal=0.3, relief=3),
    "paving": TR.pbr("M_lk_paving", TR.concrete("#b9a48a", 512, seed=22, stain=0.06, speck=0.15), normal=0.4, relief=4),
    "clay": TR.pbr("M_lk_clay_court", TR.concrete("#b9774f", 512, seed=23, stain=0.1, speck=0.25), normal=0.3, relief=3),
    "gabah": TR.pbr("M_lk_gabah", TR.concrete("#d2a94c", 512, seed=24, stain=0.12, speck=0.45), normal=0.6, relief=5),
    "wall": TR.pbr("M_lk_wall", TR.plaster("#efe6d2", seed=25), normal=0.1, relief=2),
    "tile_red": TR.pbr("M_lk_roof_tile", TR.roof_tiles("#b4553b", seed=26, rows=10, cols=10), normal=0.4, relief=5),
    "wood": TR.pbr("M_lk_wood", TR.wood("#8a6a48", seed=27), normal=0.3, relief=3),
    "veg": TR.pbr("M_lk_veg_green", dots_tex("#3e3222", 512, 28, [(2600, 3, 6, ["#4f8a30", "#62a038", "#3f7a2a", "#7bb04a"])]), normal=0.6, relief=6),
    "veg_chili": TR.pbr("M_lk_veg_chili", dots_tex("#3e3222", 512, 29, [(2400, 3, 5.5, ["#4a7f2c", "#5c9034"]), (500, 1.2, 2, ["#c8392b", "#e05a2a"])]), normal=0.6, relief=6),
    "veg_egg": TR.pbr("M_lk_veg_eggplant", dots_tex("#3e3222", 512, 30, [(2300, 3, 6, ["#4f7d33", "#3d6a2a"]), (380, 1.5, 2.6, ["#5b3466", "#6e3f78"])]), normal=0.6, relief=6),
    "krupuk": TR.pbr("M_lk_krupuk", dots_tex("#b79a62", 512, 31, [(900, 6, 9, ["#f1e6c8", "#efd9a6", "#f2c9b8", "#f0e2b0", "#e9b98a"])]), normal=0.4, relief=4),
    "bamboo_mesh": TR.pbr("M_lk_bamboo_mesh", bamboo_mesh_tex(256), normal=0.2, relief=2),
    "turf_a": C.material("M_lk_turf_a", "#4d8a3b", 0.8, image=C.tex_noise("T_lk_turf_a", "#4d8a3b", amount=0.05, seed=32, blur=1)),
    "turf_b": C.material("M_lk_turf_b", "#5a9844", 0.8, image=C.tex_noise("T_lk_turf_b", "#5a9844", amount=0.05, seed=33, blur=1)),
    "court_g": C.material("M_lk_court_green", "#3d7768", 0.6),
    "court_r": C.material("M_lk_court_red", "#b4563c", 0.6),
    "line": C.material("M_lk_line_white", "#f1eee6", 0.6),
    "steel": C.material("M_lk_steel", "#8d9296", 0.4, 0.7),
    "steel_dk": C.material("M_lk_steel_dark", "#4d5257", 0.45, 0.6),
    "zinc": C.material("M_lk_zinc", "#9aa3a6", 0.45, 0.6),
    "roof_blue": C.material("M_lk_roof_blue", "#55707e", 0.5, 0.2),
    "glass": C.material("M_lk_glass", "#9fb6bf", 0.08, 0.1),
    "net": alpha(C.material("M_lk_net", "#2a2a2a", 0.7), 0.45),
    "fence_net": alpha(C.material("M_lk_fence_net", "#5a6066", 0.6, 0.4), 0.22),
    "red": C.material("M_lk_red", "#c0453a", 0.55),
    "yellow": C.material("M_lk_yellow", "#e2b84a", 0.55),
    "blue": C.material("M_lk_blue", "#3a6f9a", 0.5),
    "teal": C.material("M_lk_teal", "#2f7f86", 0.45),
    "orange": C.material("M_lk_orange", "#d9893a", 0.5),
    "white": C.material("M_lk_white", "#eeeae2", 0.6),
    "dark": C.material("M_lk_dark", "#26282b", 0.6),
    "rubber": C.material("M_lk_rubber_floor", "#b5563f", 0.9),
    "sand": TR.pbr("M_lk_sand", TR.concrete("#d8c39a", 512, seed=34, stain=0.05, speck=0.3), normal=0.4, relief=4),
    "pool_tile": C.material("M_lk_pool_tile", "#7fc6d6", 0.3),
    "pool_lane": C.material("M_lk_pool_lane", "#24507a", 0.4),
    "deck": TR.pbr("M_lk_pool_deck", TR.concrete("#ddd6c6", 512, seed=35, stain=0.03, speck=0.04), normal=0.2, relief=2),
    "pool_water": water("M_lk_pool_water", "#47b4cc", 0.55),
    "pond": water("M_lk_pond_water", "#5c7a58"),
    "fountain": water("M_lk_fountain_water", "#6fb8c8", 0.4),
    "thatch": C.material("M_lk_thatch", "#8a6b3e", 0.95, image=C.tex_noise("T_lk_thatch", "#8a6b3e", amount=0.12, seed=36, blur=1, streaks=0.6)),
    "bamboo": C.material("M_lk_bamboo", "#b59a5a", 0.7),
    "hay": C.material("M_lk_hay", "#d4b25a", 0.95, image=C.tex_noise("T_lk_hay", "#d4b25a", amount=0.1, seed=37, blur=1, streaks=0.5)),
    "sack": C.material("M_lk_sack", "#e6dcc4", 0.95),
    "tire": C.material("M_lk_tire", "#1d1d1d", 0.8),
    "pink": C.material("M_lk_flower_pink", "#e48aa8", 0.7),
    "flower_y": C.material("M_lk_flower_yellow", "#efcc4d", 0.7),
    "leaf": C.material("M_lk_leaf", "#4f7f2f", 0.8),
    "bulb": C.material("M_lk_bulb", "#fff1d0", 0.3, emission=("#ffd99a", 3.0)),
    "kite_a": C.material("M_lk_kite_red", "#d24b3c", 0.6),
    "kite_b": C.material("M_lk_kite_yellow", "#f0c24a", 0.6),
    "kite_c": C.material("M_lk_kite_blue", "#3b78b8", 0.6),
    "kite_d": C.material("M_lk_kite_green", "#4f9a55", 0.6),
    "string": C.material("M_lk_string", "#f4f1ea", 0.6),
    "sign": C.material("M_lk_sign", "#2d4a6b", 0.5),
    "sign_txt": C.material("M_lk_sign_text", "#f2efe6", 0.5, emission=("#f2efe6", 0.3)),
}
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


# ------------------------------------------------------------------ helper geometri
def T(x, y, z):
    return Matrix.Translation((x, y, z))


def RX(d):
    return Matrix.Rotation(math.radians(d), 4, "X")


def RY(d):
    return Matrix.Rotation(math.radians(d), 4, "Y")


def RZ(d):
    return Matrix.Rotation(math.radians(d), 4, "Z")


def poly_line(mb, pts, w, z, m, closed=False):
    n = len(pts)
    for i in range(n if closed else n - 1):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        L = math.hypot(bx - ax, by - ay)
        if L < 1e-6:
            continue
        ox, oy = -(by - ay) / L * w / 2, (bx - ax) / L * w / 2
        mb.face([(ax - ox, ay - oy, z), (bx - ox, by - oy, z), (bx + ox, by + oy, z), (ax + ox, ay + oy, z)], m)


def rect_line(mb, x0, y0, x1, y1, w, z, m):
    poly_line(mb, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], w, z, m, closed=True)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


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


def disk(mb, cx, cy, r, z, m, seg=24):
    mb.face([(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)], m)


def ring(mb, cx, cy, r0, r1, z, m, seg=32):
    for i in range(seg):
        a, b = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        mb.face([(cx + r0 * math.cos(a), cy + r0 * math.sin(a), z), (cx + r1 * math.cos(a), cy + r1 * math.sin(a), z),
                 (cx + r1 * math.cos(b), cy + r1 * math.sin(b), z), (cx + r0 * math.cos(b), cy + r0 * math.sin(b), z)], m)


def hip_roof(mb, x0, y0, x1, y1, z0, z1, m, ridge=0.0):
    """Atap limas; ridge = panjang bubungan sepanjang sumbu terpanjang."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if (x1 - x0) >= (y1 - y0):
        a, b = (cx - ridge / 2, cy, z1), (cx + ridge / 2, cy, z1)
    else:
        a, b = (cx, cy - ridge / 2, z1), (cx, cy + ridge / 2, z1)
    p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    if ridge <= 0:
        for i in range(4):
            mb.face([p[i], p[(i + 1) % 4], a], m)
        return
    if (x1 - x0) >= (y1 - y0):
        mb.face([p[0], p[1], b, a], m); mb.face([p[1], p[2], b], m); mb.face([p[2], p[3], a, b], m); mb.face([p[3], p[0], a], m)
    else:
        mb.face([p[0], p[1], a], m); mb.face([p[1], p[2], b, a], m); mb.face([p[2], p[3], b], m); mb.face([p[3], p[0], a, b], m)


def gable_roof(mb, x0, y0, x1, y1, z0, z1, m, mend):
    """Atap pelana, bubungan sepanjang X."""
    cy = (y0 + y1) / 2
    mb.face([(x0, y0, z0), (x1, y0, z0), (x1, cy, z1), (x0, cy, z1)], m)
    mb.face([(x1, y1, z0), (x0, y1, z0), (x0, cy, z1), (x1, cy, z1)], m)
    if mend:
        mb.face([(x0, y1, z0), (x0, y0, z0), (x0, cy, z1)], mend)
        mb.face([(x1, y0, z0), (x1, y1, z0), (x1, cy, z1)], mend)


def posts(mb, pts, w, z0, z1, m):
    for (x, y) in pts:
        mb.box(x - w / 2, y - w / 2, z0, x + w / 2, y + w / 2, z1, m)


def bench(mb, x, y, rot=0):
    Mx = T(x, y, 0) @ RZ(rot)
    mb.box(-0.9, -0.22, 0.42, 0.9, 0.22, 0.48, M["wood"], M=Mx, bottom=True)
    mb.box(-0.9, 0.16, 0.48, 0.9, 0.22, 0.85, M["wood"], M=Mx)
    for sx in (-0.75, 0.75):
        mb.box(sx - 0.04, -0.2, 0, sx + 0.04, 0.2, 0.42, M["steel_dk"], M=Mx)


def lamp(mb, x, y, h=4.2):
    mb.box(x - 0.06, y - 0.06, 0, x + 0.06, y + 0.06, h, M["steel_dk"])
    mb.box(x - 0.22, y - 0.22, h, x + 0.22, y + 0.22, h + 0.35, M["bulb"], bottom=True)
    mb.box(x - 0.28, y - 0.28, h + 0.35, x + 0.28, y + 0.28, h + 0.42, M["steel_dk"], bottom=True)


def saung(mb, x, y, s=1.0, rot=0):
    Mx = T(x, y, 0) @ RZ(rot) @ Matrix.Scale(s, 4)
    for px in (-1.3, 1.3):
        for py in (-1.3, 1.3):
            mb.box(px - 0.08, py - 0.08, 0, px + 0.08, py + 0.08, 2.4, M["bamboo"], M=Mx)
    mb.box(-1.45, -1.45, 0.55, 1.45, 1.45, 0.65, M["bamboo_mesh"], M=Mx, bottom=True)
    if True:
        p = [Mx @ Vector(v) for v in ((-1.9, -1.9, 2.3), (1.9, -1.9, 2.3), (1.9, 1.9, 2.3), (-1.9, 1.9, 2.3))]
        a = Mx @ Vector((0, 0, 3.5))
        for i in range(4):
            mb.face([tuple(p[i]), tuple(p[(i + 1) % 4]), tuple(a)], M["thatch"])


# ================================================================== PEMANDANGAN: gunung & bukit
def sample(F, u, v):
    """Bilinear, tileable. u, v dalam satuan 'ulangan' (1.0 = satu tile)."""
    n = F.shape[0]
    x = (np.asarray(u, np.float64) % 1.0) * n
    y = (np.asarray(v, np.float64) % 1.0) * n
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    x0 %= n; y0 %= n
    x1, y1 = (x0 + 1) % n, (y0 + 1) % n
    return (F[y0, x0] * (1 - fx) + F[y0, x1] * fx) * (1 - fy) + (F[y1, x0] * (1 - fx) + F[y1, x1] * fx) * fy


def tile(tex, X, Y, metres):
    n = tex.shape[0]
    ix = ((X / metres) % 1.0 * n).astype(int) % n
    iy = ((Y / metres) % 1.0 * n).astype(int) % n
    return tex[iy, ix]


def ridged(g):
    r = 1 - np.abs(2 * g - 1)
    return r * r


def blur(a, r, it=2):
    a = np.asarray(a, np.float32)
    for _ in range(it):
        a = C._blur(a, r)
    return a


def resample(G, x0, y0, cell, X, Y):
    """Grid G (baris = y naik) di titik dunia (X, Y), bilinear, tepi di-clamp."""
    gy = np.clip((np.asarray(Y) - y0) / cell, 0, G.shape[0] - 1.001)
    gx = np.clip((np.asarray(X) - x0) / cell, 0, G.shape[1] - 1.001)
    i0, j0 = np.floor(gy).astype(int), np.floor(gx).astype(int)
    fy, fx = gy - i0, gx - j0
    return (G[i0, j0] * (1 - fx) + G[i0, j0 + 1] * fx) * (1 - fy) + (G[i0 + 1, j0] * (1 - fx) + G[i0 + 1, j0 + 1] * fx) * fy


def erode(Z, cell, iters=14, K=0.012, m=0.5, seed=0):
    """Erosi sungai sederhana: arah alir D8 -> akumulasi aliran -> pengikisan stream-power (K * A^m * S).
    Menghasilkan jaringan alur bercabang. Kembalikan (Z, A)."""
    offs = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    idx = np.arange(Z.size).reshape(Z.shape)
    A = None
    rng = np.random.default_rng(seed)
    for it in range(iters):
        Zj = Z + rng.normal(0, 0.35, Z.shape)                      # jitter: jalur alir tidak kaku mengikuti grid
        best = np.zeros_like(Z)
        recv = np.full(Z.shape, -1, np.int64)
        for (dy, dx) in offs:
            d = math.hypot(dy, dx) * cell
            Zn = np.roll(np.roll(Zj, -dy, 0), -dx, 1)
            In = np.roll(np.roll(idx, -dy, 0), -dx, 1)
            s = (Zj - Zn) / d
            better = s > best
            best = np.where(better, s, best)
            recv = np.where(better, In, recv)
        recv[0, :] = recv[-1, :] = recv[:, 0] = recv[:, -1] = -1
        order = np.argsort(-Zj, axis=None).tolist()
        rf = recv.ravel().tolist()
        acc = [cell * cell] * Z.size
        for i in order:
            r = rf[i]
            if r >= 0:
                acc[r] += acc[i]
        A = np.array(acc).reshape(Z.shape)
        dz = K * A ** m * np.maximum(best, 0)
        Z = Z - np.minimum(dz, np.maximum(best, 0) * cell * 0.7)
        Z = Z * 0.88 + blur(Z, 1, 1) * 0.12                    # difusi lereng: lembah melebar jadi bentuk V
    return Z, A


FOREST_T = forest_tex(512, 41)
GRASS_T = TR.grass([0.50, 0.55, 0.24], 512, seed=42, dry_amt=0.45)
MEADOW_T = TR.grass(TR.srgb("#7f9a3e"), 512, seed=46, lush=0.8, dry_amt=0.35)
SCRUB_T = TR.grass(TR.srgb("#9c955a"), 512, seed=43, lush=0.5, dry_amt=1.0)
ROCK_T = TR.concrete("#8f877c", 512, seed=44, stain=0.3, speck=0.45)
ROCK2_T = TR.concrete("#5f5952", 512, seed=45, stain=0.3, speck=0.35)
ASH_T = TR.concrete("#b7a581", 512, seed=47, stain=0.15, speck=0.5)


def terrain(key, rx, ry, peaks, seed, cells=72, crater=False, S=1024, tea=None, grid=176, K=0.03, iters=22, rocky=True):
    """Gunung: massif dasar -> erosi sungai (alur bercabang) -> detail. Warna/normal di-bake (proyeksi atas),
    tepi memudar (alpha) ke tanah peta."""
    hmax = max(p[2] for p in peaks)
    F = [TR.fbm(256, seed + k, b, 6) for k, b in enumerate((4, 3, 5, 8, 4, 6, 7))]

    def H0(X, Y):
        X = np.asarray(X, np.float64); Y = np.asarray(Y, np.float64)
        t = np.hypot(X / rx, Y / ry)
        Z = np.zeros_like(X)
        for i, (px, py, hh, r) in enumerate(peaks):
            D = np.hypot(X - px, Y - py) / r
            A = np.arctan2(Y - py, X - px) / (2 * np.pi) + 0.5
            g1 = sample(F[0], A * 4 + i * 0.37, D * 0.5 + i * 0.2) - 0.5          # punggungan besar
            p = np.clip(1 - D, 0, 1)
            prof = 0.6 * p ** 1.0 + 0.4 * p ** 2.0
            zz = hh * prof * (1 + 0.35 * g1 * np.clip(D * 2.5, 0, 1))
            crag = ridged(sample(F[6], X / 70 + i * 0.5, Y / 70)) * np.clip(1 - D / 0.3, 0, 1)
            zz = zz + hh * 0.05 * crag * (1.0 if rocky else 0.0)
            if crater:
                zz = zz - hh * 0.07 * np.clip(1 - D / 0.06, 0, 1) ** 0.7
            Z = np.maximum(Z, zz)
        Z = Z + hmax * 0.08 * (sample(F[2], X / 260, Y / 260) - 0.5) * np.clip(1 - t, 0, 1)
        Z = Z + hmax * 0.05 * (sample(F[5], X / 70, Y / 70) - 0.5) * np.clip(1 - t, 0, 1)   # kekasaran pemecah aliran
        Z = Z + hmax * 0.025 * (sample(F[4], X / 28, Y / 28) - 0.5) * np.clip(1 - t, 0, 1)
        e = np.clip((1 - t) / 0.18, 0, 1)
        return np.maximum(0.0, Z * e * e * (3 - 2 * e))

    # ---- grid erosi
    cell = 2 * max(rx, ry) / grid
    nx, ny = int(2 * rx / cell) + 3, int(2 * ry / cell) + 3
    gx0, gy0 = -rx - cell, -ry - cell
    GXe, GYe = np.meshgrid(gx0 + np.arange(nx) * cell, gy0 + np.arange(ny) * cell)
    Ze, Ae = erode(H0(GXe, GYe), cell, iters=iters, K=K, seed=seed)
    Ze = np.maximum(Ze, 0.0)

    def H(X, Y):
        X = np.asarray(X, np.float64); Y = np.asarray(Y, np.float64)
        t = np.hypot(X / rx, Y / ry)
        z = resample(Ze, gx0, gy0, cell, X, Y)
        e = np.clip((1 - t) / 0.05, 0, 1)
        return z * e + 0.05

    # ---- bake (tampak atas)
    px_m = 2 * rx / S
    j = (np.arange(S) + 0.5) / S
    X = (-rx + j * 2 * rx)[None, :].repeat(S, 0)
    Y = (ry - j * 2 * ry)[:, None].repeat(S, 1)
    Z = blur(H(X, Y), max(1, int(cell / px_m / 2)), 2)              # haluskan faset bilinear dari grid erosi
    Z = Z + (sample(F[5], X / 24, Y / 24) - 0.5) * hmax * 0.004 + (sample(F[4], X / 9, Y / 9) - 0.5) * hmax * 0.002
    Af = np.log10(blur(resample(Ae, gx0, gy0, cell, X, Y), max(1, int(cell / px_m / 3)), 1) + 1.0)   # log luas tangkapan
    dzdx = np.gradient(Z, axis=1) / px_m
    dzdy = -np.gradient(Z, axis=0) / (2 * ry / S)
    nz = 1 / np.sqrt(1 + dzdx ** 2 + dzdy ** 2)
    slope = 1 - nz
    fr = Z / hmax
    t = np.hypot(X / rx, Y / ry)
    N1 = sample(F[2], X / 520, Y / 520)
    N2 = sample(F[3], X / 230, Y / 230)
    N3 = sample(F[6], X / 70, Y / 70)
    a0 = math.log10(cell * cell)
    chan = TR.smooth01(Af, a0 + 1.6, a0 + 2.6)                  # alur (aliran terkumpul)
    river = TR.smooth01(Af, a0 + 2.6, a0 + 3.4)
    Zs = blur(Z, 2)
    ridge = TR.smooth01(Zs - blur(Z, 10), 0.0, 0.004 * hmax)
    sun = np.clip(0.75 + 0.5 * (dzdx * 0.7 + dzdy * 0.3) * nz, 0.5, 1.2)

    rock = np.maximum(TR.smooth01(fr, 0.52 + 0.1 * N2, 0.7), TR.smooth01(slope, 0.45, 0.65) * TR.smooth01(fr, 0.18, 0.36))
    rock = np.clip(rock * (0.6 + 0.6 * ridge) * (1 - 0.5 * chan), 0, 1) * (1.0 if rocky else 0.0)
    ash = (1.0 if rocky else 0.0) * TR.smooth01(fr, 0.28, 0.42) * (1 - TR.smooth01(fr, 0.8, 0.9)) * chan * (1 - rock * 0.6)
    fan = np.maximum(chan * 0.85, river) * TR.smooth01(fr, 0.005, 0.02) * (1 - TR.smooth01(fr, 0.26 + 0.08 * N1, 0.4))
    forest = TR.smooth01(fr, 0.02 + 0.06 * N3, 0.14 + 0.06 * N3) * (1 - TR.smooth01(fr, 0.48 + 0.08 * N2, 0.6)) * TR.smooth01(N1, 0.28, 0.4)
    if not rocky:
        forest = TR.smooth01(fr, 0.08 + 0.15 * N3, 0.3 + 0.15 * N3) * TR.smooth01(N1, 0.25, 0.4)
    forest = np.clip(forest * (1 - 0.8 * fan) * (1 - rock) * (0.7 + 0.5 * (1 - ridge)), 0, 1)
    scrub = TR.smooth01(fr, 0.38, 0.58) * (1 - rock) * (1 - forest)

    col = TR.lerp(tile(GRASS_T["col"], X, Y, 24.0), tile(MEADOW_T["col"], X, Y, 30.0), TR.smooth01(fr, 0.02, 0.1) * (0.6 + 0.4 * ridge))
    col = TR.lerp(col, tile(FOREST_T["col"], X, Y, 70.0), forest)
    col = TR.lerp(col, tile(SCRUB_T["col"], X, Y, 26.0), scrub)
    fan_c = TR.lerp(np.broadcast_to(TR.srgb("#b3b45c"), col.shape), np.broadcast_to(TR.srgb("#ddd38a"), col.shape), river)
    col = TR.lerp(col, fan_c * (0.88 + 0.24 * N3)[..., None], fan * 0.9)
    col = TR.lerp(col, tile(ASH_T["col"], X, Y, 40.0), ash * 0.75)
    strata = 0.5 + 0.5 * np.sin(Z / 6.0 + 3 * N3)
    rock_c = TR.lerp(tile(ROCK2_T["col"], X, Y, 45.0), tile(ROCK_T["col"], X, Y, 45.0),
                     np.clip(TR.smooth01(strata, 0.35, 0.75) * 0.6 + ridge * 0.5, 0, 1))
    rock_c = TR.lerp(rock_c, np.broadcast_to(TR.srgb("#cfc8ba"), col.shape), TR.smooth01(strata, 0.82, 0.95) * ridge * 0.7)
    col = TR.lerp(col, rock_c, rock)
    if tea:
        b0, b1 = tea
        stripes = TR.smooth01(0.5 + 0.5 * np.sin(Z * 2 * np.pi / 2.4), 0.3, 0.6)
        reg = TR.smooth01(fr, b0, b0 + 0.04) * (1 - TR.smooth01(fr, b1 - 0.04, b1)) * TR.smooth01(N2, 0.5, 0.58) \
            * TR.smooth01(-Y / ry, -0.2, 0.15) * (1 - rock) * (1 - fan) * (1 - chan)
        teac = TR.lerp(np.broadcast_to(TR.srgb("#5e5236"), col.shape), np.broadcast_to(TR.srgb("#7aa53c"), col.shape) * (0.85 + 0.3 * N1)[..., None], stripes)
        col = TR.lerp(col, teac, reg * 0.95)
    ao = np.clip(1 + (Zs - blur(Z, 8)) / (hmax * 0.01) * 0.1, 0.75, 1.1)
    col = col * (ao * sun)[..., None]
    a = TR.smooth01(1 - t, 0.0, 0.25)
    detail = (Zs - blur(Z, 8)) / px_m * 0.6 + tile(FOREST_T["height"], X, Y, 70.0) * forest * 0.2 + rock * N3 * 0.4
    m = TR.pbr("M_" + key + "_terrain", {"col": col.astype(np.float32), "rough": np.full((S, S), 0.9, np.float32),
                                         "height": detail.astype(np.float32)}, normal=1.0, relief=1.0)
    rgba = np.concatenate([np.clip(col, 0, 1), a[..., None]], axis=2).astype(np.float32)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tcol = next(l.from_node for l in nt.links if l.to_socket == b.inputs["Base Color"])
    old = tcol.image
    tcol.image = C.image_from_rgba("T_%s_terrain_rgba" % key, rgba)
    bpy.data.images.remove(old)
    nt.links.new(tcol.outputs["Alpha"], b.inputs["Alpha"])

    # ---- mesh grid (hanya sel di dalam elips), UV = proyeksi atas
    col_, mb = new_asset(key, tex_m=100.0)
    cs = 2 * max(rx, ry) / cells
    mx, my = int(2 * rx / cs) + 1, int(2 * ry / cs) + 1
    GX, GY = np.meshgrid(np.linspace(-rx, rx, mx + 1), np.linspace(-ry, ry, my + 1))
    Ze_sharp = Ze
    Ze = blur(Ze, 1, 2)                                         # mesh dihaluskan (anti siluet bergerigi); detail lewat normal map
    GZ = H(GX, GY)
    Ze = Ze_sharp
    inside = np.hypot(GX / rx, GY / ry) <= 1.0
    for jy in range(my):
        for ix in range(mx):
            if not (inside[jy, ix] or inside[jy, ix + 1] or inside[jy + 1, ix] or inside[jy + 1, ix + 1]):
                continue
            idx = [(jy, ix), (jy, ix + 1), (jy + 1, ix + 1), (jy + 1, ix)]
            co = [(float(GX[q]), float(GY[q]), float(GZ[q])) for q in idx]
            uv = [((c[0] + rx) / (2 * rx), (c[1] + ry) / (2 * ry)) for c in co]
            f = mb.face_uv(co, uv, m)
            f.smooth = True
    return done(key, col_, mb, "gunung")


terrain("gunung_a", 380, 380, [(0, 0, 330, 380)], seed=101, cells=110, crater=True, S=2048, tea=(0.12, 0.3))
terrain("gunung_b", 520, 300, [(-150, 20, 280, 330), (190, -10, 220, 300), (40, 70, 175, 250)], seed=102, cells=120, S=2048,
        tea=(0.1, 0.26), grid=200)
terrain("bukit_a", 120, 95, [(0, 0, 40, 120), (40, 20, 30, 70)], seed=103, cells=44, S=1024, tea=(0.12, 0.6), grid=96, K=0.012, iters=12, rocky=False)



# ================================================================== OLAHRAGA
# ---- voli (sumbu panjang Y)
col, mb = new_asset("lapangan_voli_a")
mb.box(-6.5, -11, 0, 6.5, 11, 0.06, M["clay"])
rect_line(mb, -4.5, -9, 4.5, 9, 0.05, 0.062, M["line"])
for yy in (0.0, -3.0, 3.0):
    poly_line(mb, [(-4.5, yy), (4.5, yy)], 0.05, 0.062, M["line"])
for sx in (-5.2, 5.2):
    mb.box(sx - 0.06, -0.06, 0.06, sx + 0.06, 0.06, 2.55, M["steel"])
mb.box(-5.1, -0.01, 1.55, 5.1, 0.01, 2.43, M["net"], sides="-y+y", top=False)
mb.box(-5.1, -0.025, 2.37, 5.1, 0.025, 2.45, M["white"])
bench(mb, 5.9, -5, 90)
bench(mb, 5.9, 5, 90)
done("lapangan_voli_a", col, mb, "olahraga")

# ---- basket
col, mb = new_asset("lapangan_basket_a")
mb.box(-8.5, -16, 0, 8.5, 16, 0.1, M["conc"])
mb.box(-7.5, -14, 0.1, 7.5, 14, 0.102, M["court_g"], sides="")
for s in (-1, 1):
    y0, y1 = sorted((s * 14, s * 8.2))
    mb.box(-2.45, y0, 0.102, 2.45, y1, 0.103, M["court_r"], sides="")
    poly_line(mb, arc(0, s * 8.2, 1.8, 0, 2 * math.pi, 20), 0.05, 0.105, M["line"])
    a0, a1 = (math.pi + 0.21, 2 * math.pi - 0.21) if s > 0 else (0.21, math.pi - 0.21)
    pts = [(6.6, s * 14)] + arc(0, s * 12.4, 6.75, a0, a1, 18)[::(1 if s < 0 else -1)] + [(-6.6, s * 14)]
    if s > 0:
        pts = [(-6.6, 14)] + arc(0, 12.4, 6.75, a0, a1, 18) + [(6.6, 14)]
    poly_line(mb, pts, 0.05, 0.105, M["line"])
    py = s * 15.2
    mb.box(-0.1, py - 0.1, 0.1, 0.1, py + 0.1, 3.4, M["steel_dk"])
    mb.box(-0.06, min(py, s * 14.0), 3.15, 0.06, max(py, s * 14.0), 3.27, M["steel_dk"])
    mb.box(-0.9, s * 13.95 - 0.03, 2.9, 0.9, s * 13.95 + 0.03, 3.95, M["white"])
    mb.box(-0.3, s * 13.95 - 0.04, 3.05, 0.3, s * 13.95 + 0.04, 3.5, M["red"], sides="-y+y", top=False)
    mb.cyl(0.23, 3.02, 3.06, M["orange"], seg=12, M=T(0, s * 13.6, 0), top=False)
rect_line(mb, -7.5, -14, 7.5, 14, 0.05, 0.105, M["line"])
poly_line(mb, [(-7.5, 0), (7.5, 0)], 0.05, 0.105, M["line"])
poly_line(mb, arc(0, 0, 1.8, 0, 2 * math.pi, 20), 0.05, 0.105, M["line"])
for py in (-9, 0, 9):
    bench(mb, 8.0, py, 90)
done("lapangan_basket_a", col, mb, "olahraga")

# ---- futsal berpagar kawat
col, mb = new_asset("lapangan_futsal_a")
mb.box(-11, -21, 0, 11, 21, 0.1, M["conc_dk"])
for i in range(10):
    y0 = -20 + i * 4
    mb.box(-10.5, y0, 0.1, 10.5, y0 + 4, 0.102, M["turf_a"] if i % 2 == 0 else M["turf_b"], sides="")
rect_line(mb, -9.5, -19, 9.5, 19, 0.08, 0.105, M["line"])
poly_line(mb, [(-9.5, 0), (9.5, 0)], 0.08, 0.105, M["line"])
poly_line(mb, arc(0, 0, 3, 0, 2 * math.pi, 24), 0.08, 0.105, M["line"])
for s in (-1, 1):
    poly_line(mb, arc(0, s * 19, 6, math.pi if s > 0 else 0, 2 * math.pi if s > 0 else math.pi, 16), 0.08, 0.105, M["line"])
    gy = s * 19
    for gx in (-1.5, 1.5):
        mb.box(gx - 0.05, gy - 0.05, 0.1, gx + 0.05, gy + 0.05, 2.1, M["white"])
    mb.box(-1.55, gy - 0.05, 2.05, 1.55, gy + 0.05, 2.15, M["white"])
    yb0, yb1 = sorted((gy, gy + s * 1.0))
    mb.box(-1.5, yb0, 0.1, 1.5, yb1, 2.05, M["net"], sides="-x+x" + ("+y" if s > 0 else "-y"))
fx, fy = 10.8, 20.8
pp = [(x, y) for x in np.arange(-fx, fx + 0.01, fx / 3) for y in (-fy, fy)] + [(x, y) for y in np.arange(-fy, fy + 0.01, fy / 5) for x in (-fx, fx)]
posts(mb, pp, 0.1, 0.1, 4.5, M["steel_dk"])
for (a, b) in (((-fx, -fy), (fx, -fy)), ((fx, -fy), (fx, fy)), ((fx, fy), (-fx, fy)), ((-fx, fy), (-fx, -fy))):
    beam(mb, (a[0], a[1], 4.45), (b[0], b[1], 4.45), 0.08, M["steel_dk"])
    beam(mb, (a[0], a[1], 1.2), (b[0], b[1], 1.2), 0.06, M["steel_dk"])
    mb.face([(a[0], a[1], 0.1), (b[0], b[1], 0.1), (b[0], b[1], 4.45), (a[0], a[1], 4.45)], M["fence_net"])
done("lapangan_futsal_a", col, mb, "olahraga")

# ---- gazebo pingpong
col, mb = new_asset("pingpong_a")
mb.box(-3.8, -3.2, 0, 3.8, 3.2, 0.15, M["paving"])
posts(mb, [(-3.3, -2.7), (3.3, -2.7), (3.3, 2.7), (-3.3, 2.7)], 0.18, 0.15, 2.7, M["wood"])
mb.box(-3.6, -3.0, 2.7, 3.6, 3.0, 2.82, M["wood"], bottom=True)
hip_roof(mb, -4.0, -3.4, 4.0, 3.4, 2.82, 4.0, M["tile_red"], ridge=1.6)
mb.box(-1.37, -0.76, 0.72, 1.37, 0.76, 0.78, M["blue"], bottom=True)
rect_line(mb, -1.35, -0.74, 1.35, 0.74, 0.03, 0.781, M["line"])
poly_line(mb, [(-1.35, 0), (1.35, 0)], 0.02, 0.781, M["line"])
mb.box(-0.01, -0.85, 0.78, 0.01, 0.85, 0.93, M["net"], sides="-x+x", top=True)
for sx in (-1.1, 1.1):
    for sy in (-0.6, 0.6):
        mb.box(sx - 0.03, sy - 0.03, 0.15, sx + 0.03, sy + 0.03, 0.72, M["steel_dk"])
bench(mb, 0, 2.6, 0)
done("pingpong_a", col, mb, "olahraga")

# ---- GOR (gedung olahraga), sumbu panjang Y, depan -Y
col, mb = new_asset("gor_a")
mb.box(-19, -31, 0, 19, 26, 0.2, M["conc"])
mb.box(-17, -24, 0.2, 17, 24, 8.0, M["wall"])
mb.box(-17.05, -24.05, 0.2, 17.05, 24.05, 1.2, M["conc_dk"], top=False)
for s in (-1, 1):
    for y in np.arange(-21, 22, 6.0):
        mb.box(s * 17.02 - 0.02, y - 2.2, 5.0, s * 17.02 + 0.02, y + 2.2, 7.2, M["glass"], sides="-x+x", top=False)
N = 12
AR = [(-17.8 * math.cos(math.pi * i / N), 8.0 + 5.0 * math.sin(math.pi * i / N)) for i in range(N + 1)]
for i in range(N):
    (x0, z0), (x1, z1) = AR[i], AR[i + 1]
    f = mb.face([(x0, -24.8, z0), (x1, -24.8, z1), (x1, 24.8, z1), (x0, 24.8, z0)], M["roof_blue"])
for yy, rev in ((-24.0, True), (24.0, False)):
    pts = [(x * 17 / 17.8, yy, z) for (x, z) in AR]
    mb.face(pts[::-1] if rev else pts, M["wall"])
mb.box(-5.2, -24.3, 8.3, 5.2, -24.0, 11.2, M["sign"])
mb.add_mesh(C.text_mesh("GOR", size=2.6, extrude=0.08, name="t_gor"), M["sign_txt"], M=T(0, -24.38, 9.75) @ RX(90))
mb.box(-4.5, -24.04, 0.2, 4.5, -24.0, 4.0, M["glass"], sides="-y", top=False)
mb.box(-6, -29, 4.2, 6, -24, 4.45, M["roof_blue"], bottom=True)
posts(mb, [(-5.6, -28.6), (5.6, -28.6)], 0.25, 0.2, 4.2, M["white"])
for x in (-15, -11, -7, 7, 11, 15):
    mb.box(x - 1.2, -30.6, 0.2, x + 1.2, -25.6, 0.205, M["line"], sides="")
done("gor_a", col, mb, "olahraga")

# ---- taman bermain
col, mb = new_asset("taman_bermain_a")
mb.box(-8, -7, 0, 8, 7, 0.12, M["paving"])
mb.box(-7.5, -6.5, 0.12, 0.5, 6.5, 0.14, M["rubber"], sides="")
mb.box(1.0, -6.5, 0.12, 7.5, 1.0, 0.16, M["sand"], sides="")
for fxp in (-6.5, -1.5):                                        # ayunan: rangka A
    for sy in (-0.9, 0.9):
        beam(mb, (fxp, 2.0 + sy, 0.14), (fxp, 2.0, 2.6), 0.1, M["red"])
beam(mb, (-6.5, 2.0, 2.6), (-1.5, 2.0, 2.6), 0.12, M["yellow"])
for sxp in (-5.3, -4.0, -2.7):
    for dx in (-0.22, 0.22):
        mb.box(sxp + dx - 0.015, 1.985, 0.6, sxp + dx + 0.015, 2.015, 2.6, M["steel"])
    mb.box(sxp - 0.28, 1.85, 0.55, sxp + 0.28, 2.15, 0.62, M["blue"], bottom=True)
posts(mb, [(-5.5, -4.5), (-4.3, -4.5), (-4.3, -3.3), (-5.5, -3.3)], 0.1, 0.14, 3.0, M["blue"])   # perosotan
mb.box(-5.6, -4.6, 1.6, -4.2, -3.2, 1.72, M["yellow"], bottom=True)
mb.cyl(1.05, 3.0, 3.9, M["red"], seg=8, M=T(-4.9, -3.9, 0), r_top=0.0)
for k in range(6):
    mb.box(-5.6 + 0.02, -3.2 + 0.0, 0.3 + k * 0.25, -4.2 - 0.02, -3.15, 0.34 + k * 0.25, M["steel"])
mb.face([(-4.2, -4.5, 1.65), (-1.0, -4.5, 0.2), (-1.0, -3.3, 0.2), (-4.2, -3.3, 1.65)], M["yellow"])
for sy in (-4.5, -3.3):
    mb.face([(-4.2, sy, 1.65), (-1.0, sy, 0.2), (-1.0, sy, 0.5), (-4.2, sy, 1.95)], M["red"])
mb.box(3.9, 3.5, 0.14, 4.3, 3.9, 0.55, M["steel_dk"])               # jungkat-jungkit
mb.box(1.6, 3.55, 0.5, 6.6, 3.85, 0.58, M["orange"], M=T(4.1, 3.7, 0.55) @ RY(9) @ T(-4.1, -3.7, -0.55), bottom=True)
for hx in (1.8, 6.4):
    mb.box(hx - 0.05, 3.65, 0.6, hx + 0.05, 3.75, 0.95, M["steel_dk"], M=T(4.1, 3.7, 0.55) @ RY(9) @ T(-4.1, -3.7, -0.55))
mb.blob((4.2, -3.0, 0.3), 0.9, M["sand"], subdiv=1, jitter=0.1, squash=0.35, seed=5)
bench(mb, 6.5, 6.3, 0); bench(mb, -7.3, 4.5, 90)
posts(mb, [(x, y) for x in np.arange(-8, 8.01, 2.0) for y in (-7, 7)] + [(x, y) for y in np.arange(-5, 5.01, 2.0) for x in (-8, 8)],
      0.08, 0.12, 0.9, M["white"])
done("taman_bermain_a", col, mb, "olahraga")

# ---- taman kota / alun-alun
col, mb = new_asset("taman_kota_a")
mb.box(-22, -22, 0, 22, 22, 0.15, M["grass"])
ring(mb, 0, 0, 13.5, 16.5, 0.16, M["paving"], seg=40)
for a in (0, 90, 180, 270):
    Mx = RZ(a)
    mb.box(16.4, -1.6, 0.15, 22, 1.6, 0.16, M["paving"], M=Mx, sides="")
    mb.box(6.0, -1.3, 0.15, 13.6, 1.3, 0.16, M["paving"], M=Mx, sides="")
disk(mb, 0, 0, 6.2, 0.16, M["paving"], seg=32)
mb.cyl(4.0, 0.16, 0.7, M["conc"], seg=24, top=False)
mb.cyl(3.6, 0.16, 0.7, M["conc"], seg=24, top=False)
ring(mb, 0, 0, 3.6, 4.0, 0.7, M["conc"], seg=24)
disk(mb, 0, 0, 3.6, 0.55, M["fountain"], seg=24)
mb.cyl(0.45, 0.55, 1.9, M["conc"], seg=10)
mb.cyl(1.5, 1.9, 2.15, M["conc"], seg=16, r_top=1.6, top=False)
disk(mb, 0, 0, 1.5, 2.1, M["fountain"], seg=16)
mb.cyl(0.12, 2.1, 2.9, M["fountain"], seg=8, r_top=0.03)
rng = random.Random(7)
for q in range(4):                                             # bedeng bunga di 4 kuadran
    a = math.radians(45 + 90 * q)
    cx, cy = math.cos(a) * 9.6, math.sin(a) * 9.6
    mb.cyl(2.4, 0.15, 0.45, M["conc"], seg=14, M=T(cx, cy, 0), top=False)
    disk(mb, cx, cy, 2.4, 0.42, M["soil"], seg=14)
    for k in range(6):
        b = 2 * math.pi * k / 6 + rng.uniform(-0.2, 0.2)
        r = rng.uniform(0.6, 1.6)
        mb.blob((cx + math.cos(b) * r, cy + math.sin(b) * r, 0.6), rng.uniform(0.45, 0.65),
                M["pink"] if (k + q) % 3 else M["flower_y"], subdiv=1, jitter=0.15, squash=0.7, seed=k + q * 10)
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    bench(mb, math.cos(a) * 17.3, math.sin(a) * 17.3, math.degrees(a) + 90)
    lamp(mb, math.cos(a + 0.2) * 17.6, math.sin(a + 0.2) * 17.6)
done("taman_kota_a", col, mb, "olahraga")

# ---- kolam renang umum
col, mb = new_asset("kolam_renang_a")
PX0, PX1, PY0, PY1 = -12.5, 12.5, -2.0, 10.0
for (a, b, c, d) in ((-16, -10, 16, PY0), (-16, PY1, 16, 13), (-16, PY0, PX0, PY1), (PX1, PY0, 16, PY1)):
    mb.box(a, b, 0, c, d, 0.4, M["deck"])
mb.box(PX0, PY0, 0.0, PX1, PY1, 0.05, M["pool_tile"], sides="", top=True)
for (a, b, c, d, s) in ((PX0, PY0, PX1, PY0, "+y"), (PX0, PY1, PX1, PY1, "-y"), (PX0, PY0, PX0, PY1, "+x"), (PX1, PY0, PX1, PY1, "-x")):
    pass
mb.face([(PX0, PY0, 0.05), (PX0, PY0, 0.4), (PX1, PY0, 0.4), (PX1, PY0, 0.05)], M["pool_tile"])
mb.face([(PX1, PY1, 0.05), (PX1, PY1, 0.4), (PX0, PY1, 0.4), (PX0, PY1, 0.05)], M["pool_tile"])
mb.face([(PX0, PY1, 0.05), (PX0, PY1, 0.4), (PX0, PY0, 0.4), (PX0, PY0, 0.05)], M["pool_tile"])
mb.face([(PX1, PY0, 0.05), (PX1, PY0, 0.4), (PX1, PY1, 0.4), (PX1, PY1, 0.05)], M["pool_tile"])
for k in range(1, 6):
    y = PY0 + k * 2.0
    mb.box(PX0 + 1.5, y - 0.12, 0.05, PX1 - 1.5, y + 0.12, 0.06, M["pool_lane"], sides="")
    for x in np.arange(PX0 + 0.4, PX1 - 0.2, 0.8):
        mb.box(x, y - 0.05, 0.3, x + 0.4, y + 0.05, 0.36, M["red"] if int((x - PX0) / 0.8) % 2 else M["white"], bottom=True)
mb.face([(PX0, PY0, 0.3), (PX1, PY0, 0.3), (PX1, PY1, 0.3), (PX0, PY1, 0.3)], M["pool_water"])
mb.box(-15, -9.5, 0.4, -3, -5, 3.4, M["wall"])
mb.box(-15.4, -9.9, 3.4, -2.6, -4.6, 3.6, M["red"], bottom=True)
mb.box(-11, -9.52, 0.4, -9, -9.5, 2.6, M["dark"], sides="-y", top=False)
mb.box(-7, -9.52, 0.4, -5, -9.5, 2.6, M["dark"], sides="-y", top=False)
for (ux, uy, cm) in ((3, -6.5, M["orange"]), (8, -6.5, M["blue"]), (13, -6.5, M["orange"]), (-14, 11.6, M["blue"])):
    mb.box(ux - 0.04, uy - 0.04, 0.4, ux + 0.04, uy + 0.04, 2.6, M["white"])
    mb.cyl(1.5, 2.3, 2.85, cm, seg=8, M=T(ux, uy, 0), r_top=0.05, bottom=True)
    mb.box(ux - 0.9, uy + 0.6, 0.4, ux + 0.9, uy + 1.2, 0.7, M["white"])
for lx in (PX0 + 1.0, PX1 - 1.0):
    for dx in (-0.3, 0.3):
        mb.box(lx + dx - 0.03, PY1 - 0.2, 0.4, lx + dx + 0.03, PY1 + 0.0, 1.3, M["steel"])
done("kolam_renang_a", col, mb, "olahraga")


# ================================================================== PRODUKTIF
# ---- kebun sayur
col, mb = new_asset("kebun_sayur_a")
mb.box(-9, -7, 0, 9, 7, 0.08, M["soil"])
VEG = [M["veg"], M["veg_chili"], M["veg"], M["veg_egg"], M["veg"], M["veg_chili"]]
for i in range(6):
    x0 = -8.4 + i * 2.1
    mb.box(x0, -6.4, 0.08, x0 + 1.3, 4.0, 0.3, M["soil"])
    mb.box(x0 + 0.1, -6.3, 0.3, x0 + 1.2, 3.9, 0.48, VEG[i])
saung(mb, 6.0, 5.2, 0.75)
mb.cyl(0.4, 0.08, 1.0, M["blue"], seg=10, M=T(3.8, 5.4, 0))
mb.cyl(0.4, 0.08, 1.0, M["blue"], seg=10, M=T(3.8, 6.3, 0))
done("kebun_sayur_a", col, mb, "produktif")

# ---- tambak ikan + kincir
col, mb = new_asset("tambak_a")
mb.box(-22, -15, 0, 22, 15, 0.05, M["soil"])
ponds = [(-21, -14, -1, -0.8), (1, -14, 21, -0.8), (-21, 0.8, -1, 14), (1, 0.8, 21, 14)]
for (a, b, c, d) in ponds:
    mb.face([(a, b, 0.35), (c, b, 0.35), (c, d, 0.35), (a, d, 0.35)], M["pond"])
    cx, cy = (a + c) / 2, (b + d) / 2
    mb.box(cx - 1.6, cy - 0.12, 0.62, cx + 1.6, cy + 0.12, 0.72, M["steel"])
    for sx in (-1.6, 1.6):
        mb.box(cx + sx - 0.25, cy - 0.35, 0.3, cx + sx + 0.25, cy + 0.35, 0.6, M["blue"])
    for sx in (-0.8, 0.8):
        for k in range(6):
            mb.box(-0.05, -0.04, 0.0, 0.05, 0.04, 0.42, M["yellow"], M=T(cx + sx, cy, 0.67) @ RX(k * 30) @ T(0, 0, -0.42) )
    mb.cyl(0.9, 0.351, 0.352, M["white"], seg=10, M=T(cx - 0.8, cy - 0.9, 0), top=True)
    mb.cyl(0.9, 0.351, 0.352, M["white"], seg=10, M=T(cx + 0.8, cy + 0.9, 0), top=True)
DK = 0.8                                                        # pematang
for (a, b, c, d) in ((-22, -15, 22, -14), (-22, 14, 22, 15), (-22, -15, -21, 15), (21, -15, 22, 15), (-22, -0.8, 22, 0.8), (-1, -15, 1, 15)):
    mb.box(a, b, 0.05, c, d, DK, M["soil"])
for (a, b, c, d) in ponds:
    for (p, q, r, s) in (((a, b), (c, b), (c, b), (a, b)),):
        pass
saung(mb, 0, 0, 0.9, 45)
done("tambak_a", col, mb, "produktif")

# ---- penggilingan padi + lantai jemur
col, mb = new_asset("penggilingan_padi_a")
mb.box(-12, -14, 0, 12, 6, 0.12, M["conc"])
mb.box(-8, -1, 0.12, 8, 6, 5.0, M["wall"])
mb.box(-3, -1.03, 0.12, 3, -1.0, 4.0, M["dark"], sides="-y", top=False)
gable_roof(mb, -8.6, -1.8, 8.6, 6.8, 5.0, 7.4, M["zinc"], M["wall"])
mb.cyl(0.35, 5.0, 10.0, M["steel"], seg=8, M=T(6.2, 4.5, 0))
mb.box(-1.5, 1.5, 0.12, 1.5, 4.0, 2.6, M["steel_dk"])
for k, (x, y, w, h) in enumerate(((-10.5, -12.8, 6.5, 4.8), (-2.8, -12.8, 6.5, 4.8), (5.0, -12.8, 6.0, 4.8), (-10.5, -7.2, 9.0, 4.5), (0.5, -7.2, 10.0, 4.5))):
    mb.box(x, y, 0.12, x + w, y + h, 0.16, M["gabah"], sides="")
for k in range(9):
    sx, sy = 8.8 + (k % 3) * 0.75, -1.8 - (k // 3) * 0.55
    mb.box(sx - 0.34, sy - 0.24, 0.12, sx + 0.34, sy + 0.24, 0.52, M["sack"])
for k in range(4):
    sx = 8.8 + (k % 2) * 0.75
    mb.box(sx - 0.34, -2.0 - (k // 2) * 0.55 - 0.24, 0.52, sx + 0.34, -2.0 - (k // 2) * 0.55 + 0.24, 0.92, M["sack"])
done("penggilingan_padi_a", col, mb, "produktif")

# ---- bengkel motor
col, mb = new_asset("bengkel_a")
mb.box(-4.5, -4.5, 0, 4.5, 3.5, 0.12, M["conc_dk"])
mb.box(-4.0, 3.0, 0.12, 4.0, 3.3, 3.6, M["wall"])
for sx in (-4.0, 3.7):
    mb.box(sx, -2.5, 0.12, sx + 0.3, 3.3, 3.6, M["wall"])
mb.box(-4.2, -2.8, 3.6, 4.2, 3.5, 3.85, M["conc"], bottom=True)
mb.box(-3.7, -2.55, 3.1, 3.7, -2.5, 3.6, M["steel"], sides="-y")
mb.box(-4.2, -2.95, 3.85, 4.2, -2.75, 5.0, M["red"])
mb.add_mesh(C.text_mesh("BENGKEL", size=0.8, extrude=0.03, name="t_bkl"), M["sign_txt"], M=T(0, -2.99, 4.42) @ RX(90))
mb.box(-3.5, 2.2, 0.12, -0.5, 2.9, 1.0, M["steel_dk"])
for k in range(5):
    mb.cyl(0.32, 0.12 + k * 0.16, 0.26 + k * 0.16, M["tire"], seg=10, M=T(2.9, -3.6, 0))
    if k < 3:
        mb.cyl(0.32, 0.12 + k * 0.16, 0.26 + k * 0.16, M["tire"], seg=10, M=T(3.65, -3.6, 0))
mb.cyl(0.3, 0.12, 1.0, M["blue"], seg=10, M=T(-3.6, -3.7, 0))
done("bengkel_a", col, mb, "produktif")

# ---- SPBU (merek fiktif, warna teal-oranye)
col, mb = new_asset("spbu_a")
mb.box(-17, -13, 0, 17, 13, 0.12, M["conc"])
mb.box(-10, -7, 5.2, 10, 4, 5.6, M["white"], bottom=True)
mb.box(-10.05, -7.05, 5.6, 10.05, 4.05, 6.4, M["teal"])
mb.box(-10.07, -7.07, 5.6, 10.07, 4.07, 5.8, M["orange"], top=False)
mb.add_mesh(C.text_mesh("NUSA", size=0.6, extrude=0.03, name="t_spbu"), M["sign_txt"], M=T(0, -7.1, 6.05) @ RX(90))
posts(mb, [(-6, -1.5), (0, -1.5), (6, -1.5)], 0.45, 0.12, 5.2, M["white"])
for x in (-6, 0, 6):
    mb.box(x - 0.6, -4.5, 0.12, x + 0.6, 1.5, 0.3, M["conc_dk"])
    for y in (-3.4, 0.4):
        mb.box(x - 0.35, y - 0.3, 0.3, x + 0.35, y + 0.3, 2.0, M["teal"])
        mb.box(x - 0.36, y - 0.31, 1.2, x + 0.36, y + 0.31, 1.7, M["white"], top=False)
for (a, b) in ((-12, -12), (-12, 12), (12, -12)):
    pass
mb.box(-15, 6.5, 0.12, -3, 12, 3.6, M["wall"])
mb.box(-15.3, 6.2, 3.6, -2.7, 12.3, 3.85, M["teal"], bottom=True)
mb.box(-14, 6.48, 0.12, -6, 6.5, 2.8, M["glass"], sides="-y", top=False)
mb.box(14.6, -12.4, 0.12, 15.0, -12.0, 7.5, M["steel_dk"])
mb.box(13.8, -12.6, 5.0, 15.8, -11.8, 8.2, M["teal"])
mb.box(14.0, -12.62, 5.3, 15.6, -12.6, 7.0, M["white"], sides="-y", top=False)
mb.box(-17, -13, 0.12, 17, -12.85, 0.125, M["yellow"], sides="")
done("spbu_a", col, mb, "produktif")

# ---- menara air
col, mb = new_asset("menara_air_a")
mb.box(-2.4, -2.4, 0, 2.4, 2.4, 0.3, M["conc_dk"])
for (x, y) in ((-1.7, -1.7), (1.7, -1.7), (1.7, 1.7), (-1.7, 1.7)):
    beam(mb, (x, y, 0.3), (x * 0.8, y * 0.8, 10.0), 0.22, M["steel"])
for z in (3.5, 6.8):
    k = 1 - (z / 10.0) * 0.2
    for (a, b) in (((-1.7, -1.7), (1.7, -1.7)), ((1.7, -1.7), (1.7, 1.7)), ((1.7, 1.7), (-1.7, 1.7)), ((-1.7, 1.7), (-1.7, -1.7))):
        beam(mb, (a[0] * k, a[1] * k, z), (b[0] * k, b[1] * k, z), 0.1, M["steel"])
mb.box(-2.3, -2.3, 10.0, 2.3, 2.3, 10.25, M["steel_dk"], bottom=True)
mb.cyl(2.1, 10.25, 13.4, M["blue"], seg=16, bottom=False)
mb.cyl(2.15, 13.4, 14.3, M["zinc"], seg=16, r_top=0.15)
for k in range(28):
    mb.box(-0.25, -2.45, 0.6 + k * 0.5, 0.25, -2.4, 0.65 + k * 0.5, M["steel"])
done("menara_air_a", col, mb, "produktif")

# ---- kandang sapi + paddock
col, mb = new_asset("kandang_sapi_a")
mb.box(-7.5, 0, 0, 7.5, 8, 0.2, M["conc_dk"])
posts(mb, [(x, y) for x in (-7, -3.5, 0, 3.5, 7) for y in (0.4, 7.6)], 0.22, 0.2, 3.2, M["wood"])
mb.box(-7.2, 7.4, 0.2, 7.2, 7.6, 1.4, M["wood"])
for sx in (-7.2, 7.0):
    mb.box(sx, 0.4, 0.2, sx + 0.2, 7.6, 1.4, M["wood"])
gable_roof(mb, -7.9, -0.6, 7.9, 8.6, 3.2, 4.7, M["zinc"], M["wood"])
mb.box(-6.5, 6.5, 0.2, 6.5, 7.2, 0.75, M["conc"])
mb.box(-6.4, 6.6, 0.75, 6.4, 7.1, 0.8, M["hay"], sides="")
fpts = [(x, -10.0) for x in np.arange(-7.5, 7.51, 2.5)] + [(x, -0.2) for x in (-7.5, 7.5)] + [(x, y) for y in np.arange(-7.5, -0.1, 2.5) for x in (-7.5, 7.5)]
posts(mb, fpts, 0.14, 0, 1.3, M["wood"])
for z in (0.6, 1.1):
    for (a, b) in (((-7.5, -10), (7.5, -10)), ((-7.5, -10), (-7.5, -0.2)), ((7.5, -10), (7.5, -0.2))):
        beam(mb, (a[0], a[1], z), (b[0], b[1], z), 0.08, M["wood"])
for (x, y) in ((9.5, 2.0), (9.8, 4.6), (11.6, 3.2)):
    mb.cyl(0.8, 0.0, 1.2, M["hay"], seg=10, M=T(x, y, 0), mtop=M["hay"])
done("kandang_sapi_a", col, mb, "produktif")

# ---- jemuran kerupuk (UMKM)
col, mb = new_asset("jemuran_kerupuk_a")
mb.box(-7, -5, 0, 7, 5, 0.05, M["sand"])
for i in range(5):
    x0 = -6.3 + (i % 3) * 4.3
    y0 = -3.8 if i < 3 else 0.6
    if i >= 3:
        x0 = -6.3 + (i - 3) * 4.3
    posts(mb, [(x0 + 0.1, y0 + 0.1), (x0 + 3.3, y0 + 0.1), (x0 + 3.3, y0 + 1.5), (x0 + 0.1, y0 + 1.5)], 0.08, 0.05, 0.85, M["bamboo"])
    mb.box(x0, y0, 0.85, x0 + 3.4, y0 + 1.6, 0.9, M["krupuk"], bottom=True)
mb.box(2.6, 0.6, 0.05, 6.6, 4.4, 0.06, M["conc"], sides="")
posts(mb, [(2.7, 0.7), (6.5, 0.7), (6.5, 4.3), (2.7, 4.3)], 0.1, 0.05, 2.5, M["bamboo"])
mb.face([(2.4, 0.4, 2.3), (6.8, 0.4, 2.3), (6.8, 4.6, 2.8), (2.4, 4.6, 2.8)], M["blue"])
mb.box(3.4, 2.0, 0.05, 5.8, 3.0, 0.8, M["wood"])
for k in range(4):
    mb.cyl(0.32, 0.05, 0.4, M["bamboo"], seg=10, M=T(3.3 + k * 0.8, 1.3, 0), top=True)
done("jemuran_kerupuk_a", col, mb, "produktif")

# ---- saung (pondok sawah)
col, mb = new_asset("saung_a")
saung(mb, 0, 0, 1.0)
done("saung_a", col, mb, "produktif")

# ---- traktor tangan
col, mb = new_asset("traktor_tangan_a")
mb.box(-0.4, -0.5, 0.55, 0.4, 0.5, 1.05, M["red"])
mb.box(-0.3, 0.5, 0.6, 0.3, 0.9, 0.95, M["steel_dk"])
mb.cyl(0.12, 1.05, 1.35, M["steel_dk"], seg=8, M=T(0, 0.2, 0))
for sx in (-0.55, 0.55):
    mb.cyl(0.55, -0.12, 0.12, M["tire"], seg=12, M=T(sx, -0.2, 0.55) @ RY(90), top=True, bottom=True)
for sx in (-0.3, 0.3):
    beam(mb, (sx, 0.8, 0.85), (sx * 1.6, 2.4, 1.05), 0.06, M["steel_dk"])
beam(mb, (-0.5, 2.4, 1.05), (0.5, 2.4, 1.05), 0.06, M["dark"])
done("traktor_tangan_a", col, mb, "produktif")


# ================================================================== HIDUP: layangan & bianglala
def kite(key, ca, cb, tail_m, h=26.0, off=(5.0, -9.0)):
    col, mb = new_asset(key)
    kx, ky = off
    Mk = T(kx, ky, h) @ RZ(20) @ RX(62)
    pts = [(0, 1.1, 0), (0.75, 0, 0), (0, -0.9, 0), (-0.75, 0, 0)]
    c = (0, 0, 0)
    W = [Mk @ Vector(p) for p in pts]
    Cc = Mk @ Vector(c)
    for i in range(4):
        mb.face([tuple(Cc), tuple(W[i]), tuple(W[(i + 1) % 4])], ca if i % 2 == 0 else cb)
    beam(mb, tuple(W[0]), tuple(W[2]), 0.03, M["bamboo"])
    beam(mb, tuple(W[1]), tuple(W[3]), 0.03, M["bamboo"])
    p = W[2]
    for k in range(6):                                          # ekor zig-zag
        q = p + Vector((0.25 * (1 if k % 2 else -1), -0.15, -0.55))
        beam(mb, tuple(p), tuple(q), 0.12, tail_m)
        p = q
    beam(mb, (0, 0, 1.0), tuple(Cc), 0.025, M["string"])
    mb.box(-0.12, -0.12, 0, 0.12, 0.12, 0.02, M["string"])
    done(key, col, mb, "hidup")


kite("layangan_a", M["kite_a"], M["kite_b"], M["kite_b"])
kite("layangan_b", M["kite_c"], M["white"], M["kite_d"], h=22.0, off=(-6.0, -7.0))

col, mb = new_asset("bianglala_a")
mb.box(-6, -3.5, 0, 6, 3.5, 0.3, M["conc"])
HZ, RR = 8.6, 7.0
for sy in (-1.3, 1.3):
    for sx in (-4.2, 4.2):
        beam(mb, (sx, sy * 1.4, 0.3), (0, sy, HZ), 0.28, M["white"])
mb.cyl(0.35, -1.4, 1.4, M["steel_dk"], seg=10, M=T(0, 0, HZ) @ RX(90), top=True, bottom=True)
NS = 20
for sy in (-0.9, 0.9):
    P = [(RR * math.cos(2 * math.pi * i / NS), sy, HZ + RR * math.sin(2 * math.pi * i / NS)) for i in range(NS)]
    for i in range(NS):
        beam(mb, P[i], P[(i + 1) % NS], 0.16, M["red"])
        if i % 2 == 0:
            beam(mb, (0, sy, HZ), P[i], 0.08, M["white"])
        mb.box(P[i][0] - 0.08, sy - 0.08, P[i][2] - 0.08, P[i][0] + 0.08, sy + 0.08, P[i][2] + 0.08, M["bulb"])
GC_ = [M["kite_b"], M["kite_c"], M["kite_d"], M["orange"], M["kite_a"]]
for i in range(10):
    a = 2 * math.pi * i / 10 + 0.15
    gx, gz = RR * math.cos(a), HZ + RR * math.sin(a)
    beam(mb, (gx, -0.9, gz), (gx, 0.9, gz), 0.08, M["steel"])
    mb.box(gx - 0.55, -0.6, gz - 1.5, gx + 0.55, 0.6, gz - 0.55, GC_[i % 5])
    mb.box(gx - 0.65, -0.7, gz - 0.55, gx + 0.65, 0.7, gz - 0.4, M["white"], bottom=True)
    mb.box(gx - 0.05, -0.05, gz - 0.4, gx + 0.05, 0.05, gz, M["steel"])
mb.box(4.0, -3.4, 0.3, 5.8, -1.8, 2.4, M["kite_b"])
mb.box(3.8, -3.6, 2.4, 6.0, -1.6, 2.6, M["red"], bottom=True)
done("bianglala_a", col, mb, "hidup")


# ================================================================== preview
cam = C.render_rig(sc)
sc.render.film_transparent = True
Rm = cam.rotation_euler.to_matrix()
right, up, fwd = Rm.col[0], Rm.col[1], Rm.col[2]
for o in bpy.data.objects:
    if o.name.startswith("RIG_GROUND"):
        o.hide_render = True
small = [a for a in ASSETS if a[3] != "gunung"]
big = [a for a in ASSETS if a[3] == "gunung"]
SP = 58.0
NC = 6
RH = Vector((right.x, right.y, 0)).normalized()               # baris sheet sejajar layar
DN = -Vector((up.x, up.y, 0)).normalized()
for i, (key, c, tris, g) in enumerate(small):
    p = RH * ((i % NC) * SP) + DN * ((i // NC) * SP * 1.25)
    for o in c.objects:
        o.location = (p.x, p.y, 0)


def shoot(objs, path, res, margin=1.08):
    for key, c, tris, g in ASSETS:
        for o in c.objects:
            o.hide_render = not any(o in cc.objects[:] for (_, cc, _, _) in objs) or o.name.endswith("_collider")
    bpy.context.view_layer.update()
    xs, ys = [], []
    for (_, cc, _, _) in objs:
        for o in cc.objects:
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


shoot(small, r"D:\Blender-DigitalNusantara\renders\lingkungan_sheet.png", (2000, 1100), margin=1.03)
for i, (key, c, tris, g) in enumerate(big):
    for o in c.objects:
        o.location = ((-700, 0, 0), (250, -250, 0), (750, 350, 0))[i]
shoot(big, r"D:\Blender-DigitalNusantara\renders\gunung_sheet.png", (1800, 800))
shoot(big[:1], r"D:\Blender-DigitalNusantara\renders\gunung_a_closeup.png", (1400, 900), margin=0.9)
for key, c, tris, g in ASSETS:
    for o in c.objects:
        o.location = (0, 0, 0)
        o.hide_render = o.name.endswith("_collider")
bpy.ops.wm.save_as_mainfile(filepath=r"D:\Blender-DigitalNusantara\blend\lingkungan.blend", compress=True)
print("LINGKUNGAN_OK", [(k, t) for k, c, t, g in ASSETS])
