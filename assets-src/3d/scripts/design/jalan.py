"""Aset jalan tambahan: tol, gerbang tol, gantry rambu, jalan 2 arah, jalan desa, rabat beton (prosedural, tanpa aset luar).
Jalankan:  D:\\Blender\\blender.exe -b --python scripts\\jalan.py
Hasil: blend\\jalan.blend, satu koleksi per aset (<aset>_visual + <aset>_collider). Pivot tengah-bawah.
Semua segmen jalan memanjang sepanjang sumbu X (rot 90 = sepanjang Y), panjang 20 m, disambung ujung ke ujung.

- tol_a / tol_b       jalan tol 2x2 lajur di timbunan 0.9 m: lajur 3.6 m, bahu luar 3 m, pembatas beton (jersey) di median,
                      guardrail W-beam, pagar BRC di kaki timbunan. tol_a + lampu median, tol_b tanpa lampu. Lebar 35 m.
                      Permukaan aspal z = 0.9. Lajur (dari sumbu): 3.3 dan 6.9 m.
- gerbang_tol_a       gerbang tol 8 gardu (lalu lintas sepanjang X), kanopi + papan nama fiktif, kantor; 44 x 40 m.
- gantry_tol_a        gantry rambu hijau bentang 30 m (untuk tol), gantry_kota_a bentang 22 m (jalan 2 arah).
- jalan_2arah_a / _b   jalan 2 arah terpisah median: 2x2 lajur 3.5 m, median taman 3 m (kerb), trotoar 2.5 m. Lebar 22 m.
                      Lajur (dari sumbu): 3.25 dan 6.75 m. _a + lampu median, _b tanpa lampu.
- jalan_desa_a        jalan desa aspal 4.5 m, tepi rompal + tambalan, bahu tanah. Lebar ~6.5 m.
- jalan_beton_a       jalan rabat beton desa 3 m dengan sambungan tiap 2.5 m."""
import sys, os, math, random
import numpy as np
import bpy
from mathutils import Vector, Matrix

REPO = r"D:\Blender-DigitalNusantara\_repo_p0\assets-src\3d"
sys.path[:0] = [os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "lib")]
import common as C
import texreal as TR
import dn_kits as K

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
KM = K.mats()


def alpha(m, a):
    next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Alpha"].default_value = a
    return m


M = {
    "asph": KM["asphalt"],
    "asph_old": TR.pbr("M_jl_asphalt_old", TR.asphalt(1024, seed=61, clean=False), normal=0.4, relief=4),
    "shoulder": TR.pbr("M_jl_shoulder", TR.concrete("#5e5d5a", 512, seed=62, stain=0.1, speck=0.15), normal=0.3, relief=3),
    "patch": C.material("M_jl_patch", "#3a3a3a", 0.85),
    "mark": KM["mark"],
    "yellow": C.material("M_jl_mark_yellow", "#e2c35a", 0.6),
    "walk": KM["walk"],
    "curb": KM["curb"],
    "conc": TR.pbr("M_jl_concrete", TR.concrete("#c4bfb4", 512, seed=63, stain=0.06, speck=0.05), normal=0.3, relief=3),
    "beton": TR.pbr("M_jl_rabat_beton", TR.concrete("#b3ada2", 512, seed=64, stain=0.12, speck=0.12), normal=0.4, relief=4),
    "joint": KM["joint"],
    "grass": TR.pbr("M_jl_grass", TR.grass([0.50, 0.55, 0.24], 512, seed=65, dry_amt=0.45), normal=0.4, relief=4),
    "grass_med": TR.pbr("M_jl_grass_median", TR.grass([0.42, 0.55, 0.22], 512, seed=66, lush=1.0, dry_amt=0.2), normal=0.4, relief=4),
    "dirt": TR.pbr("M_jl_dirt", TR.soil_bank(512, seed=67), normal=0.5, relief=5),
    "galv": KM["galv"],
    "steel": C.material("M_jl_steel", "#8d9296", 0.4, 0.7),
    "steel_dk": C.material("M_jl_steel_dark", "#4d5257", 0.45, 0.6),
    "fence": alpha(C.material("M_jl_fence_mesh", "#6f8a6a", 0.6, 0.3), 0.35),
    "green": C.material("M_jl_sign_green", "#1f6a4a", 0.45),
    "white": C.material("M_jl_white", "#eeeae2", 0.55),
    "sign_txt": C.material("M_jl_sign_text", "#f4f1e8", 0.5, emission=("#f4f1e8", 0.25)),
    "canopy": C.material("M_jl_canopy", "#2f6f7a", 0.45),
    "canopy_band": C.material("M_jl_canopy_band", "#e0b44a", 0.5),
    "glass": C.material("M_jl_glass", "#9fb6bf", 0.08, 0.1),
    "booth": C.material("M_jl_booth", "#e9e4d8", 0.5),
    "stripe_y": C.material("M_jl_stripe_yellow", "#e5bf3f", 0.55),
    "stripe_k": C.material("M_jl_stripe_black", "#262626", 0.6),
    "red": C.material("M_jl_red", "#c0453a", 0.55),
    "wall": TR.pbr("M_jl_wall", TR.plaster("#efe6d2", seed=68), normal=0.1, relief=2),
    "led": KM["led"],
    "shrub": C.material("M_jl_shrub", "#4f7f2f", 0.85, image=C.tex_noise("T_jl_shrub", "#4f7f2f", amount=0.12, seed=69, blur=1)),
    "flower": C.material("M_jl_flower", "#e48aa8", 0.75),
}
ASSETS = []
L = 20.0
H = L / 2


def new_asset(key, tex_m=4.0):
    col = bpy.data.collections.new(key)
    sc.collection.children.link(col)
    return col, C.MB(key + "_visual", tex_m=tex_m)


def done(key, col, mb):
    ob = mb.finish(col)
    ob.name = key + "_visual"
    cl = C.make_collider(ob, key + "_collider", col)
    cl.hide_render = True
    cl.hide_viewport = True
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    ASSETS.append((key, col, tris))
    return ob


def T(x, y, z):
    return Matrix.Translation((x, y, z))


def strip(mb, y0, y1, z, m, x0=-H, x1=H):
    mb.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m)


def dashes(mb, y, z, m, w=0.15, dash=5.0, gap=5.0, x0=-H, x1=H):
    x = x0 + gap / 2
    while x + dash <= x1 + 1e-6:
        mb.box(x, y - w / 2, z, x + dash, y + w / 2, z + 0.004, m, sides="")
        x += dash + gap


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


def median_lamp(mb, z0, arm=2.6, h=10.0):
    mb.box(-0.12, -0.12, z0, 0.12, 0.12, z0 + h, M["galv"])
    for s in (-1, 1):
        beam(mb, (0, 0, z0 + h - 0.3), (0, s * arm, z0 + h + 0.25), 0.1, M["galv"])
        mb.box(-0.25, s * arm - 0.35, z0 + h + 0.05, 0.25, s * arm + 0.35, z0 + h + 0.25, M["steel_dk"])
        mb.box(-0.2, s * arm - 0.3, z0 + h + 0.03, 0.2, s * arm + 0.3, z0 + h + 0.05, M["led"], sides="")


# ================================================================== TOL
TZ = 0.9


def tol(key, lamp, open_n=False, open_s=False):
    col, mb = new_asset(key)
    for s in (-1, 1):
        o = lambda a, b: sorted((s * a, s * b))
        # timbunan: puncak rumput tepi, lereng ke tanah
        a, b = o(12.9, 13.6)
        strip(mb, a, b, TZ, M["grass"])
        y_top, y_toe = s * 13.6, s * 17.0
        q = [(-H, y_top, TZ), (H, y_top, TZ), (H, y_toe, 0.0), (-H, y_toe, 0.0)]
        mb.face(q if s < 0 else q[::-1], M["grass"])
        # perkerasan
        a, b = o(0.35, 1.5); strip(mb, a, b, TZ, M["shoulder"])
        a, b = o(1.5, 8.7); strip(mb, a, b, TZ, M["asph"])
        a, b = o(8.7, 11.7); strip(mb, a, b, TZ, M["shoulder"])
        a, b = o(11.7, 12.9); strip(mb, a, b, TZ, M["dirt"])
        mb.box(-H, s * 1.62 - 0.075, TZ, H, s * 1.62 + 0.075, TZ + 0.004, M["yellow"], sides="")
        mb.box(-H, s * 8.58 - 0.075, TZ, H, s * 8.58 + 0.075, TZ + 0.004, M["mark"], sides="")
        dashes(mb, s * 5.1, TZ, M["mark"])
        if (open_n and s > 0) or (open_s and s < 0):          # sisi terbuka: tempat ramp simpang susun menempel
            continue
        # guardrail W-beam di tepi bahu
        for x in np.arange(-H + 2, H, 4.0):
            mb.box(x - 0.06, s * 12.25 - 0.06, TZ, x + 0.06, s * 12.25 + 0.06, TZ + 0.75, M["galv"])
        a, b = o(12.08, 12.18)
        mb.box(-H, a, TZ + 0.45, H, b, TZ + 0.78, M["galv"], sides="-y+y")
        # pagar BRC di kaki timbunan
        for x in np.arange(-H + 2.5, H, 5.0):
            mb.box(x - 0.05, s * 17.5 - 0.05, 0, x + 0.05, s * 17.5 + 0.05, 1.8, M["steel_dk"])
        mb.face([(-H, s * 17.5, 0.05), (H, s * 17.5, 0.05), (H, s * 17.5, 1.75), (-H, s * 17.5, 1.75)], M["fence"])
    # sisi depan/belakang timbunan tidak perlu (tersambung antarsegmen); median jersey barrier
    mb.face([(-H, -0.35, TZ), (H, -0.35, TZ), (H, -0.12, TZ + 0.82), (-H, -0.12, TZ + 0.82)], M["conc"])
    mb.face([(H, 0.35, TZ), (-H, 0.35, TZ), (-H, 0.12, TZ + 0.82), (H, 0.12, TZ + 0.82)], M["conc"])
    mb.box(-H, -0.12, TZ + 0.82, H, 0.12, TZ + 0.83, M["conc"], sides="")
    if lamp:
        median_lamp(mb, TZ + 0.83, arm=3.2, h=11.0)
    return done(key, col, mb)


tol("tol_a", True)
tol("tol_b", False)
tol("tol_c", False, open_n=True)
tol("tol_d", False, open_n=True, open_s=True)

# ---- gerbang tol (lalu lintas sepanjang X); 8 lajur 3.6 m
col, mb = new_asset("gerbang_tol_a")
NL, LW = 8, 3.6
W2 = NL * LW / 2 + 1.0
strip(mb, -W2 - 1.5, W2 + 1.5, 0.03, M["asph"], x0=-20, x1=20)
for k in range(NL + 1):
    y = -NL * LW / 2 + k * LW
    if 0 < k < NL:
        mb.box(-9.0, y - 0.5, 0.03, 9.0, y + 0.5, 0.25, M["conc"])                    # pulau gardu
        for xs in (-9.0, 8.4):
            for j in range(4):
                mb.box(xs + j * 0.15, y - 0.5, 0.25, xs + j * 0.15 + 0.15, y + 0.5, 0.9, M["stripe_y"] if j % 2 == 0 else M["stripe_k"])
        mb.box(-1.0, y - 0.45, 0.25, 1.4, y + 0.45, 2.7, M["booth"])                    # gardu
        mb.box(-0.9, y - 0.47, 1.2, 1.3, y + 0.47, 2.3, M["glass"], sides="-y+y-x+x", top=False)
        mb.box(-1.1, y - 0.55, 2.7, 1.5, y + 0.55, 2.85, M["canopy"], bottom=True)
        mb.box(3.0, y + 0.1, 0.25, 3.3, y + 0.4, 1.2, M["red"])                         # palang
        mb.box(3.1, y - LW + 0.6, 1.05, 3.2, y + 0.25, 1.15, M["white"])
    for xs in (-20, 9.5):
        dashes(mb, y, 0.03, M["mark"], dash=3, gap=3, x0=xs, x1=xs + 10.5)
for s in (-1, 1):
    mb.box(-20, s * (W2 + 1.5) - 0.25, 0, 20, s * (W2 + 1.5) + 0.25, 0.25, M["curb"])
for x in (-6.5, 6.5):                                                                  # kolom kanopi
    for y in np.arange(-NL * LW / 2 + LW, NL * LW / 2, LW * 2):
        mb.box(x - 0.25, y - 0.25, 0.25, x + 0.25, y + 0.25, 6.6, M["white"])
mb.box(-8.5, -W2, 6.6, 8.5, W2, 7.4, M["canopy"], bottom=True)
mb.box(-8.6, -W2 - 0.05, 7.05, 8.6, W2 + 0.05, 7.45, M["canopy_band"], top=False)
mb.box(-8.55, -6.0, 6.9, -8.5, 6.0, 7.35, M["green"], sides="-x", top=False)
mb.add_mesh(C.text_mesh("GERBANG TOL NUSA", size=0.55, extrude=0.03, name="t_gt"), M["sign_txt"],
            M=T(-8.6, 0, 7.12) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(math.radians(-90), 4, "Y"))
mb.box(-14, W2 + 3.0, 0, -4, W2 + 9.0, 3.6, M["wall"])                                 # kantor gerbang
mb.box(-14.4, W2 + 2.6, 3.6, -3.6, W2 + 9.4, 3.85, M["canopy"], bottom=True)
mb.box(-12, W2 + 2.98, 0.4, -6, W2 + 3.0, 2.6, M["glass"], sides="-y", top=False)
done("gerbang_tol_a", col, mb)


# ---- gantry rambu
def gantry(key, span, z0=0.0, texts=("KOTA NUSA", "KAMPUNG")):
    col, mb = new_asset(key)
    for s in (-1, 1):
        mb.box(-0.6, s * span / 2 - 0.6, z0, 0.6, s * span / 2 + 0.6, z0 + 0.4, M["conc"])
        mb.box(-0.22, s * span / 2 - 0.22, z0 + 0.4, 0.22, s * span / 2 + 0.22, z0 + 7.6, M["galv"])
    for zz in (6.6, 7.4):
        for dx in (-0.35, 0.35):
            mb.box(dx - 0.07, -span / 2, z0 + zz - 0.07, dx + 0.07, span / 2, z0 + zz + 0.07, M["galv"], sides="-y+y")
    for k in range(int(span / 1.5)):
        y = -span / 2 + k * 1.5
        beam(mb, (0, y, z0 + 6.6), (0, y + 1.5, z0 + 7.4), 0.06, M["galv"])
    for i, (yc, txt) in enumerate(((-span / 4, texts[0]), (span / 4, texts[1]))):
        w = span / 2 - 1.5
        mb.box(-0.45, yc - w / 2, z0 + 5.2, -0.38, yc + w / 2, z0 + 7.9, M["green"])
        mb.box(-0.46, yc - w / 2 + 0.15, z0 + 5.35, -0.455, yc + w / 2 - 0.15, z0 + 7.75, M["white"], sides="-x", top=False)
        mb.box(-0.47, yc - w / 2 + 0.25, z0 + 5.45, -0.465, yc + w / 2 - 0.25, z0 + 7.65, M["green"], sides="-x", top=False)
        mb.add_mesh(C.text_mesh(txt, size=0.9, extrude=0.03, name="t_g%d" % i), M["sign_txt"],
                    M=T(-0.5, yc, z0 + 6.9) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(math.radians(-90), 4, "Y"))
        mb.box(-0.5, yc - 0.6, z0 + 5.7, -0.47, yc + 0.6, z0 + 6.1, M["sign_txt"], sides="-x", top=False)   # panah
    return done(key, col, mb)


gantry("gantry_tol_a", 30.0, z0=TZ, texts=("KOTA NUSA", "PELABUHAN"))
gantry("gantry_kota_a", 22.0, texts=("PUSAT KOTA", "GERBANG TOL"))


# ================================================================== SIMPANG SUSUN TEROMPET (jalur dari tol_ic.py)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tol_ic as IC


def ribbon(mb, pts, m_road, skirt_l=None, skirt_r=None, center=False, rail=True):
    """Pita jalan mengikuti jalur (x, y, z, lebar): aspal, marka tepi, bahu rumput + lereng timbunan, guardrail saat tinggi."""
    n = len(pts)
    Ns = []
    for i in range(n):
        a = IC.heading(pts, i)
        Ns.append((-math.sin(a), math.cos(a)))

    def P(i, s, d=0.0, dz=0.0, z=None):
        x, y, zz, w = pts[i]
        nx, ny = Ns[i]
        o = s * (w / 2 + d)
        return (x + nx * o, y + ny * o, (zz if z is None else z) + dz)

    def quad(q, s, m):
        mb.face(q if s > 0 else q[::-1], m)

    for i in range(n - 1):
        mb.face([P(i, -1), P(i + 1, -1), P(i + 1, 1), P(i, 1)], m_road)
        wmin = min(pts[i][3], pts[i + 1][3])
        for s in (-1, 1):
            if wmin > 2.5:
                quad([P(i, s, -0.42, 0.004), P(i + 1, s, -0.42, 0.004), P(i + 1, s, -0.30, 0.004), P(i, s, -0.30, 0.004)], s, M["mark"])
            ok = (skirt_l if s > 0 else skirt_r)
            z0, z1 = pts[i][2], pts[i + 1][2]
            if ok is None or not ok(pts[i]) or max(z0, z1) < 0.12:
                continue
            quad([P(i, s), P(i + 1, s), P(i + 1, s, 0.7), P(i, s, 0.7)], s, M["grass"])
            quad([P(i, s, 0.7), P(i + 1, s, 0.7), P(i + 1, s, 0.7 + 1.6 * z1, z=0.0), P(i, s, 0.7 + 1.6 * z0, z=0.0)], s, M["grass"])
            if rail and min(z0, z1) > 1.4:
                quad([P(i, s, 0.35, 0.45), P(i + 1, s, 0.35, 0.45), P(i + 1, s, 0.35, 0.78), P(i, s, 0.35, 0.78)], s, M["galv"])
                if i % 2 == 0:
                    b = P(i, s, 0.38)
                    beam(mb, b, (b[0], b[1], b[2] + 0.78), 0.1, M["galv"])
        if center:
            for d in (-0.2, 0.08):
                x0, y0, z0, _ = pts[i]; x1, y1, z1, _ = pts[i + 1]
                (ax, ay), (bx, by) = Ns[i], Ns[i + 1]
                mb.face([(x0 + ax * d, y0 + ay * d, z0 + 0.004), (x1 + bx * d, y1 + by * d, z1 + 0.004),
                         (x1 + bx * (d + 0.12), y1 + by * (d + 0.12), z1 + 0.004), (x0 + ax * (d + 0.12), y0 + ay * (d + 0.12), z0 + 0.004)][::-1], M["yellow"])


def ic_lamp(mb, x, y, z, ax, ay, h=9.0, arm=2.4):
    """Tiang lampu satu lengan; (ax, ay) = arah lengan (ke jalan)."""
    mb.box(x - 0.1, y - 0.1, z, x + 0.1, y + 0.1, z + h, M["galv"])
    beam(mb, (x, y, z + h - 0.2), (x + ax * arm, y + ay * arm, z + h + 0.2), 0.1, M["galv"])
    hx, hy = x + ax * arm, y + ay * arm
    mb.box(hx - 0.3, hy - 0.3, z + h + 0.05, hx + 0.3, hy + 0.3, z + h + 0.22, M["steel_dk"])
    mb.box(hx - 0.24, hy - 0.24, z + h + 0.03, hx + 0.24, hy + 0.24, z + h + 0.05, M["led"], sides="")


col, mb = new_asset("simpang_tol_a", tex_m=8.0)
PTH = IC.paths()
BRG, ZB_, TZ_ = IC.BR, IC.ZB, IC.TZ
stem = PTH["stem"]
st_n = [q for q in stem if q[1] >= BRG]
st_b = [q for q in stem if q[1] <= BRG]
ribbon(mb, st_n, M["asph"], skirt_l=lambda q: q[1] < 116, skirt_r=lambda q: q[1] < 116, center=True)
ribbon(mb, st_b, M["asph"], center=True)
ribbon(mb, PTH["exit_eb"], M["asph"], skirt_l=lambda q: True, skirt_r=lambda q: 15 < q[1] < 116)
ribbon(mb, PTH["entry_eb"], M["asph"], skirt_l=lambda q: True, skirt_r=lambda q: 15 < q[1] < 116)
ribbon(mb, PTH["loop_wb"], M["asph"], skirt_l=lambda q: True, skirt_r=lambda q: q[1] < -15 and not (q[0] > -6 and q[1] > -55))
ribbon(mb, PTH["semi_wb"], M["asph"], skirt_l=lambda q: True, skirt_r=lambda q: q[1] < -15 and not (q[0] > -3 and q[1] > -50))
# jembatan di atas tol
mb.box(-5.3, -BRG, ZB_ - 1.3, 5.3, BRG, ZB_ - 0.02, M["conc"], bottom=True)
for s in (-1, 1):
    a, b = sorted((s * 4.95, s * 5.3))
    mb.box(a, -BRG - 8, ZB_ - 0.02, b, BRG + 8, ZB_ + 0.95, M["conc"])
    for yy in (-BRG, BRG):                                                              # dinding abutment
        q = [(-18.2, yy, 0.0), (18.2, yy, 0.0), (5.3, yy, ZB_ - 0.02), (-5.3, yy, ZB_ - 0.02)]
        mb.face(q if yy < 0 else q[::-1], M["conc"])
    mb.box(s * 3.2 - 0.5, s * 0 - 0.4, TZ_, s * 3.2 + 0.5, 0.4, ZB_ - 1.9, M["conc"])  # pilar di median
    for yy in (-15.2, 15.2):
        mb.box(s * 3.2 - 0.5, yy - 0.5, 0.0, s * 3.2 + 0.5, yy + 0.5, ZB_ - 1.9, M["conc"])
for yy in (-15.2, 0.0, 15.2):                                                           # balok kepala
    mb.box(-4.6, yy - 0.6, ZB_ - 1.9, 4.6, yy + 0.6, ZB_ - 1.3, M["conc"], bottom=True)
# plaza gerbang: melebar dari stem + ramp (y 140) ke lebar gardu (y 170); menyempit ke jalan 2 arah (y 210 -> 250)
YG_, GW = IC.YG, 16.9
z = K.AZ
mb.face([(-9.5, YG_, z), (9.5, YG_, z), (GW, 170, z), (-GW, 170, z)], M["asph"])
mb.face([(-GW, 210, z), (GW, 210, z), (8.5, 250, z), (-8.5, 250, z)], M["asph"])
for s in (-1, 1):
    q = [(s * GW, 210, K.CURB_H), (s * (GW + 2.5), 210, K.CURB_H), (s * 11.0, 250, K.CURB_H), (s * 8.5, 250, K.CURB_H)]
    mb.face(q[::-1] if s > 0 else q, M["walk"])
    q = [(s * GW, 210, 0.0), (s * 8.5, 250, 0.0), (s * 8.5, 250, K.CURB_H), (s * GW, 210, K.CURB_H)]
    mb.face(q, M["curb"])
    q = [(s * 9.5, YG_, 0.0), (s * GW, 170, 0.0), (s * GW, 170, 0.25), (s * 9.5, YG_, 0.25)]
    mb.face(q, M["curb"])
    q = [(s * 9.5, YG_, 0.25), (s * GW, 170, 0.25), (s * (GW + 0.5), 170, 0.25), (s * 10.0, YG_, 0.25)]
    mb.face(q[::-1] if s > 0 else q, M["curb"])
    for k in range(1, 4):                                                               # marka lajur plaza (melebar)
        f0, f1 = k / 4 * 9.5, k / 4 * GW
        mb.face([(s * f0 - 0.06, YG_, z + 0.004), (s * f0 + 0.06, YG_, z + 0.004), (s * f1 + 0.06, 168, z + 0.004), (s * f1 - 0.06, 168, z + 0.004)], M["mark"])
        g0, g1 = k / 4 * GW, 1.5 + k / 4 * 7.0
        mb.face([(s * g0 - 0.06, 212, z + 0.004), (s * g0 + 0.06, 212, z + 0.004), (s * g1 + 0.06, 250, z + 0.004), (s * g1 - 0.06, 250, z + 0.004)], M["mark"])
mb.face([(-0.12, YG_, z + 0.004), (0.12, YG_, z + 0.004), (0.12, 168, z + 0.004), (-0.12, 168, z + 0.004)], M["yellow"])
mb.face([(-1.5, 250, 0.25), (0.0, 232, 0.25), (1.5, 250, 0.25)], M["grass_med"])                  # hidung median
mb.face([(-1.5, 250, 0.0), (0.0, 232, 0.0), (0.0, 232, 0.25), (-1.5, 250, 0.25)], M["curb"])
mb.face([(0.0, 232, 0.0), (1.5, 250, 0.0), (1.5, 250, 0.25), (0.0, 232, 0.25)], M["curb"])
# lampu: sepanjang ramp (sisi luar) dan stem
for nm, side in (("exit_eb", 1), ("entry_eb", 1), ("loop_wb", 1), ("semi_wb", 1)):
    pts_ = PTH[nm]
    for i in range(14, len(pts_) - 6, 13):
        x, y, zz, w = pts_[i]
        a = IC.heading(pts_, i)
        nx, ny = -math.sin(a) * side, math.cos(a) * side
        if abs(y) < 23 and abs(x) < 8:
            continue
        ic_lamp(mb, x + nx * (w / 2 + 0.45), y + ny * (w / 2 + 0.45), zz, -nx, -ny)
for k, yy in enumerate(range(34, 112, 26)):
    sgn = 1 if k % 2 else -1
    ic_lamp(mb, sgn * (IC.SW / 2 + 0.45), yy, IC.stem_z(yy), -sgn, 0)
for sgn in (-1, 1):
    ic_lamp(mb, sgn * 5.12, sgn * 9.0, ZB_ + 0.95, -sgn, 0, h=7.0)
# rambu hijau di atas stem sebelum jembatan (menghadap utara = arah datang dari gerbang)
for sx in (-1, 1):
    mb.box(sx * 9.0 - 0.15, 150 - 0.15, 0, sx * 9.0 + 0.15, 150 + 0.15, 7.2, M["galv"])
mb.box(-9.0, 149.9, 6.3, 9.0, 150.1, 6.5, M["galv"])
mb.box(-8.2, 150.1, 5.0, -0.6, 150.2, 7.3, M["green"])
mb.box(0.6, 150.1, 5.0, 8.2, 150.2, 7.3, M["green"])
for cx_, t_ in ((4.4, "KOTA NUSA"), (-4.4, "PELABUHAN")):
    mb.add_mesh(C.text_mesh(t_, size=0.75, extrude=0.03, name="t_ic"), M["sign_txt"],
                M=T(cx_, 150.23, 6.15) @ Matrix.Rotation(math.radians(180), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X"))
done("simpang_tol_a", col, mb)


# ================================================================== JALAN 2 ARAH (median taman)
def dua_arah(key, lamp):
    col, mb = new_asset(key)
    rng = random.Random(7)
    for s in (-1, 1):
        o = lambda a, b: sorted((s * a, s * b))
        a, b = o(1.5, 8.5); strip(mb, a, b, K.AZ, M["asph"])
        mb.box(-H, s * 1.62 - 0.06, K.AZ, H, s * 1.62 + 0.06, K.AZ + 0.004, M["mark"], sides="")
        mb.box(-H, s * 8.35 - 0.06, K.AZ, H, s * 8.35 + 0.06, K.AZ + 0.004, M["mark"], sides="")
        dashes(mb, s * 5.0, K.AZ, M["mark"], w=0.12, dash=3.0, gap=5.0)
        a, b = o(8.5, 11.0)
        mb.box(-H, a, 0, H, b, K.CURB_H, M["walk"], sides="-y" if s > 0 else "+y")
        mb.face([(-H, s * 8.5, 0.0), (H, s * 8.5, 0.0), (H, s * 8.5, K.CURB_H), (-H, s * 8.5, K.CURB_H)][:: (1 if s < 0 else -1)], M["curb"])
        for x in np.arange(-H + 1.25, H, 2.5):
            mb.box(x - 0.012, a, K.CURB_H, x + 0.012, b, K.CURB_H + 0.002, M["joint"], sides="")
        mb.box(-0.9, s * 9.9 - 0.9, K.CURB_H, 0.9, s * 9.9 + 0.9, K.CURB_H + 0.02, M["dirt"], sides="")   # lubang pohon
    mb.box(-H, -1.5, 0, H, 1.5, 0.25, M["curb"], sides="-y+y")                                     # median
    mb.box(-H, -1.35, 0.25, H, 1.35, 0.26, M["grass_med"], sides="")
    for k in range(7):
        x = -H + 1.5 + k * 2.8 + rng.uniform(-0.3, 0.3)
        if lamp and abs(x) < 1.2:
            continue
        mb.blob((x, rng.uniform(-0.4, 0.4), 0.55), rng.uniform(0.45, 0.6), M["shrub"] if k % 3 else M["flower"],
                subdiv=1, jitter=0.15, squash=0.7, seed=k)
    if lamp:
        median_lamp(mb, 0.26, arm=3.6, h=9.0)
    return done(key, col, mb)


dua_arah("jalan_2arah_a", True)
dua_arah("jalan_2arah_b", False)

# ================================================================== JALAN DESA (aspal, tepi rompal)
col, mb = new_asset("jalan_desa_a")
rng = random.Random(11)
N = 10
xs = np.linspace(-H, H, N + 1)
edge = [(2.25 + rng.uniform(-0.15, 0.1), 2.25 + rng.uniform(-0.15, 0.1)) for _ in range(N + 1)]
edge[0] = edge[-1] = (2.25, 2.25)
for i in range(N):
    x0, x1 = xs[i], xs[i + 1]
    (n0, s0), (n1, s1) = edge[i], edge[i + 1]
    mb.face([(x0, -s0, K.AZ), (x1, -s1, K.AZ), (x1, n1, K.AZ), (x0, n0, K.AZ)], M["asph_old"])
    for sg, e0, e1 in ((1, n0, n1), (-1, s0, s1)):
        q = [(x0, sg * e0, 0.012), (x1, sg * e1, 0.012), (x1, sg * 3.3, 0.012), (x0, sg * 3.3, 0.012)]
        mb.face(q if sg > 0 else q[::-1], M["dirt"])
for k in range(3):                                                                              # tambalan
    cx, cy = rng.uniform(-8, 8), rng.uniform(-1.5, 1.5)
    w, d = rng.uniform(0.8, 2.2), rng.uniform(0.6, 1.4)
    mb.box(cx - w / 2, cy - d / 2, K.AZ, cx + w / 2, cy + d / 2, K.AZ + 0.004, M["patch"], sides="")
done("jalan_desa_a", col, mb)

col, mb = new_asset("jalan_beton_a")
mb.box(-H, -1.5, 0, H, 1.5, 0.12, M["beton"], sides="-y+y")
for x in np.arange(-H + 2.5, H, 2.5):
    mb.box(x - 0.015, -1.5, 0.12, x + 0.015, 1.5, 0.122, M["joint"], sides="")
for s in (-1, 1):
    a, b = sorted((s * 1.5, s * 2.2))
    strip(mb, a, b, 0.01, M["dirt"])
done("jalan_beton_a", col, mb)

# ================================================================== preview
cam = C.render_rig(sc)
sc.render.film_transparent = True
for o in bpy.data.objects:
    if o.name.startswith("RIG_GROUND"):
        o.hide_render = True
Rm = cam.rotation_euler.to_matrix()
right, up, fwd = Rm.col[0], Rm.col[1], Rm.col[2]
lay = {"tol_d": [(-60, 0)], "simpang_tol_a": [(0, 0)], "tol_a": [(-20, 0), (0, 0)], "tol_b": [(20, 0), (40, 0)], "tol_c": [(-40, 0)], "gantry_tol_a": [(28, 0)],
       "gerbang_tol_a": [(-20, -70)], "jalan_2arah_a": [(40, -60)], "jalan_2arah_b": [(60, -60), (20, -60)],
       "gantry_kota_a": [(50, -60)], "jalan_desa_a": [(30, -95), (50, -95)], "jalan_beton_a": [(30, -110), (50, -110)]}
IC_OBJ = [o for o in bpy.data.objects if o.name.startswith("simpang_tol_a")]
for o in IC_OBJ:
    o.hide_render = True
for key, c, tris in ASSETS:
    pos = lay[key]
    if key == "simpang_tol_a":
        continue
    for o in list(c.objects):
        o.location = (pos[0][0], pos[0][1], 0)
    for (x, y) in pos[1:]:
        e = bpy.data.objects.new("prev_" + key, None)
        e.instance_type = "COLLECTION"
        e.instance_collection = c
        e.location = (x - pos[0][0], y - pos[0][1], 0)
        sc.collection.objects.link(e)
bpy.context.view_layer.update()
xs_, ys_ = [], []
for o in bpy.data.objects:
    if (o.name.endswith("_visual") or o.name.startswith("prev_")) and o.type in ("MESH", "EMPTY") and not o.name.startswith("simpang_"):
        src = o if o.type == "MESH" else o.instance_collection.all_objects[0]
        for v in src.bound_box:
            p = (o.matrix_world @ src.matrix_world) @ Vector(v) if o.type == "EMPTY" else o.matrix_world @ Vector(v)
            xs_.append(p.dot(right)); ys_.append(p.dot(up))
w, h = max(xs_) - min(xs_), max(ys_) - min(ys_)
sc.render.resolution_x, sc.render.resolution_y = 1800, 1100
cam.data.ortho_scale = max(w, h * 1800 / 1100) * 1.04
cam.location = right * ((max(xs_) + min(xs_)) / 2) + up * ((max(ys_) + min(ys_)) / 2) + fwd * 600
sc.cycles.samples = 64
sc.render.filepath = r"D:\Blender-DigitalNusantara\renders\jalan_sheet.png"
bpy.ops.render.render(write_still=True)
for o in [o for o in bpy.data.objects if o.name.startswith("prev_")]:
    bpy.data.objects.remove(o, do_unlink=True)
for key, c, tris in ASSETS:
    for o in c.objects:
        o.location = (0, 0, 0)
# ---- preview simpang susun: aset + segmen tol + gerbang (seperti di peta)
cols = {k: c for k, c, t in ASSETS}
for key, c, tris in ASSETS:
    for o in c.objects:
        o.hide_render = not (key in ("simpang_tol_a", "tol_d") and o.name.endswith("_visual"))
for i, x in enumerate(range(-320, 321, 20)):
    if x == 0:
        continue
    e = bpy.data.objects.new("prev_ic", None)
    e.instance_type = "COLLECTION"
    e.instance_collection = cols["tol_d"]
    e.location = (x, 0, 0)
    sc.collection.objects.link(e)
e = bpy.data.objects["gerbang_tol_a_visual"].copy()
e.name = "prev_gate"
e.location = (0, 190, 0)
e.rotation_euler = (0, 0, math.radians(90))
e.hide_render = False
sc.collection.objects.link(e)
bpy.context.view_layer.update()
pts_ = [Vector((x, y, z)) for x in (-330, 330) for y in (-115, 255) for z in (0, 10)]
xs_ = [q.dot(right) for q in pts_]; ys_ = [q.dot(up) for q in pts_]
w, h = max(xs_) - min(xs_), max(ys_) - min(ys_)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1200
cam.data.ortho_scale = max(w, h * 1920 / 1200) * 1.02
cam.location = right * ((max(xs_) + min(xs_)) / 2) + up * ((max(ys_) + min(ys_)) / 2) + fwd * 900
cam.data.clip_end = 3000
for o in bpy.data.objects:
    if o.name.startswith("RIG_GROUND"):
        o.hide_render = False
sc.render.filepath = r"D:\Blender-DigitalNusantara\renders\simpang_tol_sheet.png"
bpy.ops.render.render(write_still=True)
for o in [o for o in bpy.data.objects if o.name.startswith("prev_")]:
    bpy.data.objects.remove(o, do_unlink=True)
for key, c, tris in ASSETS:
    for o in c.objects:
        o.hide_render = o.name.endswith("_collider")
bpy.ops.wm.save_as_mainfile(filepath=r"D:\Blender-DigitalNusantara\blend\jalan.blend", compress=True)
print("JALAN_OK", [(k, t) for k, c, t in ASSETS])
