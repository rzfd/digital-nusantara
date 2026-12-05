"""Aset per LEVEL UPGRADE (Lv1 -> Lv2 -> Lv3), semua prosedural.
Lv2 = aset yang sudah disetujui sebelumnya; script ini membuat Lv1 & Lv3 baru dengan gaya yang sama.

  kategori   Lv1                       Lv2 (sudah ada)            Lv3
  rumah      house_lv1  papan + seng    house_a                    house_lv3  2 lantai + carport
  kantor     office_lv1 ruko + spanduk  office_nusantara_net       office_lv3 gedung 3 lantai
  odp        odp_lv1    tiang kayu      odp_pole_a                 odp_lv3    tiang besi + FDT
  bts        bts_lv1    monopole 18 m   bts_tower_a                bts_lv3    rangka 42 m
  warung     warung_lv1 lapak           warung_a                   minimarket_lv3
  klinik     posyandu_lv1               klinik_a                   puskesmas_lv3
  sekolah    sekolah_lv1                sekolah_sd_a               sekolah_lv3 2 lantai
  pasar      pasar_lv1  lapak tenda     pasar_kecil_a              pasar_lv3  los permanen
  kendaraan  motor_a (motor teknisi)    car_a + car_dinas_kit_a    van_lv3

Jalankan: blender --background --python scripts/build_level.py
Hasil: scene SC_level, renders/<aset>.png, renders/level_sheet.png, blend/level.blend, levels.json.
"""
import sys, os, math, random, json, importlib
HERE = os.path.dirname(os.path.abspath(globals().get("__file__", r"D:\Blender-DigitalNusantara\scripts\x.py")))
sys.path.insert(0, HERE)
import common as C
importlib.reload(C)
import texreal as TR
importlib.reload(TR)
import build_properti as BP
importlib.reload(BP)
import build_fasilitas as FS
importlib.reload(FS)
import build_rumah as BR
importlib.reload(BR)
import bpy
import numpy as np
from mathutils import Matrix, Vector

limb, finish, add_text = BP.limb, BP.finish, FS.add_text
RX90 = Matrix.Rotation(math.radians(90), 4, "X")
I4 = Matrix.Identity(4)


def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def RZ(a):
    return Matrix.Rotation(a, 4, "Z")


# ----------------------------------------------------------------- material
def mats():
    M = FS.mats()
    for k, v in BR.mats().items():
        M["r_" + k] = v
    M["plank"] = TR.pbr("M_plank_wall", TR.wood("#8a6440", seed=91, planks=10, vertical=False), normal=0.35, relief=4)
    M["plank_dk"] = TR.pbr("M_plank_floor", TR.wood("#5e4128", seed=92, planks=6, vertical=False), normal=0.35, relief=4)
    M["zinc_rust"] = C.material("M_zinc_rust", "#8a6a52", 0.6, 0.3, image=BP.tex_rows_v("T_zinc_rust", "#94735a", "#6e5442"))
    M["iron"] = C.material("M_besi_hitam", "#24272b", 0.45, 0.6)
    M["wall3"] = TR.pbr("M_wall_lv3", TR.plaster("#eeebe4", seed=93), normal=0.1, relief=3)
    M["clad"] = TR.pbr("M_wood_cladding", TR.wood("#7b5536", seed=94, planks=12, vertical=True), normal=0.3, relief=4)
    M["roof_flat"] = C.material("M_carport_roof", "#5f676d", 0.4, 0.5)
    M["mart_g"] = C.material("M_mart_green", "#1f6b4a", 0.5)
    M["mart_o"] = C.material("M_mart_orange", "#e08a2e", 0.5)
    M["cab"] = C.material("M_fdt_cabinet", "#6b8577", 0.5)
    M["genset"] = C.material("M_genset_green", "#3f5f45", 0.55)
    M["tarp_b"] = C.material("M_tarp_blue", "#3a6fa8", 0.7)
    M["tarp_o"] = C.material("M_tarp_orange", "#d9772f", 0.7)
    M["tarp_g"] = C.material("M_tarp_green", "#4f8a45", 0.7)
    M["cross"] = C.material("M_cross_red", "#c8322b", 0.5)
    M["navy_t"] = C.material("M_sign_text_dark", "#2a3b57", 0.5)
    M["glass_cw"] = C.material("M_glass_curtain", "#4a6577", 0.08, 0.3)
    M["tire"] = C.material("M_tire", "#1d1d1f", 0.9)
    M["rim"] = C.material("M_rim", "#b9bcc0", 0.35, 0.8)
    M["beacon"] = C.material("M_beacon", "#f08a1c", 0.3, emission=("#ff9a2a", 1.5))
    rng = random.Random(5)
    M["goods"] = [C.material("M_goods_%d" % i, c, 0.5) for i, c in enumerate(["#d8442f", "#f0c43a", "#2f6fb5", "#3f9d4b", "#e47b2a", "#f2f0e8"])]
    M["produce"] = [C.material("M_produce_%d" % i, c, 0.6) for i, c in enumerate(["#c8402c", "#e7a23a", "#5f9a35", "#8a4a8f", "#e4d36b"])]
    return M


# ----------------------------------------------------------------- helper bangunan
def txt(mb, text, size, m, F, u, z, y=-0.13):
    add_text(mb, text, size, m, F @ T(u, y, z) @ RX90)


def sign_board(mb, M, F, u0, u1, z0, z1, text, size, bg="sign", fg="sign_text", y=-0.12):
    mb.box(u0, y, z0, u1, 0, z1, M[bg], F, sides="-y+x-x")
    txt(mb, text, size, M[fg], F, (u0 + u1) / 2, (z0 + z1) / 2, y=y - 0.01)


def win(mb, M, F, u, z0, ww, wh, frame="frame", glass="glass", mull=True):
    s = "-y+x-x"
    mb.box(u - ww / 2 - 0.07, -0.05, z0 - 0.07, u + ww / 2 + 0.07, 0, z0 + wh + 0.07, M[frame], F, sides=s)
    mb.box(u - ww / 2, -0.07, z0, u + ww / 2, -0.04, z0 + wh, M[glass], F, sides=s, top=False)
    if mull:
        mb.box(u - 0.02, -0.09, z0, u + 0.02, -0.05, z0 + wh, M[frame], F, sides=s)


def shutter_window(mb, M, F, u, z0, ww, wh):
    """Jendela kayu dengan daun jendela terbuka (rumah papan)."""
    s = "-y+x-x"
    mb.box(u - ww / 2 - 0.07, -0.05, z0 - 0.07, u + ww / 2 + 0.07, 0, z0 + wh + 0.07, M["wood_dk"], F, sides=s)
    mb.box(u - ww / 2, -0.06, z0, u + ww / 2, -0.04, z0 + wh, M["glass"], F, sides=s, top=False)
    for sx in (-1, 1):
        x0 = u + sx * (ww / 2 + 0.07)
        x1 = x0 + sx * ww / 2
        mb.box(min(x0, x1), -0.09, z0, max(x0, x1), -0.05, z0 + wh, M["wood"], F, sides=s)


def gable(mb, w, d, z, h, over, mroof, mgable, mridge=None, F=I4, gables=True):
    """Atap pelana, bubungan sepanjang sumbu Y lokal (lereng menghadap +-X)."""
    a, b = w / 2 + over, d / 2 + over
    ze = z - over * h / (w / 2)
    mb.face([(-a, -b, ze), (0, -b, z + h), (0, b, z + h), (-a, b, ze)], mroof, F)
    mb.face([(a, b, ze), (0, b, z + h), (0, -b, z + h), (a, -b, ze)], mroof, F)
    mb.face([(-a, b, ze), (0, b, z + h), (0, -b, z + h), (-a, -b, ze)], mroof, F)    # sisi bawah (teritis)
    mb.face([(a, -b, ze), (0, -b, z + h), (0, b, z + h), (a, b, ze)], mroof, F)
    if gables:
        mb.face([(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (0, -d / 2, z + h)], mgable, F)
        mb.face([(w / 2, d / 2, z), (-w / 2, d / 2, z), (0, d / 2, z + h)], mgable, F)
    if mridge is not None:
        mb.box(-0.1, -b - 0.02, z + h - 0.05, 0.1, b + 0.02, z + h + 0.08, mridge, F)


def hip(mb, w, d, z, h, over, mroof, mridge, mfascia, F=I4):
    """Atap limas (seperti BR.hip_roof) dengan transform F."""
    a, b = w / 2 + over, d / 2 + over
    c = [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]
    if d >= w:
        r0, r1 = (0, -(b - a), z + h), (0, b - a, z + h)
        mb.face([c[0], c[1], r0], mroof, F)
        mb.face([c[1], c[2], r1, r0], mroof, F)
        mb.face([c[2], c[3], r1], mroof, F)
        mb.face([c[3], c[0], r0, r1], mroof, F)
        mb.box(-0.09, r0[1] - 0.05, z + h - 0.06, 0.09, r1[1] + 0.05, z + h + 0.07, mridge, F)
        rr = [r0, r0, r1, r1]
    else:
        r0, r1 = (-(a - b), 0, z + h), (a - b, 0, z + h)
        mb.face([c[0], c[1], r1, r0], mroof, F)
        mb.face([c[1], c[2], r1], mroof, F)
        mb.face([c[2], c[3], r0, r1], mroof, F)
        mb.face([c[3], c[0], r0], mroof, F)
        mb.box(r0[0] - 0.05, -0.09, z + h - 0.06, r1[0] + 0.05, 0.09, z + h + 0.07, mridge, F)
        rr = [r0, r1, r1, r0]
    ft = 0.16
    cb = [(-a, -b), (a, -b), (a, b), (-a, b)]
    for i in range(4):
        (x0, y0), (x1, y1) = cb[i], cb[(i + 1) % 4]
        mb.face([(x0, y0, z - ft), (x1, y1, z - ft), (x1, y1, z), (x0, y0, z)], mfascia, F)
    mb.face([(x, y, z - ft) for x, y in reversed(cb)], mfascia, F)
    for (cx, cy, cz), (rx, ry, rz) in zip(c, rr):
        v = Vector((rx - cx, ry - cy, rz - cz))
        Mx = F @ T(cx, cy, cz) @ v.to_track_quat("Z", "X").to_matrix().to_4x4()
        mb.box(-0.06, -0.06, 0, 0.06, 0.06, v.length, mridge, Mx, sides="-y+x+y-x", top=False)


def flat_roof_parapet(mb, M, w, d, h, wall="white", F=I4, par=0.6):
    mb.box(-w / 2 + 0.2, -d / 2 + 0.2, h - 0.2, w / 2 - 0.2, d / 2 - 0.2, h + 0.05, M["roof"], F, sides="")
    t = 0.22
    for x0, y0, x1, y1 in ((-w / 2 - 0.05, -d / 2 - 0.05, w / 2 + 0.05, -d / 2 + t), (-w / 2 - 0.05, d / 2 - t, w / 2 + 0.05, d / 2 + 0.05),
                           (-w / 2 - 0.05, -d / 2, -w / 2 + t, d / 2), (w / 2 - t, -d / 2, w / 2 + 0.05, d / 2)):
        mb.box(x0, y0, h, x1, y1, h + par, M[wall], F)
    mb.box(-w / 2 - 0.08, -d / 2 - 0.08, h + par, w / 2 + 0.08, d / 2 + 0.08, h + par + 0.07, M["frame"], F, sides="-y+x+y-x", top=False)


def railing(mb, m, x0, x1, y, z0, hgt=1.0, step=0.14, F=I4):
    mb.box(x0, y - 0.03, z0 + hgt - 0.05, x1, y + 0.03, z0 + hgt, m, F)
    mb.box(x0, y - 0.025, z0 + 0.08, x1, y + 0.025, z0 + 0.12, m, F)
    n = max(2, int((x1 - x0) / step))
    for i in range(n + 1):
        xx = x0 + (x1 - x0) * i / n
        mb.box(xx - 0.015, y - 0.015, z0, xx + 0.015, y + 0.015, z0 + hgt, m, F)


def parking_lines(mb, M, x0, y0, n, bay_w=2.6, bay_d=5.0, z=0.21):
    for i in range(n + 1):
        x = x0 + i * bay_w
        mb.box(x - 0.06, y0, z - 0.005, x + 0.06, y0 + bay_d, z, M["white_p"], sides="")


def wheel(mb, M, x, y, z, r=0.33, wdt=0.22):
    Mw = T(x, y, z) @ Matrix.Rotation(math.radians(90), 4, "X")
    mb.cyl(r, -wdt / 2, wdt / 2, M["tire"], seg=14, M=Mw, top=True, bottom=True, smooth=True)
    mb.cyl(r * 0.55, -wdt / 2 - 0.01, wdt / 2 + 0.01, M["rim"], seg=10, M=Mw, top=True, bottom=True, smooth=False)


def flagpole(mb, M, x, y, H=7.0):
    mb.box(x - 0.35, y - 0.35, 0, x + 0.35, y + 0.35, 0.3, M["conc"])
    limb(mb, (x, y, 0.3), (x, y, H), 0.05, 0.035, M["steel"], seg=6)
    mb.box(x + 0.04, y - 0.01, H - 0.9, x + 1.3, y + 0.01, H - 0.48, M["cloth_r"], sides="-y+y")
    mb.box(x + 0.04, y - 0.01, H - 1.32, x + 1.3, y + 0.01, H - 0.9, M["cloth_w"], sides="-y+y")


# ================================================================= RUMAH
def house_lv1(coll, M, loc):
    """Lv1: rumah papan panggung rendah, atap pelana seng, teras kayu kecil, jendela berdaun."""
    mb = C.MB("house_lv1_visual", tex_m=2.0)
    w, d = 5.6, 6.4
    fz = 0.55
    for x in (-w / 2 + 0.2, 0, w / 2 - 0.2):                 # umpak beton
        for y in (-d / 2 + 0.2, 0, d / 2 - 0.2, -d / 2 - 1.3):
            mb.box(x - 0.16, y - 0.16, 0, x + 0.16, y + 0.16, fz - 0.12, M["conc"])
    mb.box(-w / 2 - 0.05, -d / 2 - 1.45, fz - 0.12, w / 2 + 0.05, d / 2 + 0.05, fz, M["plank_dk"])   # lantai + teras
    wt = fz + 2.6
    mb.box(-w / 2, -d / 2, fz, w / 2, d / 2, wt, M["plank"], top=False)
    for (x, y) in ((-w / 2, -d / 2), (w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2)):   # tiang sudut
        mb.box(x - 0.07, y - 0.07, fz, x + 0.07, y + 0.07, wt, M["wood_dk"])
    F = BR.facade_M("front", w, d)
    s = "-y+x-x"
    du = -0.9
    mb.box(du - 0.5, -0.05, fz, du + 0.5, 0, fz + 2.05, M["wood_dk"], F, sides=s)
    mb.box(du - 0.42, -0.07, fz, du + 0.42, -0.04, fz + 1.98, M["r_door"], F, sides=s)
    shutter_window(mb, M, F, 1.3, fz + 1.0, 0.8, 0.9)
    for u in (-1.5, 1.5):
        shutter_window(mb, M, BR.facade_M("right", w, d), u, fz + 1.0, 0.8, 0.9)
    shutter_window(mb, M, BR.facade_M("left", w, d), 0, fz + 1.0, 0.8, 0.9)
    # teras: tiang + pagar kayu + tangga
    for x in (-w / 2 + 0.1, w / 2 - 0.1):
        mb.box(x - 0.07, -d / 2 - 1.38, fz, x + 0.07, -d / 2 - 1.24, wt - 0.15, M["wood_dk"])
    railing(mb, M["wood"], 0.0, w / 2 - 0.1, -d / 2 - 1.31, fz, hgt=0.8, step=0.25)
    mb.box(du - 0.55, -d / 2 - 1.85, 0, du + 0.55, -d / 2 - 1.45, 0.28, M["plank_dk"])
    # atap seng pelana (bubungan sepanjang Y) + atap teras
    gable(mb, w, d, wt, 1.7, 0.45, M["zinc_rust"], M["plank"], M["galv"])
    mb.face([(-w / 2 - 0.25, -d / 2, wt + 0.05), (-w / 2 - 0.25, -d / 2 - 1.6, wt - 0.35), (w / 2 + 0.25, -d / 2 - 1.6, wt - 0.35), (w / 2 + 0.25, -d / 2, wt + 0.05)], M["zinc_rust"])
    mb.face([(w / 2 + 0.25, -d / 2, wt + 0.05), (w / 2 + 0.25, -d / 2 - 1.6, wt - 0.35), (-w / 2 - 0.25, -d / 2 - 1.6, wt - 0.35), (-w / 2 - 0.25, -d / 2, wt + 0.05)], M["zinc_rust"])
    # tempayan air & kursi kayu di teras
    mb.cyl(0.28, 0, 0.55, M["r_brick"], seg=10, M=T(w / 2 + 0.6, -d / 2 + 0.6, 0), r_top=0.22, top=True)
    mb.box(0.6, -d / 2 - 1.1, fz, 1.6, -d / 2 - 0.75, fz + 0.45, M["wood"])
    return finish(mb, coll, "house_lv1", loc)


def house_lv3(coll, M, loc):
    """Lv3: rumah 2 lantai, balkon besi, aksen kayu lantai atas, carport, pagar besi, toren & parabola."""
    mb = C.MB("house_lv3_visual", tex_m=2.0)
    w, d = 6.6, 8.0
    pl = 0.35
    z1 = pl + 3.0
    z2 = z1 + 0.22
    z3 = z2 + 2.9
    mb.box(-w / 2 - 0.2, -d / 2 - 0.2, 0, w / 2 + 0.2, d / 2 + 0.2, pl, M["r_plinth"])
    mb.box(-w / 2, -d / 2, pl, w / 2, d / 2, z1, M["wall3"], top=False)
    mb.box(-w / 2 - 0.1, -d / 2 - 0.1, z1, w / 2 + 0.1, d / 2 + 0.1, z2, M["r_fascia"])        # lis lantai
    mb.box(-w / 2, -d / 2, z2, w / 2, d / 2, z3, M["wall3"], top=False)
    Ff = BR.facade_M("front", w, d)
    mb.box(-w / 2 - 0.01, -0.03, z2, -0.4, 0, z3, M["clad"], Ff, sides="-y")                    # aksen kayu atas
    BR.door(mb, Ff, -1.6, pl, {**{k[2:]: v for k, v in M.items() if k.startswith("r_")}}, dw=1.1, dh=2.2)
    MR = {k[2:]: v for k, v in M.items() if k.startswith("r_")}
    win(mb, M, Ff, 1.2, pl + 0.9, 2.2, 1.5)
    BR.window(mb, Ff, -1.8, z2 + 0.9, 1.1, 1.3, MR)
    # pintu balkon kaca + balkon
    win(mb, M, Ff, 1.4, z2, 1.8, 2.2)
    mb.box(-0.3, -d / 2 - 1.2, z1 - 0.05, 3.1, -d / 2, z1 + 0.15, M["r_fascia"], bottom=True)
    railing(mb, M["iron"], -0.3, 3.1, -d / 2 - 1.17, z2 - 0.05, hgt=1.0, step=0.12)
    for u in (-d / 2 + 2.0, d / 2 - 2.2):
        BR.window(mb, BR.facade_M("right", w, d), u, pl + 1.0, 1.1, 1.25, MR)
        BR.window(mb, BR.facade_M("right", w, d), u, z2 + 0.9, 1.1, 1.25, MR)
    BR.window(mb, BR.facade_M("left", w, d), 0, z2 + 0.9, 1.1, 1.25, MR)
    BR.window(mb, BR.facade_M("left", w, d), 0, pl + 1.0, 1.1, 1.25, MR)
    BR.window(mb, BR.facade_M("back", w, d), 0, z2 + 1.0, 1.0, 1.0, MR)
    mb.box(-2.2, -d / 2 - 0.55, 0, -1.0, -d / 2 - 0.2, 0.18, M["r_plinth"])
    hip(mb, w, d, z3, (min(w, d) / 2 + 0.6) * 0.62, 0.6, M["r_roof_t"], M["r_ridge_t"], M["r_fascia"])
    # carport di sisi kanan (+X)
    cx0, cx1 = w / 2 + 0.05, w / 2 + 2.9
    mb.box(cx0, -d / 2 - 2.0, 0, cx1, d / 2 - 1.0, 0.12, M["conc"])
    for y in (-d / 2 - 1.8, d / 2 - 1.3):
        mb.box(cx1 - 0.2, y - 0.08, 0.12, cx1 - 0.04, y + 0.08, 2.75, M["iron"])
    mb.box(cx0, -d / 2 - 2.0, 2.75, cx1 + 0.1, d / 2 - 1.0, 2.85, M["roof_flat"], bottom=True)
    mb.box(cx1 - 0.1, -d / 2 - 2.0, 2.6, cx1 + 0.1, d / 2 - 1.0, 2.85, M["iron"])
    # toren air + parabola kecil di atap carport
    mb.cyl(0.45, 2.85, 3.95, M["mart_o"], seg=12, M=T(cx0 + 1.3, d / 2 - 2.0, 0))
    dish_c = Vector((cx0 + 1.4, -1.2, 3.45))
    nrm = Vector((0.4, -1.0, 0.9)).normalized()
    Md = T(*dish_c) @ nrm.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mb.cyl(0.06, 0.0, 0.16, M["dish"], seg=14, M=Md, r_top=0.42, top=False, bottom=True, smooth=True)
    limb(mb, (dish_c.x, dish_c.y, 2.85), dish_c, 0.03, 0.03, M["metal"], seg=6)
    mb.box(-w / 2 - 0.45, 0.4, pl + 2.2, -w / 2, 1.3, pl + 2.75, M["dish"])     # unit AC luar
    # pagar besi depan + pilar bata, gerbang geser di carport
    fy = -d / 2 - 2.3
    for px in (-w / 2 - 0.4, -2.6, -0.6, cx0 - 0.1, cx1 + 0.2):
        mb.box(px - 0.18, fy - 0.18, 0, px + 0.18, fy + 0.18, 1.5, M["r_brick"])
        mb.box(px - 0.22, fy - 0.22, 1.5, px + 0.22, fy + 0.22, 1.58, M["r_fascia"])
    for a0, a1 in ((-w / 2 - 0.22, -2.78), (-0.42, cx0 - 0.28), (cx0 + 0.08, cx1 + 0.02)):
        mb.box(a0, fy - 0.08, 0, a1, fy + 0.08, 0.45, M["r_brick"])
        railing(mb, M["iron"], a0, a1, fy, 0.45, hgt=0.95, step=0.13)
    for sx in (-w / 2 - 0.4, cx1 + 0.2):
        mb.box(sx - 0.06, fy, 0, sx + 0.06, -d / 2 - 0.2, 0.45, M["r_brick"])
    return finish(mb, coll, "house_lv3", loc)


# ================================================================= KANTOR ISP
def office_lv1(coll, M, loc):
    """Lv1: ruko kecil 1 lantai, rolling door setengah terbuka, spanduk 'NUSANTARA NET', antena sektor."""
    mb = C.MB("office_lv1_visual", tex_m=2.0)
    w, d, h = 5.6, 7.0, 3.7
    mb.box(-w / 2 - 0.2, -d / 2 - 1.2, 0, w / 2 + 0.2, d / 2 + 0.2, 0.25, M["conc"])
    mb.box(-w / 2, -d / 2, 0.25, w / 2, d / 2, h, M["plaster"], top=False)
    flat_roof_parapet(mb, M, w, d, h, wall="plaster", par=0.5)
    F = BR.facade_M("front", w, d)
    s = "-y+x-x"
    # bukaan toko: rolling door (setengah) + interior gelap + meja & rak router
    mb.box(-2.3, -0.02, 0.25, 1.4, 0, 2.9, M["dark"], F, sides="-y")
    mb.box(-2.35, -0.12, 1.9, 1.45, -0.02, 2.95, M["zinc"], F, sides="-y+x-x", bottom=True)
    mb.box(-2.0, -0.6, 0.25, 0.6, -0.1, 1.1, M["wood"], F)                        # meja layanan
    mb.box(-1.6, -0.5, 1.1, -1.1, -0.2, 1.45, M["dark"], F)                       # monitor
    mb.box(0.2, -0.45, 1.1, 0.5, -0.25, 1.2, M["dish"], F)                        # router
    win(mb, M, F, 2.2, 1.0, 0.9, 1.3)
    # spanduk kain di atas bukaan
    mb.box(-2.6, -0.06, 3.0, 2.6, -0.03, 3.6, M["cloth_w"], F, sides="-y")
    mb.box(-2.6, -0.065, 3.0, 2.6, -0.06, 3.08, M["cloth_r"], F, sides="-y")
    txt(mb, "NUSANTARA NET", 0.34, M["navy_t"], F, 0, 3.33, y=-0.075)
    # tiang antena sektor kecil di atap
    limb(mb, (1.5, 1.5, h), (1.5, 1.5, h + 4.0), 0.05, 0.04, M["galv"], seg=6)
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        Ma = T(1.5 + 0.14 * math.cos(a), 1.5 + 0.14 * math.sin(a), h + 3.0) @ RZ(a + math.pi / 2)
        mb.box(-0.08, -0.03, 0, 0.08, 0.03, 0.75, M["dish"], Ma)
    mb.box(-2.0, 1.0, h + 0.05, -1.0, 2.0, h + 0.25, M["metal"])
    mb.cyl(0.4, h + 0.05, h + 1.0, M["dark"], seg=12, M=T(-1.5, -1.3, 0))        # toren
    # papan kecil di depan + kursi tunggu
    limb(mb, (w / 2 - 0.2, -d / 2 - 1.0, 0.25), (w / 2 - 0.2, -d / 2 - 1.0, 2.1), 0.03, 0.03, M["metal"], seg=6)
    mb.box(w / 2 - 0.85, -d / 2 - 1.06, 1.5, w / 2 + 0.45, -d / 2 - 0.98, 2.1, M["sign"], sides="-y+x-x")
    txt(mb, "WiFi", 0.26, M["sign_text"], T(0, 0, 0), w / 2 - 0.2, 1.8, y=-d / 2 - 1.08)
    mb.box(-2.4, -d / 2 - 0.9, 0.25, -1.0, -d / 2 - 0.5, 0.7, M["plastic_r"])
    return finish(mb, coll, "office_lv1", loc)


def office_lv3(coll, M, loc):
    """Lv3: kantor pusat 3 lantai: pita kaca per lantai, kanopi masuk, menara atap, genset, parkir, tiang bendera."""
    mb = C.MB("office_lv3_visual", tex_m=3.0)
    w, d = 14.0, 10.0
    fh = 3.6
    nf = 3
    H = 0.4 + fh * nf
    mb.box(-w / 2 - 6.5, -d / 2 - 9.0, 0, w / 2 + 1.5, d / 2 + 1.0, 0.2, M["conc"])              # halaman/parkir
    mb.box(-w / 2 - 0.3, -d / 2 - 0.3, 0.2, w / 2 + 0.3, d / 2 + 0.3, 0.45, M["plinth"])
    mb.box(-w / 2, -d / 2, 0.45, w / 2, d / 2, H, M["white"], top=False)
    flat_roof_parapet(mb, M, w, d, H, wall="white", par=0.9)
    F = BR.facade_M("front", w, d)
    Fr = BR.facade_M("right", w, d)
    s = "-y+x-x"
    for f in range(nf):
        z0 = 0.45 + f * fh
        # pita kaca menerus + mullion
        for Fx, L in ((F, w), (Fr, d)):
            u0, u1 = -L / 2 + 0.8, L / 2 - 0.8
            if f == 0 and Fx is F:
                u0 = -L / 2 + 4.6
            mb.box(u0, -0.06, z0 + 0.8, u1, -0.02, z0 + fh - 0.5, M["glass_cw"], Fx, sides=s, top=False)
            n = int((u1 - u0) / 1.3)
            for i in range(n + 1):
                uu = u0 + (u1 - u0) * i / n
                mb.box(uu - 0.04, -0.1, z0 + 0.8, uu + 0.04, -0.03, z0 + fh - 0.5, M["frame"], Fx, sides=s)
            mb.box(u0 - 0.05, -0.12, z0 + fh - 0.5, u1 + 0.05, -0.02, z0 + fh - 0.4, M["frame"], Fx, sides=s)
            mb.box(u0 - 0.05, -0.12, z0 + 0.72, u1 + 0.05, -0.02, z0 + 0.8, M["frame"], Fx, sides=s)
    # lobi kaca + kanopi + tangga
    mb.box(-w / 2 + 0.8, -0.06, 0.45, -w / 2 + 4.2, -0.02, 3.4, M["glass_cw"], F, sides=s, top=False)
    for uu in (-w / 2 + 0.8, -w / 2 + 2.5, -w / 2 + 4.2):
        mb.box(uu - 0.05, -0.1, 0.45, uu + 0.05, -0.03, 3.4, M["frame"], F, sides=s)
    mb.box(-w / 2 + 0.2, -2.6, 3.5, -w / 2 + 4.8, 0, 3.75, M["white"], F, bottom=True, sides=s)
    for uu in (-w / 2 + 0.4, -w / 2 + 4.6):
        mb.box(uu - 0.08, -2.5, 0.2, uu + 0.08, -2.34, 3.5, M["steel"], F)
    mb.box(-w / 2 + 0.6, -1.8, 0.2, -w / 2 + 4.4, -0.3, 0.45, M["plinth"], F)
    # papan nama besar di parapet
    sign_board(mb, M, F, -4.0, 4.0, H + 0.05, H + 0.85, "NUSANTARA NET", 0.6)
    # menara atap kecil + parabola + AC
    tz = H + 0.05
    tb = Vector((w / 2 - 2.0, d / 2 - 2.0, tz))
    for (dx, dy) in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
        limb(mb, tb + Vector((dx, dy, 0)), tb + Vector((dx * 0.3, dy * 0.3, 7.0)), 0.05, 0.04, M["galv"], seg=4, smooth=False)
    for zz in (2.0, 4.0, 6.0):
        k = 1 - 0.7 * zz / 7.0
        mb.box(tb.x - 0.5 * k, tb.y - 0.5 * k, tz + zz, tb.x + 0.5 * k, tb.y + 0.5 * k, tz + zz + 0.06, M["galv"], sides="-y+x+y-x")
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        Ma = T(tb.x + 0.25 * math.cos(a), tb.y + 0.25 * math.sin(a), tz + 5.5) @ RZ(a + math.pi / 2)
        mb.box(-0.1, -0.04, 0, 0.1, 0.04, 1.2, M["dish"], Ma)
    for (dc, nv) in ((Vector((-3.0, 1.5, tz + 1.0)), Vector((-1, -1, 1.1))), (Vector((0.5, 2.5, tz + 0.9)), Vector((1, -0.6, 1.0)))):
        nrm = nv.normalized()
        Md = T(*dc) @ nrm.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mb.cyl(0.12, 0.0, 0.3, M["dish"], seg=16, M=Md, r_top=0.85, top=False, bottom=True, smooth=True)
        limb(mb, (dc.x, dc.y, tz), dc, 0.05, 0.05, M["metal"], seg=6)
    for i in range(4):
        mb.box(-5.5 + i * 1.4, -2.5, tz, -4.6 + i * 1.4, -1.7, tz + 0.7, M["dish"])
    # genset kontainer + parkir + tiang bendera
    mb.box(w / 2 + 0.2, -d / 2 + 0.5, 0.2, w / 2 + 1.4, -d / 2 + 3.5, 1.9, M["genset"])
    parking_lines(mb, M, -w / 2 - 1.0, -d / 2 - 8.5, 6, bay_w=2.6, bay_d=5.0)
    for i, x in enumerate((-w / 2 - 5.5, -w / 2 - 4.5, -w / 2 - 3.5)):
        flagpole(mb, M, x, -d / 2 - 1.5, H=7.5 - 0.5 * i)
    return finish(mb, coll, "office_lv3", loc)


# ================================================================= ODP
def odp_lv1(coll, M, loc):
    """Lv1: tiang kayu 6.5 m, kotak ODP kecil, 2 kabel drop."""
    mb = C.MB("odp_lv1_visual", tex_m=2.0)
    mb.cyl(0.11, 0, 6.5, M["wood_dk"], seg=8, r_top=0.08)
    mb.box(-0.55, -0.04, 6.0, 0.55, 0.04, 6.1, M["wood_dk"], bottom=True)
    for x in (-0.45, 0.45):
        mb.cyl(0.03, 6.1, 6.22, M["dish"], seg=6, M=T(x, 0, 0))
    mb.box(-0.13, -0.27, 2.3, 0.13, -0.11, 2.7, M["odp"], bottom=True)
    mb.box(-0.09, -0.28, 2.5, 0.09, -0.27, 2.6, M["label"], sides="-y", top=False)
    for z in (2.25, 2.75):
        mb.cyl(0.12, z, z + 0.03, M["dark"], seg=8, top=False)
    for i, (dx, dy) in enumerate(((-0.7, -0.8), (0.7, -0.7))):
        a = Vector((-0.05 + i * 0.1, -0.2, 2.3))
        dv = Vector((dx, dy, 0)).normalized()
        pts = [a + dv * (1.3 * t) + Vector((0, 0, -0.22 * math.sin(math.pi * t) + 0.3 * t)) for t in (0, 0.33, 0.66, 1.0)]
        for p, q in zip(pts, pts[1:]):
            limb(mb, p, q, 0.012, 0.012, M["cable"], seg=4, smooth=False)
    limb(mb, (0, -0.11, 2.7), (0, -0.1, 6.0), 0.014, 0.014, M["cable"], seg=4, smooth=False)
    mb.box(-0.25, -0.25, 0, 0.25, 0.25, 0.12, M["conc"])
    return finish(mb, coll, "odp_lv1", loc, dims=(0.5, 0.5, 6.5))


def odp_lv3(coll, M, loc):
    """Lv3: tiang besi galvanis 9 m, 2 ODP + slack, kabinet FDT di kaki tiang, plat peringatan."""
    mb = C.MB("odp_lv3_visual", tex_m=2.0)
    mb.box(-0.9, -0.5, 0, 0.9, 0.5, 0.2, M["conc"])
    mb.cyl(0.13, 0.2, 9.0, M["galv"], seg=8, r_top=0.085, smooth=False)
    mb.box(-0.8, -0.05, 8.4, 0.8, 0.05, 8.52, M["galv"], bottom=True)
    for x in (-0.7, 0.0, 0.7):
        mb.cyl(0.035, 8.52, 8.66, M["dark"], seg=6, M=T(x, 0, 0))
    for (Rm, z) in ((I4, 3.0), (RZ(math.pi / 2), 3.9)):
        mb.box(-0.21, -0.36, z, 0.21, -0.14, z + 0.66, M["odp"], Rm, bottom=True)
        mb.box(-0.19, -0.375, z + 0.03, 0.19, -0.36, z + 0.63, M["odp"], Rm, sides="-y+x-x", top=False)
        mb.box(-0.13, -0.38, z + 0.4, 0.13, -0.375, z + 0.52, M["label"], Rm, sides="-y", top=False)
        mb.cyl(0.14, z - 0.05, z - 0.01, M["dark"], seg=10, top=False)
        mb.cyl(0.14, z + 0.67, z + 0.71, M["dark"], seg=10, top=False)
    pts = [Vector((0.3 * math.cos(t), -0.2 + 0.3 * math.sin(t) * 0.5, 6.6 + 0.3 * math.sin(t))) for t in [2 * math.pi * k / 10 for k in range(11)]]
    for p, q in zip(pts, pts[1:]):
        limb(mb, p, q, 0.02, 0.02, M["cable"], seg=4, smooth=False)
    limb(mb, (0, -0.14, 3.66), (0, -0.12, 8.4), 0.018, 0.018, M["cable"], seg=4, smooth=False)
    for i, (dx, dy) in enumerate(((-0.7, -0.8), (0.0, -1.0), (0.8, -0.6), (1.0, 0.2))):
        a = Vector((-0.12 + i * 0.08, -0.26, 3.02))
        dv = Vector((dx, dy, 0)).normalized()
        pts = [a + dv * (1.4 * t) + Vector((0, 0, -0.25 * math.sin(math.pi * t) + 0.35 * t)) for t in (0, 0.33, 0.66, 1.0)]
        for p, q in zip(pts, pts[1:]):
            limb(mb, p, q, 0.012, 0.012, M["cable"], seg=4, smooth=False)
    # kabinet FDT + pipa kabel ke tiang
    mb.box(0.25, -0.45, 0.2, 0.85, 0.05, 1.55, M["cab"], bottom=False)
    mb.box(0.27, -0.46, 0.25, 0.83, -0.45, 1.5, M["cab"], sides="-y", top=False)
    mb.box(0.4, -0.47, 1.15, 0.7, -0.46, 1.35, M["label"], sides="-y", top=False)
    mb.box(0.22, -0.48, 1.55, 0.88, 0.08, 1.6, M["galv"], bottom=True)
    limb(mb, (0.3, -0.1, 0.6), (0.08, -0.08, 0.9), 0.03, 0.03, M["dark"], seg=6)
    mb.box(-0.12, -0.15, 1.8, 0.12, -0.13, 2.1, M["mart_o"], sides="-y")          # plat peringatan
    return finish(mb, coll, "odp_lv3", loc, dims=(1.8, 1.0, 9.0))


# ================================================================= BTS
def lattice(mb, M, H, b0, b1, nseg, z0=0.0):
    hw = lambda z: b0 + (b1 - b0) * (z / H)
    corners = lambda z: [(-hw(z), -hw(z), z0 + z), (hw(z), -hw(z), z0 + z), (hw(z), hw(z), z0 + z), (-hw(z), hw(z), z0 + z)]
    for s in range(nseg):
        za, zb = H * s / nseg, H * (s + 1) / nseg
        col = M["red"] if s % 2 == 0 else M["white_p"]
        A, B = corners(za), corners(zb)
        for i in range(4):
            j = (i + 1) % 4
            limb(mb, A[i], B[i], 0.1, 0.09, col, seg=4, smooth=False)
            limb(mb, B[i], B[j], 0.04, 0.04, M["galv"], seg=4, smooth=False)
            limb(mb, A[i], B[j], 0.03, 0.03, M["galv"], seg=4, smooth=False)
            limb(mb, A[j], B[i], 0.03, 0.03, M["galv"], seg=4, smooth=False)
    return hw


def sectors(mb, M, z, r, n_per=2, H=2.2, arms=3):
    for k in range(arms):
        a = math.radians(-60 + 360 / arms * k)
        Rz = T(0, 0, z) @ RZ(a)
        mb.box(r - 0.05, -0.05, 0.0, r, 0.05, H + 0.2, M["galv"], Rz)
        for i in range(n_per):
            o = (i - (n_per - 1) / 2) * 0.45
            mb.box(r + 0.05, o - 0.15, 0.4, r + 0.17, o + 0.15, H, M["dish"], Rz, bottom=True)


def fence_sq(mb, M, f0, H=2.3):
    for (a, b, c2, d2) in ((-f0, -f0, f0, -f0), (f0, -f0, f0, f0), (f0, f0, -f0, f0), (-f0, f0, -f0, -f0)):
        n = max(4, int(abs(c2 - a + d2 - b) / 1.2))
        for k in range(n + 1):
            x, y = a + (c2 - a) * k / n, b + (d2 - b) * k / n
            mb.box(x - 0.04, y - 0.04, 0.2, x + 0.04, y + 0.04, H, M["galv"])
        for zz in (0.35, H * 0.55, H - 0.05):
            mb.box(min(a, c2) - 0.02, min(b, d2) - 0.02, zz, max(a, c2) + 0.02, max(b, d2) + 0.02, zz + 0.04, M["galv"])


def bts_lv1(coll, M, loc):
    """Lv1: monopole 18 m, 3 sektor, kabinet outdoor, pagar 5 x 5 m."""
    mb = C.MB("bts_lv1_visual", tex_m=2.0)
    H = 18.0
    mb.box(-2.6, -2.6, 0, 2.6, 2.6, 0.2, M["conc"])
    mb.box(-0.6, -0.6, 0.2, 0.6, 0.6, 0.6, M["conc"])
    mb.cyl(0.32, 0.6, H, M["galv"], seg=12, r_top=0.16)
    for z in (H * 0.33, H * 0.66):
        mb.cyl(0.36, z, z + 0.12, M["galv"], seg=12)
    mb.cyl(0.9, H - 0.1, H, M["galv"], seg=12, bottom=True)
    sectors(mb, M, H, 0.85, n_per=1, H=1.8)
    limb(mb, (0, 0, H), (0, 0, H + 2.5), 0.04, 0.02, M["galv"], seg=4)
    mb.blob((0, 0, H + 2.55), 0.12, M["av_light"], subdiv=1, jitter=0)
    mb.box(0.9, 0.8, 0.2, 1.9, 1.6, 1.9, M["odp"])
    mb.box(-1.9, 0.9, 0.2, -1.1, 1.6, 1.4, M["odp"])
    fence_sq(mb, M, 2.5)
    mb.box(-1.0, -2.56, 0.9, 1.0, -2.52, 1.4, M["sign"], sides="-y+x-x+y")
    add_text(mb, "NUSANTARA NET", 0.18, M["sign_text"], T(0, -2.58, 1.15) @ RX90)
    return finish(mb, coll, "bts_lv1", loc, dims=(5.2, 5.2, H))


def bts_lv3(coll, M, loc):
    """Lv3: menara rangka 42 m, 2 tingkat antena, 4 microwave, 2 shelter, genset, pagar 12 x 12 m."""
    mb = C.MB("bts_lv3_visual", tex_m=2.0)
    H = 42.0
    mb.box(-6.2, -6.2, 0, 6.2, 6.2, 0.2, M["conc"])
    hw = lattice(mb, M, H, 3.0, 0.8, 11, z0=0.0)
    for (x, y) in ((-3, -3), (3, -3), (3, 3), (-3, 3)):
        mb.box(x - 0.55, y - 0.55, 0.2, x + 0.55, y + 0.55, 0.7, M["conc"])
    mb.box(-1.6, -1.6, H - 0.1, 1.6, 1.6, H, M["galv"], bottom=True)
    sectors(mb, M, H, 1.35, n_per=3, H=2.4)
    zt2 = H - 6.0
    w2 = hw(zt2)
    mb.box(-w2 - 0.5, -w2 - 0.5, zt2 - 0.1, w2 + 0.5, w2 + 0.5, zt2, M["galv"], bottom=True)
    sectors(mb, M, zt2, w2 + 0.45, n_per=2, H=2.2)
    limb(mb, (0, 0, H), (0, 0, H + 4.0), 0.06, 0.02, M["galv"], seg=4)
    mb.blob((0, 0, H + 4.05), 0.16, M["av_light"], subdiv=1, jitter=0)
    mb.blob((0, 0, H * 0.5 + 0.3), 0.14, M["av_light"], subdiv=1, jitter=0)
    for (z, ang) in ((H * 0.8, -0.4), (H * 0.7, 0.9), (H * 0.6, 2.4), (H * 0.5, -1.9)):
        h = hw(z)
        dv = Vector((math.cos(ang), math.sin(ang), 0))
        p = Vector((dv.x * (h + 0.4), dv.y * (h + 0.4), z))
        Tm = T(*p) @ dv.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mb.cyl(0.7, -0.15, 0.3, M["dish"], seg=14, M=Tm, top=True, bottom=True, smooth=True)
    mb.box(-0.14, -hw(0) + 0.2, 0.7, 0.14, -hw(0) + 0.32, H * 0.95, M["dark"])
    for sx in (-4.8, 1.6):
        mb.box(sx, 2.6, 0.2, sx + 3.2, 5.6, 2.9, M["white"])
        mb.box(sx - 0.1, 2.5, 2.9, sx + 3.3, 5.7, 3.05, M["galv"], bottom=True)
        mb.box(sx + 1.2, 2.55, 0.2, sx + 2.0, 2.6, 2.2, M["galv"], sides="-y")
        mb.box(sx + 3.2, 3.5, 1.3, sx + 3.6, 4.5, 2.0, M["odp"])
    mb.box(3.4, -5.4, 0.2, 5.6, -3.6, 2.0, M["genset"])
    mb.box(3.5, -5.3, 2.0, 3.8, -5.0, 2.6, M["dark"])
    fence_sq(mb, M, 6.1)
    mb.box(-1.6, -6.16, 1.0, 1.6, -6.12, 1.8, M["sign"], sides="-y+x-x+y")
    add_text(mb, "NUSANTARA NET", 0.3, M["sign_text"], T(0, -6.18, 1.4) @ RX90)
    return finish(mb, coll, "bts_lv3", loc, dims=(12.4, 12.4, H))


# ================================================================= WARUNG
def warung_lv1(coll, M, loc):
    """Lv1: lapak kayu di bawah terpal pada tiang bambu, dagangan sederhana, dingklik."""
    mb = C.MB("warung_lv1_visual", tex_m=2.0)
    rng = random.Random(11)
    mb.box(-1.2, -0.45, 0, 1.2, 0.45, 0.85, M["wood"])
    for i in range(10):
        x = -1.05 + i * 0.23
        mb.box(x, -0.3, 0.85, x + 0.18, 0.3, 0.85 + rng.uniform(0.08, 0.22), rng.choice(M["goods"]))
    for (x, y) in ((-1.5, -1.3), (1.5, -1.3), (-1.5, 0.9), (1.5, 0.9)):
        limb(mb, (x, y, 0), (x, y, 2.3 if y > 0 else 2.0), 0.04, 0.035, M["bamboo"], seg=6)
    mb.face([(-1.7, -1.5, 1.95), (1.7, -1.5, 1.95), (1.7, 1.1, 2.3), (-1.7, 1.1, 2.3)], M["tarp_b"])
    mb.face([(-1.7, 1.1, 2.3), (1.7, 1.1, 2.3), (1.7, -1.5, 1.95), (-1.7, -1.5, 1.95)], M["tarp_b"])
    mb.box(-0.4, 0.7, 0, 0.0, 1.0, 0.4, M["plastic_r"])
    for i in range(4):
        mb.box(-1.1 + i * 0.25, -0.5, 1.3, -0.98 + i * 0.25, -0.47, 1.75, rng.choice(M["goods"]))
    limb(mb, (-1.5, -1.3, 1.85), (1.5, -1.3, 1.85), 0.01, 0.01, M["cable"], seg=4)
    mb.box(0.9, -0.8, 0, 1.4, -0.4, 0.55, M["dish"])                     # kotak es / termos
    return finish(mb, coll, "warung_lv1", loc)


def minimarket_lv3(coll, M, loc):
    """Lv3: minimarket kampung 'NUSA MART' (fiktif): kaca depan, pita papan nama, parkir 4 petak, bangku."""
    mb = C.MB("minimarket_lv3_visual", tex_m=2.0)
    w, d, h = 11.0, 9.0, 4.2
    mb.box(-w / 2 - 0.5, -d / 2 - 6.0, 0, w / 2 + 0.5, d / 2 + 0.3, 0.2, M["conc"])
    mb.box(-w / 2, -d / 2, 0.2, w / 2, d / 2, h, M["plaster"], top=False)
    flat_roof_parapet(mb, M, w, d, h, wall="plaster", par=0.7)
    F = BR.facade_M("front", w, d)
    s = "-y+x-x"
    mb.box(-w / 2 + 0.4, -0.06, 0.25, w / 2 - 0.4, -0.02, 3.0, M["glass_cw"], F, sides=s, top=False)
    n = 7
    for i in range(n + 1):
        uu = -w / 2 + 0.4 + (w - 0.8) * i / n
        mb.box(uu - 0.05, -0.1, 0.25, uu + 0.05, -0.03, 3.0, M["frame"], F, sides=s)
    mb.box(-w / 2 + 0.35, -0.12, 3.0, w / 2 - 0.35, -0.02, 3.1, M["frame"], F, sides=s)
    mb.box(-1.0, -0.12, 0.25, 1.0, -0.06, 2.6, M["frame"], F, sides=s)           # pintu
    mb.box(-0.9, -0.14, 0.3, 0.9, -0.12, 2.5, M["glass"], F, sides=s, top=False)
    # rak di balik kaca (terlihat samar)
    rng = random.Random(4)
    for row in range(3):
        y = 1.2 + row * 1.8
        mb.box(-w / 2 + 0.8, y, 0.2, w / 2 - 0.8, y + 0.5, 1.7, M["white_p"], F)
        for k in range(18):
            x = -w / 2 + 0.9 + k * 0.52
            mb.box(x, y - 0.02, 0.4 + 0.45 * (k % 3), x + 0.4, y + 0.02, 0.7 + 0.45 * (k % 3), rng.choice(M["goods"]), F, sides="-y")
    # pita papan nama hijau + garis oranye
    mb.box(-w / 2 - 0.1, -0.25, 3.25, w / 2 + 0.1, 0, h + 0.7, M["mart_g"], F, sides=s)
    mb.box(-w / 2 - 0.1, -0.27, 3.25, w / 2 + 0.1, -0.25, 3.45, M["mart_o"], F, sides="-y")
    txt(mb, "NUSA MART", 0.8, M["text_w"], F, 0, 4.1, y=-0.27)
    mb.box(-w / 2 + 0.2, -1.6, 3.15, w / 2 - 0.2, 0, 3.25, M["white"], F, bottom=True, sides=s)     # kanopi
    parking_lines(mb, M, -5.2, -d / 2 - 5.6, 4, bay_w=2.6, bay_d=4.8)
    mb.box(3.0, -d / 2 - 1.2, 0.2, 4.6, -d / 2 - 0.8, 0.65, M["wood"])
    mb.box(-4.6, -d / 2 - 1.0, 0.2, -3.9, -d / 2 - 0.4, 1.0, M["mart_o"])                       # kotak es krim
    mb.box(w / 2 - 0.5, d / 2 - 2.5, h + 0.05, w / 2 - 1.5, d / 2 - 0.5, h + 0.8, M["dish"])      # AC atap
    return finish(mb, coll, "minimarket_lv3", loc)


# ================================================================= KLINIK
def posyandu_lv1(coll, M, loc):
    """Lv1: posyandu: bangunan terbuka setengah dinding, atap pelana seng, papan nama, bangku & timbangan."""
    mb = C.MB("posyandu_lv1_visual", tex_m=2.0)
    w, d = 6.0, 5.0
    mb.box(-w / 2 - 0.3, -d / 2 - 0.3, 0, w / 2 + 0.3, d / 2 + 0.3, 0.3, M["conc"])
    for (x, y) in ((-w / 2, -d / 2), (w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2), (0, -d / 2), (0, d / 2)):
        mb.box(x - 0.1, y - 0.1, 0.3, x + 0.1, y + 0.1, 2.9, M["white_p"])
    mb.box(-w / 2, d / 2 - 0.12, 0.3, w / 2, d / 2, 2.9, M["plaster"])                  # dinding belakang
    for x0, x1 in ((-w / 2, -0.6), (0.6, w / 2)):
        mb.box(x0, -d / 2 - 0.06, 0.3, x1, -d / 2 + 0.06, 1.1, M["plaster"])
    for sx in (-1, 1):
        mb.box(sx * w / 2 - 0.06, -d / 2, 0.3, sx * w / 2 + 0.06, d / 2, 1.1, M["plaster"])
    gable(mb, w, d, 2.9, 1.3, 0.45, M["zinc"], M["plaster"], M["galv"], F=RZ(math.pi / 2) if False else I4)
    for i in range(2):
        mb.box(-2.4 + i * 2.6, 0.4, 0.3, -0.6 + i * 2.6, 0.75, 0.75, M["wood"])
    limb(mb, (1.6, 1.5, 0.3), (1.6, 1.5, 2.6), 0.03, 0.03, M["wood"], seg=6)            # dacin
    mb.cyl(0.18, 1.4, 1.55, M["steel"], seg=10, M=T(1.6, 1.5, 0))
    F = BR.facade_M("front", w, d)
    limb(mb, (2.6, -d / 2 - 1.2, 0.0), (2.6, -d / 2 - 1.2, 2.2), 0.04, 0.04, M["metal"], seg=6)
    mb.box(1.5, -d / 2 - 1.26, 1.55, 3.7, -d / 2 - 1.16, 2.2, M["cloth_w"], sides="-y+x-x+y")
    add_text(mb, "POSYANDU", 0.3, M["navy_t"], T(2.6, -d / 2 - 1.28, 1.88) @ RX90)
    return finish(mb, coll, "posyandu_lv1", loc)


def puskesmas_lv3(coll, M, loc):
    """Lv3: puskesmas bentuk L, atap limas terakota, selasar berkolom, papan nama, parkir & tiang bendera."""
    mb = C.MB("puskesmas_lv3_visual", tex_m=2.0)
    MR = {k[2:]: v for k, v in M.items() if k.startswith("r_")}
    pl = 0.4
    zt = pl + 3.3
    mb.box(-15.0, -20.5, 0, 10.0, 6.0, 0.2, M["conc"])
    wings = [(-3.0, 0.0, 18.0, 9.0), (2.0, -9.0, 8.0, 9.0)]   # (cx, cy, w, d): sayap utama + sayap depan (bentuk L)
    for (cx, cy, w, d) in wings:
        Fw = T(cx, cy, 0)
        mb.box(-w / 2 - 0.25, -d / 2 - 0.25, 0.2, w / 2 + 0.25, d / 2 + 0.25, pl, M["r_plinth"], Fw)
        mb.box(-w / 2, -d / 2, pl, w / 2, d / 2, zt, M["wall3"], Fw, top=False)
        mb.box(-w / 2 - 0.02, -d / 2 - 0.02, pl, w / 2 + 0.02, d / 2 + 0.02, pl + 0.6, M["r_dado"], Fw)
        hip(mb, w, d, zt, (min(w, d) / 2 + 0.7) * 0.6, 0.7, M["r_roof_t"], M["r_ridge_t"], M["r_fascia"], F=Fw)
    # jendela sayap utama (depan) & sayap depan (sisi kanan +X)
    cx, cy, w, d = wings[0]
    Ff = T(cx, cy, 0) @ BR.facade_M("front", w, d)
    for u in (-8.0, -6.3, -4.6, -0.4):          # bagian depan yang tidak tertutup sayap L (x dunia -12..-2)
        BR.window(mb, Ff, u, pl + 1.0, 1.2, 1.3, MR)
    BR.door(mb, Ff, -2.3, pl, MR, dw=1.6, dh=2.4)
    cx2, cy2, w2, d2 = wings[1]
    Fr2 = T(cx2, cy2, 0) @ BR.facade_M("right", w2, d2)
    for u in (-3.0, -1.0, 1.0, 3.0):
        BR.window(mb, Fr2, u, pl + 1.0, 1.1, 1.3, MR)
    Ffr2 = T(cx2, cy2, 0) @ BR.facade_M("front", w2, d2)
    for u in (-2.0, 2.0):
        BR.window(mb, Ffr2, u, pl + 1.0, 1.2, 1.3, MR)
    # selasar berkolom di depan sayap utama (sebelah kanan sayap L)
    sx0, sx1 = cx - w / 2 + 0.3, 2.0 - 4.0 - 0.3
    ys = cy - d / 2 - 2.4
    mb.box(sx0, ys, 0.2, sx1, cy - d / 2, pl, M["r_tile"])
    for x in np.linspace(sx0 + 0.2, sx1 - 0.2, 5):
        mb.box(x - 0.13, ys + 0.1, pl, x + 0.13, ys + 0.36, zt - 0.2, M["r_post"])
    mb.face([(sx0 - 0.2, ys - 0.3, zt - 0.4), (sx1 + 0.2, ys - 0.3, zt - 0.4), (sx1 + 0.2, cy - d / 2, zt - 0.05), (sx0 - 0.2, cy - d / 2, zt - 0.05)], M["r_roof_t"])
    mb.box(sx0 - 0.2, ys - 0.3, zt - 0.55, sx1 + 0.2, ys - 0.27, zt - 0.4, M["r_fascia"], sides="-y+x-x")
    mb.box(cx - 2.3 - 0.9, ys - 1.2, 0.2, cx - 2.3 + 0.9, ys, 0.32, M["r_plinth"])
    # papan nama berdiri + palang merah
    bx, by = -8.5, ys - 4.5
    for x in (bx - 2.0, bx + 2.0):
        mb.box(x - 0.1, by - 0.1, 0.2, x + 0.1, by + 0.1, 2.4, M["r_post"])
    mb.box(bx - 2.3, by - 0.12, 1.4, bx + 2.3, by + 0.05, 2.5, M["cloth_w"], sides="-y+x-x+y")
    add_text(mb, "PUSKESMAS", 0.42, M["navy_t"], T(bx + 0.3, by - 0.14, 1.95) @ RX90)
    mb.box(bx - 2.1, by - 0.15, 1.75, bx - 1.4, by - 0.13, 2.15, M["cross"], sides="-y")
    mb.box(bx - 1.95, by - 0.16, 1.6, bx - 1.55, by - 0.14, 2.3, M["cross"], sides="-y")
    parking_lines(mb, M, -14.0, -20.0, 4, bay_w=2.6, bay_d=5.0)
    flagpole(mb, M, cx + w / 2 + 2.5, ys - 2.0, H=8.0)
    return finish(mb, coll, "puskesmas_lv3", loc)


# ================================================================= SEKOLAH
def sekolah_lv1(coll, M, loc):
    """Lv1: sekolah kecil 2 kelas, setengah dinding papan, atap pelana seng, tiang bendera, papan nama."""
    mb = C.MB("sekolah_lv1_visual", tex_m=2.0)
    w, d = 14.0, 7.0
    mb.box(-w / 2 - 0.3, -d / 2 - 2.0, 0, w / 2 + 0.3, d / 2 + 0.3, 0.3, M["conc"])
    mb.box(-w / 2, -d / 2, 0.3, w / 2, d / 2, 1.3, M["plaster"])
    mb.box(-w / 2, -d / 2, 1.3, w / 2, d / 2, 3.2, M["plank"], top=False)
    mb.box(-0.08, -d / 2, 0.3, 0.08, d / 2, 3.2, M["plaster"])
    F = BR.facade_M("front", w, d)
    for u0 in (-w / 4, w / 4):
        mb.box(u0 - 2.6, -0.05, 0.3, u0 - 1.7, 0, 2.4, M["r_door"], F, sides="-y+x-x")
        for u in (u0 - 0.6, u0 + 0.8, u0 + 2.2):
            win(mb, M, F, u, 1.45, 1.0, 1.2, frame="wood_dk")
    for x in np.linspace(-w / 2, w / 2, 6):
        mb.box(x - 0.1, -d / 2 - 1.9, 0.3, x + 0.1, -d / 2 - 1.7, 3.0, M["wood_dk"])
    Fg = RZ(math.pi / 2)
    gable(mb, d + 2.0, w, 3.2, 1.6, 0.4, M["zinc"], M["plank"], M["galv"], F=T(0, -1.0, 0) @ Fg, gables=False)
    for sx in (-1, 1):
        mb.face([(sx * w / 2, -d / 2 - 2.0, 3.2), (sx * w / 2, d / 2, 3.2), (sx * w / 2, -1.0, 4.8)][::sx], M["plank"])
    flagpole(mb, M, -w / 2 - 3.0, -d / 2 - 5.0, H=7.0)
    limb(mb, (w / 2 - 1.0, -d / 2 - 5.0, 0), (w / 2 - 1.0, -d / 2 - 5.0, 2.2), 0.04, 0.04, M["metal"], seg=6)
    limb(mb, (w / 2 + 2.0, -d / 2 - 5.0, 0), (w / 2 + 2.0, -d / 2 - 5.0, 2.2), 0.04, 0.04, M["metal"], seg=6)
    mb.box(w / 2 - 1.2, -d / 2 - 5.08, 1.5, w / 2 + 2.2, -d / 2 - 4.98, 2.3, M["cloth_w"], sides="-y+x-x+y")
    add_text(mb, "SD NUSANTARA", 0.28, M["navy_t"], T(w / 2 + 0.5, -d / 2 - 5.1, 1.9) @ RX90)
    return finish(mb, coll, "sekolah_lv1", loc)


def sekolah_lv3(coll, M, loc):
    """Lv3: SD 2 lantai, selasar + balkon besi, tangga ujung, atap limas terakota, lapangan upacara, bendera."""
    mb = C.MB("sekolah_lv3_visual", tex_m=2.0)
    MR = {k[2:]: v for k, v in M.items() if k.startswith("r_")}
    w, d = 30.0, 8.0
    pl = 0.4
    z1 = pl + 3.4
    z2 = z1 + 0.25
    z3 = z2 + 3.3
    cor = 2.4
    mb.box(-w / 2 - 4.0, -d / 2 - cor - 14.0, 0, w / 2 + 4.0, d / 2 + 0.5, 0.2, M["conc"])
    mb.box(-w / 2 - 0.2, -d / 2 - cor - 0.2, 0.2, w / 2 + 0.2, d / 2 + 0.2, pl, M["r_plinth"])
    mb.box(-w / 2, -d / 2, pl, w / 2, d / 2, z1, M["wall3"], top=False)
    mb.box(-w / 2 - 0.1, -d / 2 - cor - 0.1, z1, w / 2 + 0.1, d / 2 + 0.1, z2, M["r_fascia"], bottom=True)
    mb.box(-w / 2, -d / 2, z2, w / 2, d / 2, z3, M["wall3"], top=False)
    mb.box(-w / 2 - 0.02, -d / 2 - 0.02, pl, w / 2 + 0.02, d / 2 + 0.02, pl + 0.7, M["red"])
    F = BR.facade_M("front", w, d)
    ncls = 5
    for i in range(ncls):
        u0 = -w / 2 + w / ncls * (i + 0.5)
        for zb in (pl, z2):
            BR.door(mb, F, u0 - 2.0, zb, MR, dw=0.95, dh=2.2)
            for u in (u0 - 0.5, u0 + 1.0, u0 + 2.5):
                BR.window(mb, F, u, zb + 1.0, 1.1, 1.4, MR)
    # kolom selasar + balkon lantai 2
    for x in np.linspace(-w / 2 + 0.2, w / 2 - 0.2, 11):
        for (za, zb) in ((pl, z1), (z2, z3)):
            mb.box(x - 0.15, -d / 2 - cor, za, x + 0.15, -d / 2 - cor + 0.3, zb, M["r_post"])
    railing(mb, M["iron"], -w / 2 + 0.2, w / 2 - 0.2, -d / 2 - cor + 0.15, z2, hgt=1.0, step=0.16)
    # tangga di ujung kanan
    for k in range(12):
        z = pl + k * (z2 - pl) / 12
        x = w / 2 + 0.3 + k * 0.28
        mb.box(x, -d / 2 - cor, 0.2, x + 0.3, -d / 2 - cor + 1.3, z + 0.28, M["r_plinth"])
    hip(mb, w, d + cor, z3, (d + cor) / 2 * 0.7, 0.7, M["r_roof_t"], M["r_ridge_t"], M["r_fascia"], F=T(0, -cor / 2, 0))
    # papan nama & tiang bendera & garis lapangan upacara
    sign_board(mb, M, F, -4.5, 4.5, z3 - 0.95, z3 - 0.25, "SD NEGERI NUSANTARA", 0.42, bg="white_p", fg="navy_t", y=-cor - 0.3 - 0.12)
    flagpole(mb, M, 0.0, -d / 2 - cor - 9.0, H=9.0)
    for (x0, x1, y0, y1) in ((-9, 9, -d / 2 - cor - 13.0, -d / 2 - cor - 12.85), (-9, 9, -d / 2 - cor - 4.15, -d / 2 - cor - 4.0),
                             (-9, -8.85, -d / 2 - cor - 13.0, -d / 2 - cor - 4.0), (8.85, 9, -d / 2 - cor - 13.0, -d / 2 - cor - 4.0)):
        mb.box(x0, y0, 0.2, x1, y1, 0.215, M["white_p"], sides="")
    return finish(mb, coll, "sekolah_lv3", loc)


# ================================================================= PASAR
def stall(mb, M, rng, x, y, tarp, w=2.6, d=2.0):
    mb.box(x - w / 2 + 0.15, y - d / 2 + 0.3, 0.0, x + w / 2 - 0.15, y + d / 2 - 0.5, 0.8, M["wood"])
    for k in range(int(w / 0.45)):
        px = x - w / 2 + 0.4 + k * 0.45
        mb.blob((px, y - 0.1, 0.9), 0.18, rng.choice(M["produce"]), subdiv=1, jitter=0.1, squash=0.6, seed=rng.randint(0, 99))
    for (dx, dy) in ((-w / 2, -d / 2), (w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2)):
        limb(mb, (x + dx, y + dy, 0), (x + dx, y + dy, 2.2 if dy > 0 else 1.95), 0.035, 0.03, M["bamboo"], seg=6)
    for flip in (False, True):
        q = [(x - w / 2 - 0.15, y - d / 2 - 0.25, 1.9), (x + w / 2 + 0.15, y - d / 2 - 0.25, 1.9), (x + w / 2 + 0.15, y + d / 2 + 0.15, 2.25), (x - w / 2 - 0.15, y + d / 2 + 0.15, 2.25)]
        mb.face(q[::-1] if flip else q, tarp)


def pasar_lv1(coll, M, loc):
    """Lv1: 3 lapak tenda terpal di tanah, dagangan sayur/buah, keranjang."""
    mb = C.MB("pasar_lv1_visual", tex_m=2.0)
    rng = random.Random(21)
    for i, tarp in enumerate((M["tarp_b"], M["tarp_o"], M["tarp_g"])):
        stall(mb, M, rng, -3.2 + i * 3.2, 0, tarp)
    for i in range(5):
        mb.cyl(0.25, 0, 0.35, M["bamboo"], seg=10, M=T(-4.0 + i * 1.9, -1.8, 0), r_top=0.3, top=False, bottom=True)
        mb.blob((-4.0 + i * 1.9, -1.8, 0.35), 0.22, rng.choice(M["produce"]), subdiv=1, jitter=0.1, squash=0.5)
    return finish(mb, coll, "pasar_lv1", loc)


def pasar_lv3(coll, M, loc):
    """Lv3: los pasar permanen 22 x 14 m: lantai beton, kolom baja, atap seng bertingkat (ventilasi), lapak dalam, gerbang nama."""
    mb = C.MB("pasar_lv3_visual", tex_m=2.0)
    rng = random.Random(31)
    w, d = 22.0, 14.0
    mb.box(-w / 2 - 1.0, -d / 2 - 5.0, 0, w / 2 + 1.0, d / 2 + 1.0, 0.25, M["conc"])
    zc = 4.2
    xs = np.linspace(-w / 2, w / 2, 7)
    ys = np.linspace(-d / 2, d / 2, 4)
    for x in xs:
        for y in ys:
            mb.box(x - 0.13, y - 0.13, 0.25, x + 0.13, y + 0.13, zc, M["galv"])
    for y in ys:
        mb.box(-w / 2 - 0.1, y - 0.08, zc - 0.25, w / 2 + 0.1, y + 0.08, zc, M["galv"])
    # atap bawah (pelana lebar) + atap atas kecil (celah ventilasi)
    gable(mb, d, w, zc, 2.0, 0.8, M["zinc"], M["zinc"], M["galv"], F=RZ(math.pi / 2), gables=False)
    gable(mb, 4.2, w + 0.6, zc + 2.6, 0.8, 0.5, M["zinc"], M["zinc"], M["galv"], F=RZ(math.pi / 2), gables=False)
    for x in xs[::2]:
        mb.box(x - 0.08, -0.08, zc + 1.6, x + 0.08, 0.08, zc + 2.65, M["galv"])
    # lapak dalam (4 baris meja beton) + dagangan
    for row in range(3):
        y = -d / 2 + 2.5 + row * 4.2
        for k in range(5):
            x = -w / 2 + 2.3 + k * 4.4
            mb.box(x - 1.6, y - 0.6, 0.25, x + 1.6, y + 0.6, 1.0, M["r_tile"])
            for q in range(6):
                mb.blob((x - 1.3 + q * 0.52, y + rng.uniform(-0.25, 0.25), 1.1), 0.2, rng.choice(M["produce"]), subdiv=1, jitter=0.1, squash=0.55, seed=q)
    # gerbang nama di depan
    gy = -d / 2 - 3.5
    for x in (-3.5, 3.5):
        mb.box(x - 0.25, gy - 0.25, 0.25, x + 0.25, gy + 0.25, 4.6, M["plaster"])
    mb.box(-4.0, gy - 0.3, 4.0, 4.0, gy + 0.3, 5.0, M["sign_green"])
    add_text(mb, "PASAR NUSANTARA", 0.5, M["text_w"], T(0, gy - 0.32, 4.5) @ RX90)
    return finish(mb, coll, "pasar_lv3", loc)


# ================================================================= KENDARAAN
def van_lv3(coll, M, loc):
    """Lv3: van boks teknisi (depan +X): rak tangga, rotator, logo NUSANTARA NET di kedua sisi."""
    mb = C.MB("van_lv3_visual", tex_m=2.0)
    body = M["white_p"]
    L0, L1, cab = -2.7, 2.6, 1.15
    hw = 0.95
    mb.box(L0, -hw, 0.42, cab, hw, 2.35, body, bottom=True)                       # boks kargo
    mb.box(cab, -hw + 0.02, 0.42, L1, hw - 0.02, 1.1, body, bottom=True)           # kap mesin
    # kabin: kaca depan miring
    mb.face([(cab, -hw + 0.02, 1.1), (L1 - 0.5, -hw + 0.02, 1.1), (cab + 0.25, -hw + 0.02, 2.1), (cab, -hw + 0.02, 2.1)], body)
    mb.face([(cab, hw - 0.02, 2.1), (cab + 0.25, hw - 0.02, 2.1), (L1 - 0.5, hw - 0.02, 1.1), (cab, hw - 0.02, 1.1)], body)
    mb.face([(L1 - 0.5, -hw + 0.02, 1.1), (L1 - 0.5, hw - 0.02, 1.1), (cab + 0.25, hw - 0.02, 2.1), (cab + 0.25, -hw + 0.02, 2.1)], M["glass"])
    mb.face([(cab + 0.25, -hw + 0.02, 2.1), (cab + 0.25, hw - 0.02, 2.1), (cab, hw - 0.02, 2.1), (cab, -hw + 0.02, 2.1)], body)
    for sy in (-1, 1):                                                              # kaca samping kabin
        y = sy * (hw - 0.01)
        q = [(cab + 0.1, y, 1.25), (L1 - 0.65, y, 1.25), (cab + 0.3, y, 1.95), (cab + 0.1, y, 1.95)]
        mb.face(q if sy < 0 else q[::-1], M["glass"])
    mb.box(L1 - 0.05, -0.6, 0.55, L1 + 0.02, 0.6, 0.85, M["dark"], sides="+x-y+y")     # gril
    for sy in (-1, 1):
        y0, y1 = sorted((sy * 0.62, sy * 0.85))
        mb.box(L1 - 0.06, y0, 0.8, L1 + 0.03, y1, 0.95, M["sign_text"], sides="+x")
    mb.box(L0 - 0.05, -hw, 0.42, L1 + 0.05, hw, 0.55, M["dark"], top=False, bottom=True)   # bumper/rok
    for x in (L0 + 0.8, L1 - 0.8):
        for sy in (-1, 1):
            wheel(mb, M, x, sy * (hw - 0.05), 0.36)
    # rak atap + tangga + rotator
    for x in (-2.3, -0.8, 0.7):
        mb.box(x - 0.04, -0.75, 2.35, x + 0.04, 0.75, 2.42, M["dark"], bottom=True)
    for y in (-0.25, 0.25):
        mb.box(-2.6, y - 0.03, 2.42, 0.9, y + 0.03, 2.48, M["steel"], bottom=True)
    for k in range(11):
        x = -2.5 + k * 0.32
        mb.box(x - 0.02, -0.25, 2.43, x + 0.02, 0.25, 2.47, M["steel"])
    mb.box(0.9, -0.3, 2.35, 1.1, 0.3, 2.47, M["beacon"], bottom=True)
    for sy, rz in ((-1, 0.0), (1, math.pi)):
        Tm = RZ(rz) @ T(-0.8 if sy < 0 else 0.8, -hw - 0.005, 1.45) @ RX90
        mb.box(-1.7, -0.32, 0.0, 1.7, 0.32, 0.01, M["sign"], Tm, sides="", top=True)
        add_text(mb, "NUSANTARA NET", 0.3, M["sign_text"], Tm @ T(0, 0, 0.012))
    return finish(mb, coll, "van_lv3", loc)


# ================================================================= rakit + render lembar level
LEVELS = [   # (kategori, [lv1, lv2, lv3]) ; tanda '+' = beberapa objek dirender bersama
    ("rumah", ["house_lv1", "house_a", "house_lv3"]),
    ("kantor", ["office_lv1", "office_nusantara_net", "office_lv3"]),
    ("odp", ["odp_lv1", "odp_pole_a", "odp_lv3"]),
    ("bts", ["bts_lv1", "bts_tower_a", "bts_lv3"]),
    ("warung", ["warung_lv1", "warung_a", "minimarket_lv3"]),
    ("klinik", ["posyandu_lv1", "klinik_a", "puskesmas_lv3"]),
    ("sekolah", ["sekolah_lv1", "sekolah_sd_a", "sekolah_lv3"]),
    ("pasar", ["pasar_lv1", "pasar_kecil_a", "pasar_lv3"]),
    ("kendaraan", ["motor_a", "car_a+car_dinas_kit_a", "van_lv3"]),
]
BUILDERS = {
    "house_lv1": house_lv1, "house_lv3": house_lv3, "office_lv1": office_lv1, "office_lv3": office_lv3,
    "odp_lv1": odp_lv1, "odp_lv3": odp_lv3, "bts_lv1": bts_lv1, "bts_lv3": bts_lv3,
    "warung_lv1": warung_lv1, "minimarket_lv3": minimarket_lv3, "posyandu_lv1": posyandu_lv1, "puskesmas_lv3": puskesmas_lv3,
    "sekolah_lv1": sekolah_lv1, "sekolah_lv3": sekolah_lv3, "pasar_lv1": pasar_lv1, "pasar_lv3": pasar_lv3, "van_lv3": van_lv3,
}


def ensure_lv2():
    need = {"house_a": "build_rumah", "office_nusantara_net": "build_properti", "odp_pole_a": "build_properti",
            "warung_a": "build_properti", "klinik_a": "build_properti", "bts_tower_a": "build_fasilitas",
            "sekolah_sd_a": "build_fasilitas", "pasar_kecil_a": "build_fasilitas", "car_dinas_kit_a": "build_fasilitas",
            "motor_a": "build_kendaraan", "car_a": "build_kendaraan"}
    import runpy
    done = set()
    for n, mod in need.items():
        if n + "_visual" not in bpy.data.objects and mod not in done:
            runpy.run_path(os.path.join(HERE, mod + ".py"), run_name="__main__")
            done.add(mod)


def ref_obj(coll, src, x):
    o = bpy.data.objects.new(src + "_lvref", bpy.data.objects[src + "_visual"].data)
    coll.objects.link(o)
    o.location = (x, -60, 0)
    return o


def build(render_it=True):
    ensure_lv2()
    sc = C.get_scene("SC_level")
    coll = C.get_collection("level", sc)
    C.clear_collection(coll)
    M = mats()
    objs = {}
    x = 0.0
    for name, fn in BUILDERS.items():
        objs[name] = fn(coll, M, (x, 0, 0))
        x += 60.0
    print("dibuat:", len(objs))
    for n, ob in objs.items():
        print(" ", n, "tris", C.tris(ob), "dims", tuple(round(v, 2) for v in ob.dimensions))
    manifest = {}
    for cat, names in LEVELS:
        manifest[cat] = {"lv%d" % (i + 1): n.split("+") for i, n in enumerate(names)}
    with open(os.path.join(C.ROOT, "levels.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    if render_it:
        render_sheet(sc, coll, objs)
    blend = C.save_group(sc, "level.blend")
    print("saved", blend)
    return objs


def render_sheet(sc, coll, objs):
    cam = C.render_rig(sc)
    bg = np.array([0.93, 0.91, 0.86, 1], np.float32)
    rows = []
    xr = 2000.0
    for cat, names in LEVELS:
        tiles = []
        for n in names:
            parts = n.split("+")
            show = []
            for p in parts:
                if p in objs:
                    show.append(objs[p])
                else:
                    show.append(ref_obj(coll, p, xr))
            # pindahkan sementara ke titik asal (kamera render punya batas jarak pandang)
            keep = [(o, o.location.copy()) for o in show]
            base = show[0].location.copy()
            for o, l in keep:
                o.location = l - base
            path = os.path.join(C.RENDERS, "lv_%s_%s.png" % (cat, parts[0]))
            C.render_objects(sc, cam, show, path)
            for o, l in keep:
                o.location = l
            im = bpy.data.images.load(path, check_existing=False)
            w, h = im.size
            a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
            bpy.data.images.remove(im)
            t = a * a[..., 3:4] + bg * (1 - a[..., 3:4])
            t[..., 3] = 1
            tiles.append(t)
        rows.append(np.concatenate(tiles, 1))
    sheet = np.concatenate(rows[::-1], 0)[::2, ::2]
    o = bpy.data.images.new("lv_sheet", sheet.shape[1], sheet.shape[0])
    o.pixels.foreach_set(sheet.ravel())
    o.filepath_raw = os.path.join(C.RENDERS, "level_sheet.png")
    o.file_format = "PNG"
    o.save()
    bpy.data.images.remove(o)
    for o in [o for o in coll.objects if o.name.endswith("_lvref")]:
        bpy.data.objects.remove(o)


if __name__ == "__main__":
    build()
