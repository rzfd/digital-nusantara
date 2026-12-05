"""Fasilitas kampung (aset tambahan, semua prosedural):
- bts_tower_a     : menara BTS rangka 30 m (merah-putih), antena sektor, parabola microwave,
                    lampu aviasi, halaman beton berpagar + shelter perangkat (tema ISP)
- musholla_a      : musholla dinding putih, kubah hijau di atas drum segi-8, menara kecil,
                    teras berkanopi, jendela lengkung, papan nama
- gapura_a        : gapura kampung merah-putih "SELAMAT DATANG" melintang jalan (bentang +-7.4 m)
- pos_ronda_a     : pos ronda kayu panggung, atap pelana seng, kentongan, lampu
- gerobak_bakso_a : gerobak bakso biru dengan etalase kaca, panci, payung, bangku plastik
- umbul_a         : umbul-umbul merah-putih (bambu + kain berkibar)
Jalankan: blender --background --python scripts/build_fasilitas.py
Hasil: scene SC_fasilitas, renders/<aset>.png + fasilitas_sheet.png, blend/fasilitas.blend.
"""
import sys, os, math, random, importlib
HERE = os.path.dirname(os.path.abspath(globals().get("__file__", r"D:\Blender-DigitalNusantara\scripts\x.py")))
sys.path.insert(0, HERE)
import common as C
importlib.reload(C)
import texreal as TR
importlib.reload(TR)
import build_properti as BP
importlib.reload(BP)
import bpy
import numpy as np
from mathutils import Matrix, Vector

limb, finish = BP.limb, BP.finish
RX90 = Matrix.Rotation(math.radians(90), 4, "X")


def mats():
    M = BP.mats()
    M["plaster"] = TR.pbr("M_musholla_wall", TR.plaster("#f2eee4", seed=71), normal=0.3, relief=4)
    M["conc"] = TR.pbr("M_fas_concrete", TR.concrete("#b3aea4", seed=72, stain=0.1), normal=0.4, relief=5)
    M["wood"] = TR.pbr("M_fas_wood", TR.wood("#7a5232", seed=73, planks=3), normal=0.5, relief=5)
    M["wood_dk"] = TR.pbr("M_fas_wood_dark", TR.wood("#4e331f", seed=74, planks=2), normal=0.5, relief=5)
    M["red"] = C.material("M_paint_red", "#b8302a", 0.55)
    M["white_p"] = C.material("M_paint_white", "#f2f0ea", 0.6)
    M["green"] = C.material("M_dome_green", "#2e7a4f", 0.35, 0.2)
    M["green_dk"] = C.material("M_trim_green", "#235c3c", 0.6)
    M["gold"] = C.material("M_gold", "#d2a540", 0.3, 0.9)
    M["zinc"] = C.material("M_zinc_plain", "#a1a6a8", 0.45, 0.6, image=BP.tex_rows_v("T_zinc_plain", "#a7acae", "#868b8e"))
    M["blue_cart"] = C.material("M_cart_blue", "#2f66a8", 0.45)
    M["steel"] = C.material("M_steel", "#c9cdd0", 0.25, 0.9)
    M["galv"] = C.material("M_galvanized", "#a9adb0", 0.4, 0.8)
    M["av_light"] = C.material("M_aviation_red", "#ff3b2a", 0.3, emission=("#ff3b2a", 3.0))
    M["umbrella"] = C.material("M_umbrella_orange", "#e0782f", 0.7)
    M["plastic_r"] = C.material("M_plastic_red", "#c9372e", 0.5)
    M["bamboo"] = C.material("M_bamboo", "#c8ae6a", 0.7)
    M["cloth_r"] = C.material("M_cloth_flag_red", "#cf2f2a", 0.8)
    M["cloth_w"] = C.material("M_cloth_flag_white", "#f4f2ec", 0.8)
    M["sign_green"] = C.material("M_sign_green", "#1f5a3a", 0.5)
    M["text_w"] = C.material("M_text_white", "#f6f3ea", 0.5)
    M["text_r"] = C.material("M_text_red", "#c22d27", 0.5)
    return M


def add_text(mb, text, size, m, M):
    tm = C.text_mesh(text, size=size, extrude=0.02)
    mb.add_mesh(tm, m, M)
    bpy.data.meshes.remove(tm)


def lathe(mb, prof, m, M=None, seg=16, smooth=True):
    """prof: list (r, z) dari bawah ke atas."""
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        mb.cyl(r0, z0, z1, m, seg=seg, M=M, r_top=r1, top=False, smooth=smooth)


def facade(side, w, d):
    ang, t = {"front": (0, (0, -d / 2, 0)), "right": (90, (w / 2, 0, 0)),
              "back": (180, (0, d / 2, 0)), "left": (-90, (-w / 2, 0, 0))}[side]
    return Matrix.Translation(t) @ Matrix.Rotation(math.radians(ang), 4, "Z")


def arch_window(mb, F, u, z0, ww, wh, Mt):
    """Jendela lengkung: kusen hijau + kaca. F = matriks fasad (u, -y keluar, z)."""
    def poly(hw, h):
        pts = [(-hw, 0), (hw, 0), (hw, h - hw)]
        for i in range(1, 8):
            a = math.pi * i / 8
            pts.append((hw * math.cos(a), h - hw + hw * math.sin(a)))
        pts.append((-hw, h - hw))
        return pts
    T = F @ Matrix.Translation((u, 0, z0)) @ RX90
    mb.prism(poly(ww / 2 + 0.1, wh + 0.1), 0.0, 0.05, Mt["green_dk"], T)
    mb.prism(poly(ww / 2, wh), 0.05, 0.08, Mt["glass"], T)


# ------------------------------------------------------------------ BTS
def bts_tower(coll, M, loc):
    mb = C.MB("bts_tower_a_visual", tex_m=2.0)
    H, b0, b1 = 30.0, 2.2, 0.65
    nseg = 8
    hw = lambda z: b0 + (b1 - b0) * (z / H)
    corners = lambda z: [(-hw(z), -hw(z), z), (hw(z), -hw(z), z), (hw(z), hw(z), z), (-hw(z), hw(z), z)]
    mb.box(-4, -4, 0, 4, 4, 0.2, M["conc"])
    for (x, y, _) in corners(0):
        mb.box(x - 0.45, y - 0.45, 0.2, x + 0.45, y + 0.45, 0.6, M["conc"])
    for s in range(nseg):
        z0, z1 = H * s / nseg, H * (s + 1) / nseg
        col = M["red"] if s % 2 == 0 else M["white_p"]
        A, B = corners(z0 + 0.6 * (s == 0)), corners(z1)
        for i in range(4):
            limb(mb, A[i], B[i], 0.09, 0.08, col, seg=4, smooth=False)
            j = (i + 1) % 4
            limb(mb, B[i], B[j], 0.04, 0.04, M["galv"], seg=4, smooth=False)
            limb(mb, A[i], B[j], 0.03, 0.03, M["galv"], seg=4, smooth=False)
            limb(mb, A[j], B[i], 0.03, 0.03, M["galv"], seg=4, smooth=False)
    # platform atas + antena sektor (3 arah) + penangkal petir + lampu aviasi
    zt = H
    mb.box(-1.3, -1.3, zt - 0.1, 1.3, 1.3, zt, M["galv"], bottom=True)
    for k in range(3):
        a = math.radians(-60 + 120 * k)
        Rz = Matrix.Translation((0, 0, zt)) @ Matrix.Rotation(a, 4, "Z")
        mb.box(1.05, -0.05, 0.0, 1.1, 0.05, 2.4, M["galv"], Rz)                # pipa dudukan
        for o in (-0.45, 0.45):
            mb.box(1.15, o - 0.16, 0.6, 1.27, o + 0.16, 2.2, M["dish"], Rz, bottom=True)
    limb(mb, (0, 0, zt), (0, 0, zt + 3.5), 0.05, 0.02, M["galv"], seg=4)
    mb.blob((0, 0, zt + 3.55), 0.14, M["av_light"], subdiv=1, jitter=0)
    mb.blob((0, 0, H * 0.5 + 0.3), 0.12, M["av_light"], subdiv=1, jitter=0)
    # parabola microwave (radome silinder) di dua ketinggian
    for (z, ang) in ((H * 0.78, -0.4), (H * 0.62, 0.9)):
        h = hw(z)
        d = Vector((math.cos(ang), math.sin(ang), 0))
        p = Vector((d.x * (h + 0.35), d.y * (h + 0.35), z))
        T = Matrix.Translation(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mb.cyl(0.6, -0.15, 0.25, M["dish"], seg=14, M=T, top=True, bottom=True, smooth=True)
    # tangga kabel (feeder) vertikal
    mb.box(-0.12, -hw(0) + 0.15, 0.6, 0.12, -hw(0) + 0.25, H * 0.92, M["dark"])
    # shelter perangkat + kabinet + AC
    mb.box(-3.6, 1.2, 0.2, -1.4, 3.6, 2.8, M["white"], bottom=False)
    mb.box(-3.7, 1.1, 2.8, -1.3, 3.7, 2.95, M["galv"], bottom=True)
    mb.box(-2.9, 1.15, 0.2, -2.1, 1.2, 2.2, M["galv"], sides="-y")             # pintu shelter
    mb.box(-1.38, 2.0, 1.3, -1.0, 2.9, 2.0, M["odp"])                          # unit AC
    mb.box(1.2, 2.4, 0.2, 2.2, 3.1, 1.8, M["odp"])                             # kabinet outdoor
    # pagar BRC/chain-link keliling
    f0 = 3.95
    for (a, b, c2, d2) in ((-f0, -f0, f0, -f0), (f0, -f0, f0, f0), (f0, f0, -f0, f0), (-f0, f0, -f0, -f0)):
        n = 8
        for k in range(n + 1):
            x, y = a + (c2 - a) * k / n, b + (d2 - b) * k / n
            mb.box(x - 0.04, y - 0.04, 0.2, x + 0.04, y + 0.04, 2.3, M["galv"])
        for zz in (0.35, 1.3, 2.25):
            mb.box(min(a, c2) - 0.02, min(b, d2) - 0.02, zz, max(a, c2) + 0.02, max(b, d2) + 0.02, zz + 0.04, M["galv"])
    # papan nama di pagar depan
    mb.box(-1.4, -f0 - 0.06, 1.0, 1.4, -f0 - 0.02, 1.7, M["sign"], sides="-y+x-x+y")
    add_text(mb, "NUSANTARA NET", 0.28, M["sign_text"], Matrix.Translation((0, -f0 - 0.08, 1.35)) @ RX90)
    return finish(mb, coll, "bts_tower_a", loc, dims=(8.0, 8.0, 30.0))


# ------------------------------------------------------------------ MUSHOLLA
def musholla(coll, M, loc):
    mb = C.MB("musholla_a_visual", tex_m=2.0)
    w, d, h = 8.0, 8.0, 3.8
    pl = 0.45
    mb.box(-w / 2 - 0.4, -d / 2 - 2.6, 0, w / 2 + 0.4, d / 2 + 0.4, pl, M["conc"])          # lantai + teras
    for (x0, x1) in ((-1.2, 1.2),):
        for k in range(3):                                                                  # anak tangga
            mb.box(x0, -d / 2 - 2.6 - 0.35 * (k + 1), 0, x1, -d / 2 - 2.6 - 0.35 * k, pl - 0.15 * (k + 1), M["conc"])
    mb.box(-w / 2, -d / 2, pl, w / 2, d / 2, pl + h, M["plaster"])
    mb.box(-w / 2 - 0.05, -d / 2 - 0.05, pl, w / 2 + 0.05, d / 2 + 0.05, pl + 0.5, M["green_dk"], top=False)   # lis bawah
    mb.box(-w / 2 - 0.25, -d / 2 - 0.25, pl + h, w / 2 + 0.25, d / 2 + 0.25, pl + h + 0.35, M["white_p"], bottom=True)  # lis atap
    mb.box(-w / 2 - 0.25, -d / 2 - 0.25, pl + h + 0.35, w / 2 + 0.25, d / 2 + 0.25, pl + h + 0.5, M["green_dk"])
    # jendela lengkung
    for side, us in (("front", (-2.6, 2.6)), ("right", (-2.2, 0, 2.2)), ("left", (-2.2, 0, 2.2)), ("back", (-2.2, 0, 2.2))):
        F = facade(side, w, d)
        for u in us:
            arch_window(mb, F, u, pl + 1.0, 0.9, 1.9, M)
    # pintu ganda depan (lengkung)
    F = facade("front", w, d)
    arch_window(mb, F, 0, pl, 1.6, 2.6, M)
    T = F @ Matrix.Translation((0, -0.09, pl)) @ RX90
    mb.prism([(-0.75, 0), (0.75, 0), (0.75, 1.9), (-0.75, 1.9)], 0.0, 0.02, M["wood_dk"], T)
    # teras: tiang + kanopi hijau
    zt = pl + 2.9
    for x in (-w / 2 + 0.2, -1.4, 1.4, w / 2 - 0.2):
        mb.box(x - 0.15, -d / 2 - 2.45, pl, x + 0.15, -d / 2 - 2.15, zt, M["white_p"])
    mb.face([(-w / 2 - 0.3, -d / 2 - 2.8, zt), (w / 2 + 0.3, -d / 2 - 2.8, zt), (w / 2 + 0.3, -d / 2, zt + 0.7), (-w / 2 - 0.3, -d / 2, zt + 0.7)], M["green"])
    mb.face([(-w / 2 - 0.3, -d / 2, zt + 0.7), (w / 2 + 0.3, -d / 2, zt + 0.7), (w / 2 + 0.3, -d / 2 - 2.8, zt), (-w / 2 - 0.3, -d / 2 - 2.8, zt)], M["green_dk"])
    mb.box(-w / 2 - 0.3, -d / 2 - 2.85, zt - 0.2, w / 2 + 0.3, -d / 2 - 2.75, zt + 0.02, M["white_p"])
    # papan nama di atas kanopi
    mb.box(-2.0, -d / 2 - 0.12, pl + h - 0.35, 2.0, -d / 2 - 0.02, pl + h + 0.15, M["sign_green"], sides="-y+x-x")
    add_text(mb, "MUSHOLLA AL-IKHLAS", 0.3, M["gold"], Matrix.Translation((0, -d / 2 - 0.14, pl + h - 0.1)) @ RX90)
    # drum segi-8 + kubah hijau + mustaka emas
    zr = pl + h + 0.5
    mb.cyl(2.4, zr, zr + 0.9, M["white_p"], seg=8, top=True, smooth=False)
    mb.cyl(2.55, zr + 0.9, zr + 1.05, M["green_dk"], seg=8, top=True, smooth=False)
    R = 2.35
    prof = []
    for i in range(10):
        a = (i / 9) * math.pi / 2
        prof.append((R * math.cos(a) * (1 + 0.10 * math.sin(2 * a)), zr + 1.05 + R * 1.15 * math.sin(a)))
    lathe(mb, prof, M["green"], seg=20)
    ztop = prof[-1][1]
    lathe(mb, [(0.18, ztop - 0.05), (0.14, ztop + 0.4), (0.0, ztop + 0.45)], M["gold"], seg=8)
    mb.blob((0, 0, ztop + 0.62), 0.16, M["gold"], subdiv=1, jitter=0)
    limb(mb, (0, 0, ztop + 0.75), (0, 0, ztop + 1.3), 0.03, 0.03, M["gold"], seg=6)
    # menara kecil di sudut depan-kanan
    mx, my = w / 2 + 1.1, -d / 2 + 0.6
    Tm = Matrix.Translation((mx, my, 0))
    mb.box(-0.9, -0.9, 0, 0.9, 0.9, pl, M["conc"], Tm)
    mb.cyl(0.6, pl, 9.0, M["white_p"], seg=8, M=Tm, top=False, smooth=False)
    for zb in (3.0, 6.0):
        mb.cyl(0.66, zb, zb + 0.25, M["green_dk"], seg=8, M=Tm, top=False, smooth=False)
    mb.cyl(1.0, 9.0, 9.25, M["white_p"], seg=8, M=Tm, top=True, bottom=True, smooth=False)       # balkon
    for k in range(8):
        a = k * math.pi / 4
        limb(mb, (mx + 0.9 * math.cos(a), my + 0.9 * math.sin(a), 9.25), (mx + 0.9 * math.cos(a), my + 0.9 * math.sin(a), 10.6), 0.05, 0.05, M["white_p"], seg=4, smooth=False)
    mb.cyl(1.05, 10.6, 10.8, M["green_dk"], seg=8, M=Tm, top=False, smooth=False)
    lathe(mb, [(0.95, 10.8), (0.98, 11.2), (0.8, 11.7), (0.45, 12.05), (0.0, 12.2)], M["green"], M=Tm, seg=12)
    limb(mb, (mx, my, 12.2), (mx, my, 12.8), 0.03, 0.03, M["gold"], seg=6)
    # pengeras suara di menara
    for a in (0.3, 1.9):
        p = Vector((mx + 0.95 * math.cos(a), my + 0.95 * math.sin(a), 10.0))
        mb.cyl(0.18, 0, 0.35, M["galv"], seg=8, M=Matrix.Translation(p) @ Vector((math.cos(a), math.sin(a), -0.2)).to_track_quat("Z", "Y").to_matrix().to_4x4(), r_top=0.06, top=True)
    return finish(mb, coll, "musholla_a", loc, dims=(10.0, 12.0, 12.8))


# ------------------------------------------------------------------ GAPURA
def gapura(coll, M, loc):
    mb = C.MB("gapura_a_visual", tex_m=2.0)
    clear = 7.6
    px = clear / 2 + 0.45
    for s in (-1, 1):
        x = s * px
        mb.box(x - 0.6, -0.6, 0, x + 0.6, 0.6, 0.5, M["conc"])
        for k in range(8):                          # pilar belang merah-putih
            z0, z1 = 0.5 + k * 0.6, 0.5 + (k + 1) * 0.6
            mb.box(x - 0.45, -0.45, z0, x + 0.45, 0.45, z1, M["red"] if k % 2 == 0 else M["white_p"], top=(k == 7))
        mb.box(x - 0.6, -0.6, 5.3, x + 0.6, 0.6, 5.55, M["white_p"], bottom=True)
        mb.prism([(x - 0.5, -0.5), (x + 0.5, -0.5), (x + 0.5, 0.5), (x - 0.5, 0.5)], 5.55, 5.7, M["red"])
        # atap limas kecil di puncak pilar
        mb.face([(x - 0.55, -0.55, 5.7), (x + 0.55, -0.55, 5.7), (x, 0, 6.5)], M["red"])
        mb.face([(x + 0.55, -0.55, 5.7), (x + 0.55, 0.55, 5.7), (x, 0, 6.5)], M["red"])
        mb.face([(x + 0.55, 0.55, 5.7), (x - 0.55, 0.55, 5.7), (x, 0, 6.5)], M["red"])
        mb.face([(x - 0.55, 0.55, 5.7), (x - 0.55, -0.55, 5.7), (x, 0, 6.5)], M["red"])
        mb.blob((x, 0, 6.62), 0.13, M["gold"], subdiv=1, jitter=0)
    # balok + papan nama
    mb.box(-px, -0.3, 4.35, px, 0.3, 4.6, M["red"], bottom=True)
    mb.box(-px + 0.5, -0.22, 4.6, px - 0.5, 0.22, 5.6, M["white_p"], bottom=False)
    mb.box(-px + 0.5, -0.26, 5.6, px - 0.5, 0.26, 5.72, M["red"], bottom=True)
    for s, txt, sz, z, m in ((-1, "SELAMAT DATANG", 0.42, 5.27, M["text_r"]), (-1, "KAMPUNG NUSANTARA", 0.26, 4.86, M["sign"])):
        add_text(mb, txt, sz, m, Matrix.Translation((0, -0.24, z)) @ RX90)
        add_text(mb, txt, sz, m, Matrix.Translation((0, 0.24, z)) @ Matrix.Rotation(math.pi, 4, "Z") @ RX90)
    # ornamen bendera kecil di atas
    for x in (-1.6, 0, 1.6):
        limb(mb, (x, 0, 5.72), (x, 0, 6.6), 0.025, 0.02, M["galv"], seg=4)
        mb.face([(x, 0, 6.6), (x + 0.6, 0, 6.6), (x + 0.6, 0, 6.4), (x, 0, 6.4)], M["cloth_r"])
        mb.face([(x, 0, 6.4), (x + 0.6, 0, 6.4), (x + 0.6, 0, 6.2), (x, 0, 6.2)], M["cloth_w"])
        mb.face([(x, 0.002, 6.2), (x + 0.6, 0.002, 6.2), (x + 0.6, 0.002, 6.6), (x, 0.002, 6.6)], M["cloth_w"])
    return finish(mb, coll, "gapura_a", loc, dims=(clear + 2.1, 1.2, 6.8))


# ------------------------------------------------------------------ POS RONDA
def pos_ronda(coll, M, loc):
    mb = C.MB("pos_ronda_a_visual", tex_m=1.5)
    w, d, zf = 2.6, 2.0, 0.55
    for (x, y) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
        mb.box(x - 0.18, y - 0.18, 0, x + 0.18, y + 0.18, 0.25, M["conc"])
        mb.box(x - 0.07, y - 0.07, 0.25, x + 0.07, y + 0.07, 2.55, M["wood_dk"])
    mb.box(-w / 2 - 0.1, -d / 2 - 0.1, zf - 0.08, w / 2 + 0.1, d / 2 + 0.1, zf, M["wood"], bottom=True)   # lantai papan
    # pagar setengah di belakang & kiri, papan samping kanan
    mb.box(-w / 2, d / 2 - 0.03, zf, w / 2, d / 2 + 0.03, zf + 0.75, M["wood"])
    mb.box(-w / 2 - 0.03, -d / 2, zf, -w / 2 + 0.03, d / 2, zf + 0.75, M["wood"])
    mb.box(-w / 2, -d / 2 - 0.05, zf + 0.75, -0.3, -d / 2 + 0.05, zf + 0.85, M["wood_dk"])
    # atap pelana seng
    zr, zp = 2.55, 3.25
    o = 0.4
    mb.face([(-w / 2 - o, -d / 2 - o, zr), (w / 2 + o, -d / 2 - o, zr), (w / 2 + o, 0, zp), (-w / 2 - o, 0, zp)], M["zinc"])
    mb.face([(w / 2 + o, d / 2 + o, zr), (-w / 2 - o, d / 2 + o, zr), (-w / 2 - o, 0, zp), (w / 2 + o, 0, zp)], M["zinc"])
    mb.face([(-w / 2 - o, 0, zp), (w / 2 + o, 0, zp), (w / 2 + o, -d / 2 - o, zr), (-w / 2 - o, -d / 2 - o, zr)], M["zinc"])
    mb.face([(-w / 2 - o, 0, zp), (-w / 2 - o, d / 2 + o, zr), (w / 2 + o, d / 2 + o, zr), (w / 2 + o, 0, zp)], M["zinc"])
    for sx in (-1, 1):
        mb.face([(sx * w / 2, -d / 2, zr), (sx * w / 2, d / 2, zr), (sx * w / 2, 0, zp)], M["wood"])
        mb.face([(sx * w / 2, d / 2, zr), (sx * w / 2, -d / 2, zr), (sx * w / 2, 0, zp)], M["wood"])
    mb.box(-w / 2 - 0.1, -0.06, zr - 0.12, w / 2 + 0.1, 0.06, zr, M["wood_dk"])                  # balok tengah
    # kentongan menggantung di depan + pemukul
    Tk = Matrix.Translation((w / 2 - 0.35, -d / 2 - 0.02, 1.35))
    mb.cyl(0.11, 0, 0.75, M["wood"], seg=8, M=Tk, top=True, bottom=True)
    limb(mb, (w / 2 - 0.35, -d / 2 - 0.02, 2.1), (w / 2 - 0.35, -d / 2 - 0.02, zr - 0.1), 0.01, 0.01, M["cable"], seg=4)
    mb.box(w / 2 - 0.1, -d / 2 - 0.05, 1.3, w / 2 - 0.05, -d / 2, 1.75, M["wood_dk"])
    # papan nama + lampu
    mb.box(-0.9, -d / 2 - o + 0.05, zr - 0.45, 0.6, -d / 2 - o + 0.1, zr - 0.08, M["white_p"], sides="-y+x-x")
    add_text(mb, "POS RONDA", 0.2, M["text_r"], Matrix.Translation((-0.15, -d / 2 - o + 0.03, zr - 0.27)) @ RX90)
    mb.blob((0, 0, zr - 0.3), 0.08, M["lamp"], subdiv=1, jitter=0)
    # papan catur & gelas kopi (detail)
    mb.box(0.1, 0.0, zf, 0.55, 0.45, zf + 0.04, M["white_p"])
    mb.cyl(0.04, zf, zf + 0.1, M["glass"], seg=6, M=Matrix.Translation((-0.4, 0.3, 0)))
    return finish(mb, coll, "pos_ronda_a", loc, dims=(3.4, 2.8, 3.3))


# ------------------------------------------------------------------ GEROBAK BAKSO
def gerobak(coll, M, loc):
    mb = C.MB("gerobak_bakso_a_visual", tex_m=1.0)
    RXw = Matrix.Rotation(math.radians(90), 4, "X")
    for y in (-0.42, 0.42):                                           # roda
        T = Matrix.Translation((-0.2, y, 0.32)) @ RXw
        mb.cyl(0.32, -0.03, 0.03, M["dark"], seg=12, M=T, top=True, bottom=True)
        mb.cyl(0.12, -0.04, 0.04, M["steel"], seg=8, M=T, top=True, bottom=True)
    mb.box(-0.85, -0.38, 0.45, 0.85, 0.38, 1.0, M["blue_cart"], bottom=True)         # badan
    mb.box(-0.88, -0.4, 1.0, 0.88, 0.4, 1.04, M["white_p"])
    mb.box(-0.8, -0.34, 1.04, 0.2, 0.34, 1.5, M["glass"])                            # etalase kaca
    mb.box(-0.82, -0.36, 1.5, 0.22, 0.36, 1.54, M["white_p"])
    for (x, y) in ((-0.82, -0.36), (0.2, -0.36), (0.2, 0.34), (-0.82, 0.34)):
        mb.box(x, y, 1.04, x + 0.02, y + 0.02, 1.5, M["white_p"])
    mb.cyl(0.22, 1.04, 1.42, M["steel"], seg=12, M=Matrix.Translation((0.52, 0, 0)), top=True)      # panci
    mb.cyl(0.24, 1.42, 1.46, M["steel"], seg=12, M=Matrix.Translation((0.52, 0, 0)), top=True)
    for k, c in enumerate(("#c94f3a", "#e3c26a", "#f0ede4")):                                       # mangkuk/saus
        mb.cyl(0.05, 1.04, 1.16, C.material("M_cart_jar_%d" % k, c, 0.4), seg=6, M=Matrix.Translation((-0.6 + k * 0.22, 0, 0)))
    add_text(mb, "BAKSO", 0.26, M["text_r"], Matrix.Translation((-0.1, -0.385, 0.74)) @ RX90)
    # gagang + kaki depan
    for y in (-0.3, 0.3):
        limb(mb, (0.85, y, 0.85), (1.45, y, 0.95), 0.025, 0.025, M["wood"], seg=5)
    limb(mb, (0.75, 0, 0.45), (0.75, 0, 0.0), 0.03, 0.03, M["wood"], seg=5)
    # payung
    limb(mb, (-0.3, 0.3, 1.0), (-0.3, 0.3, 2.3), 0.025, 0.025, M["galv"], seg=5)
    mb.cyl(1.0, 2.05, 2.45, M["umbrella"], seg=8, M=Matrix.Translation((-0.3, 0.3, 0)), r_top=0.05, top=True, bottom=True, smooth=False)
    # bangku plastik
    for (x, y) in ((0.4, -1.0), (-0.6, -1.1)):
        mb.box(x - 0.17, y - 0.17, 0, x + 0.17, y + 0.17, 0.42, M["plastic_r"], bottom=True)
    return finish(mb, coll, "gerobak_bakso_a", loc, dims=(2.4, 1.2, 2.5))


# ------------------------------------------------------------------ UMBUL-UMBUL
def umbul(coll, M, loc, seed=3):
    rng = random.Random(seed)
    mb = C.MB("umbul_a_visual", tex_m=1.0)
    H = 6.5
    limb(mb, (0, 0, 0), (0.15, 0, H), 0.05, 0.03, M["bamboo"], seg=6)
    for k in range(6):
        mb.cyl(0.055, 0.6 + k, 0.66 + k, M["bamboo"], seg=6, M=Matrix.Translation((0.15 * (0.6 + k) / H, 0, 0)), top=False)
    limb(mb, (0.12, 0, H - 0.35), (0.85, 0, H - 0.55), 0.015, 0.015, M["bamboo"], seg=4)   # palang
    # kain panjang berkibar: merah atas, putih bawah
    L, W = 3.6, 0.5
    n = 12
    rows = []
    for i in range(n + 1):
        t = i / n
        z = H - 0.4 - t * L
        sway = 0.25 * t * math.sin(t * 5.0)
        x0 = 0.18 + sway
        rows.append(((x0, 0.06 * math.sin(t * 7), z), (x0 + W * (1 - 0.35 * t), 0.06 * math.sin(t * 7 + 1), z)))
    for i in range(n):
        a, b = rows[i], rows[i + 1]
        m = M["cloth_r"] if i < n / 2 else M["cloth_w"]
        mb.face([a[0], a[1], b[1], b[0]], m)
        mb.face([b[0], b[1], a[1], a[0]], m)
    return finish(mb, coll, "umbul_a", loc, dims=(0.9, 0.3, H))


# ------------------------------------------------------------------ TIANG PLN (+ trafo)
def tiang_pln(coll, M, loc, trafo=False):
    name = "tiang_trafo_a" if trafo else "tiang_pln_a"
    mb = C.MB(name + "_visual", tex_m=2.0)
    H = 11.0
    mb.box(-0.35, -0.35, 0, 0.35, 0.35, 0.3, M["conc"])
    mb.cyl(0.2, 0.3, H, M["conc"], seg=10, r_top=0.12)
    # palang TM (3 isolator) + palang TR (kabel pilin)
    mb.box(-1.1, -0.06, H - 0.6, 1.1, 0.06, H - 0.45, M["galv"], bottom=True)
    for x in (-0.95, 0.0, 0.95):
        mb.cyl(0.06, H - 0.45, H - 0.15, M["dish"], seg=8, M=Matrix.Translation((x, 0, 0)), top=True)
        for z in (H - 0.38, H - 0.28):
            mb.cyl(0.09, z, z + 0.04, M["dish"], seg=8, M=Matrix.Translation((x, 0, 0)), top=True, bottom=True)
    limb(mb, (-0.9, 0, H - 0.6), (0, 0, H - 1.6), 0.03, 0.03, M["galv"], seg=4)       # skur
    limb(mb, (0.9, 0, H - 0.6), (0, 0, H - 1.6), 0.03, 0.03, M["galv"], seg=4)
    mb.box(-0.12, -0.25, H - 2.9, 0.12, 0.25, H - 2.75, M["galv"])                       # braket TR
    mb.cyl(0.07, 0, 0.3, M["dark"], seg=6, M=Matrix.Translation((0, -0.32, H - 2.95)) @ RX90, top=True, bottom=True)
    mb.cyl(0.07, 0, 0.3, M["dark"], seg=6, M=Matrix.Translation((0, 0.62, H - 2.95)) @ RX90, top=True, bottom=True)
    # plat nomor tiang (kuning-hitam)
    mb.box(-0.1, -0.22, 2.5, 0.1, -0.2, 2.8, C.material("M_pole_tag", "#e3c23a", 0.6), sides="-y")
    if trafo:
        T = Matrix.Translation((0, -0.55, 0))
        mb.box(-0.5, -0.45, 5.8, 0.5, 0.45, 5.9, M["galv"], T, bottom=True)              # dudukan
        mb.box(-0.42, -0.32, 5.9, 0.42, 0.32, 6.9, M["galv"], T, bottom=True)            # tangki trafo
        for k in range(6):                                                                 # sirip pendingin
            x = -0.36 + k * 0.144
            mb.box(x - 0.02, -0.42, 6.0, x + 0.02, 0.42, 6.75, M["galv"], T)
        for x in (-0.25, 0.0, 0.25):
            mb.cyl(0.05, 6.9, 7.25, M["dish"], seg=6, M=Matrix.Translation((x, -0.55, 0)), top=True)   # bushing
            limb(mb, (x, -0.55, 7.25), (x * 3.8, 0, H - 0.45), 0.012, 0.012, M["cable"], seg=4, smooth=False)
        mb.box(-0.6, -0.08, 8.2, 0.6, 0.08, 8.3, M["galv"], bottom=True)                  # palang fuse cutout
        for x in (-0.45, 0.0, 0.45):
            mb.cyl(0.04, 8.3, 8.75, M["dark"], seg=6, M=Matrix.Translation((x, -0.05, 0)), top=True)
        mb.box(-0.3, -0.42, 1.3, 0.3, -0.2, 2.2, M["galv"], bottom=True)                 # panel PHB-TR
        limb(mb, (0, -0.3, 2.2), (0, -0.4, 5.8), 0.03, 0.03, M["dark"], seg=4, smooth=False)
    return finish(mb, coll, name, loc, dims=(2.3, 1.4 if trafo else 0.8, H))


# ------------------------------------------------------------------ KIT MOBIL DINAS + TANGGA
def car_dinas_kit(coll, M, loc):
    """Ditaruh dengan transform sama seperti instance car_a: rak atap + tangga, lampu rotator, logo pintu."""
    mb = C.MB("car_dinas_kit_a_visual", tex_m=1.0)
    zr = 1.70
    for x in (-1.5, -0.2, 0.9):
        mb.box(x - 0.04, -0.66, zr, x + 0.04, 0.66, zr + 0.05, M["dark"], bottom=True)
    for y in (-0.62, 0.62):
        mb.box(-1.7, y - 0.03, zr + 0.05, 1.0, y + 0.03, zr + 0.1, M["dark"], bottom=True)
    # tangga aluminium di rak
    for y in (-0.22, 0.22):
        mb.box(-1.9, y - 0.03, zr + 0.1, 1.2, y + 0.03, zr + 0.16, M["steel"], bottom=True)
    for k in range(10):
        x = -1.8 + k * 0.32
        mb.box(x - 0.02, -0.22, zr + 0.11, x + 0.02, 0.22, zr + 0.15, M["steel"])
    # lampu rotator oranye
    mb.box(1.05, -0.35, zr, 1.25, 0.35, zr + 0.12, C.material("M_beacon", "#f08a1c", 0.3, emission=("#ff9a2a", 1.5)), bottom=True)
    # logo di kedua pintu + kap
    for sy, rz in ((-1, 0.0), (1, math.pi)):
        T = Matrix.Rotation(rz, 4, "Z") @ Matrix.Translation((0.15 if sy < 0 else -0.15, -0.905, 0.76)) @ RX90
        # lokal sebelum RX90: x = sepanjang pintu, y = tinggi, z = keluar (-Y dunia)
        mb.box(-1.15, -0.17, 0.0, 1.15, 0.17, 0.012, M["sign"], T, sides="", top=True)
        add_text(mb, "NUSANTARA NET", 0.2, M["sign_text"], T @ Matrix.Translation((0, 0, 0.014)))
    ob = mb.finish(coll)
    ob.location = Vector(loc)
    return ob


def tangga(coll, M, loc, L=5.0):
    """Tangga aluminium 5 m; pivot di kaki, bersandar ke +Y dengan sudut ~75 derajat."""
    mb = C.MB("tangga_a_visual", tex_m=1.0)
    ang = math.radians(15)
    d = Vector((0, math.sin(ang), math.cos(ang)))
    for x in (-0.22, 0.22):
        limb(mb, (x, 0, 0), Vector((x, 0, 0)) + d * L, 0.03, 0.03, M["steel"], seg=4, smooth=False)
    for k in range(1, int(L / 0.3)):
        p = d * (k * 0.3)
        mb.box(-0.22, p.y - 0.02, p.z - 0.02, 0.22, p.y + 0.02, p.z + 0.02, M["steel"])
    ob = mb.finish(coll)
    ob.location = Vector(loc)
    return ob


# ------------------------------------------------------------------ AYAM + KANDANG
def ayam(coll, M, loc, name="ayam_a", body_hex="#8a4a22", seed=1):
    mb = C.MB(name + "_visual", tex_m=0.5)
    body = C.material("M_" + name + "_bulu", body_hex, 0.85)
    red = C.material("M_jengger", "#c42a22", 0.6)
    beak = C.material("M_paruh", "#e0a83a", 0.6)
    mb.blob((0, 0, 0.24), 0.15, body, subdiv=1, jitter=0.05, squash=0.85, seed=seed)
    mb.blob((0.13, 0, 0.36), 0.07, body, subdiv=1, jitter=0.03, seed=seed + 1)
    mb.blob((-0.15, 0, 0.36), 0.08, C.material("M_ekor_" + name, "#2b2f2a" if body_hex != "#2b2b2b" else "#6a3a1a", 0.6), subdiv=1, jitter=0.2, squash=1.6, seed=seed + 2)
    mb.box(0.11, -0.012, 0.42, 0.16, 0.012, 0.46, red)
    mb.box(0.19, -0.015, 0.34, 0.24, 0.015, 0.37, beak)
    for y in (-0.05, 0.05):
        mb.box(-0.01, y - 0.012, 0, 0.01, y + 0.012, 0.14, beak)
    ob = mb.finish(coll)
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    return ob


def kandang(coll, M, loc):
    mb = C.MB("kandang_ayam_a_visual", tex_m=1.0)
    w, d, h = 1.6, 1.1, 1.0
    mb.box(-w / 2, -d / 2, 0.25, w / 2, d / 2, 0.3, M["wood"], bottom=True)
    for (x, y) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
        mb.box(x - 0.04, y - 0.04, 0, x + 0.04, y + 0.04, h + 0.25, M["wood_dk"])
    n = 11
    for k in range(n):                                  # bilah bambu depan/belakang
        x = -w / 2 + (k + 0.5) * w / n
        for y in (-d / 2, d / 2):
            mb.box(x - 0.018, y - 0.018, 0.3, x + 0.018, y + 0.018, h + 0.2, M["bamboo"])
    for k in range(7):
        y = -d / 2 + (k + 0.5) * d / 7
        for x in (-w / 2, w / 2):
            mb.box(x - 0.018, y - 0.018, 0.3, x + 0.018, y + 0.018, h + 0.2, M["bamboo"])
    mb.face([(-w / 2 - 0.15, -d / 2 - 0.2, h + 0.25), (w / 2 + 0.15, -d / 2 - 0.2, h + 0.25), (w / 2 + 0.15, d / 2 + 0.2, h + 0.45), (-w / 2 - 0.15, d / 2 + 0.2, h + 0.45)], M["zinc"])
    mb.face([(-w / 2 - 0.15, d / 2 + 0.2, h + 0.45), (w / 2 + 0.15, d / 2 + 0.2, h + 0.45), (w / 2 + 0.15, -d / 2 - 0.2, h + 0.25), (-w / 2 - 0.15, -d / 2 - 0.2, h + 0.25)], M["zinc"])
    return finish(mb, coll, "kandang_ayam_a", loc, dims=(1.9, 1.5, 1.5))


# ------------------------------------------------------------------ BECAK
def becak(coll, M, loc):
    mb = C.MB("becak_a_visual", tex_m=1.0)
    RXw = Matrix.Rotation(math.radians(90), 4, "X")
    body = C.material("M_becak_body", "#b8342c", 0.4)
    hood = C.material("M_becak_hood", "#6d1f24", 0.8)
    seat = C.material("M_becak_seat", "#2f4f8a", 0.7)
    def wheel(x, y, r=0.33):
        T = Matrix.Translation((x, y, r)) @ RXw
        mb.cyl(r, -0.025, 0.025, M["dark"], seg=12, M=T, top=True, bottom=True)
        mb.cyl(r * 0.25, -0.035, 0.035, M["steel"], seg=6, M=T, top=True, bottom=True)
    # kabin penumpang di depan (+X)
    for y in (-0.52, 0.52):
        wheel(0.55, y)
    mb.box(0.15, -0.48, 0.42, 1.05, 0.48, 0.62, body, bottom=True)              # dasar kabin
    mb.box(0.25, -0.44, 0.62, 0.75, 0.44, 0.75, seat)                           # jok
    mb.box(0.15, -0.48, 0.62, 0.28, 0.48, 1.2, body)                            # sandaran
    for y in (-0.48, 0.48):
        mb.box(0.28, y - 0.03, 0.62, 1.0, y + 0.03, 0.85, body)                 # sisi
    mb.box(0.95, -0.45, 0.15, 1.2, 0.45, 0.45, body)                            # pijakan kaki depan
    # kap (tenda) melengkung: dari belakang-bawah (sandaran) naik ke depan-atas, terbuka ke depan
    n = 8
    arc = []
    for k in range(n + 1):
        a = math.pi * 0.5 * k / n
        arc.append((0.15 + 0.62 * (1 - math.cos(a)), 0.95 + 0.72 * math.sin(a)))
    for (xa, za), (xb, zb) in zip(arc, arc[1:]):
        mb.face([(xa, -0.5, za), (xa, 0.5, za), (xb, 0.5, zb), (xb, -0.5, zb)], hood)
        mb.face([(xb, -0.5, zb), (xb, 0.5, zb), (xa, 0.5, za), (xa, -0.5, za)], hood)
    for y in (-0.5, 0.5):
        side = [(0.77, 0.95)] + arc
        mb.face([(x, y, z) for x, z in side], hood)
        mb.face([(x, y, z) for x, z in reversed(side)], hood)
    # rangka + sadel + roda belakang
    limb(mb, (0.15, 0, 0.5), (-0.9, 0, 0.55), 0.03, 0.03, M["dark"], seg=5)
    limb(mb, (-0.55, 0, 0.55), (-0.55, 0, 1.0), 0.025, 0.025, M["dark"], seg=5)
    mb.box(-0.7, -0.09, 1.0, -0.42, 0.09, 1.06, seat)
    wheel(-0.95, 0, 0.33)
    limb(mb, (-0.95, 0, 0.33), (-0.6, 0, 1.0), 0.02, 0.02, M["dark"], seg=4)
    limb(mb, (0.15, 0, 1.2), (-0.25, 0, 1.25), 0.02, 0.02, M["dark"], seg=4)    # setang di belakang kap
    for y in (-0.25, 0.25):
        limb(mb, (-0.25, 0, 1.25), (-0.3, y, 1.25), 0.02, 0.02, M["dark"], seg=4)
    return finish(mb, coll, "becak_a", loc, dims=(2.3, 1.2, 1.7))


# ------------------------------------------------------------------ SEKOLAH SD
def sekolah(coll, M, loc):
    import build_rumah as BR
    importlib.reload(BR)
    MR = BR.mats()
    mb = C.MB("sekolah_sd_a_visual", tex_m=2.0)
    W, D, h, pl = 26.0, 8.0, 3.4, 0.4
    ver = 2.4                                      # selasar depan
    mb.box(-W / 2 - 0.3, -D / 2 - ver, 0, W / 2 + 0.3, D / 2 + 0.3, pl, M["conc"])
    mb.box(-W / 2, -D / 2, pl, W / 2, D / 2, pl + h, MR["wall2"])
    mb.box(-W / 2 - 0.03, -D / 2 - 0.03, pl, W / 2 + 0.03, D / 2 + 0.03, pl + 0.7, C.material("M_dado_school", "#7c3b2c", 0.8), top=False)
    F = facade("front", W, D)
    rooms = 4
    rw = W / rooms
    for r in range(rooms):
        u0 = -W / 2 + r * rw
        BR.door(mb, F, u0 + 1.3, pl, MR)
        for k in range(3):
            BR.window(mb, F, u0 + 2.9 + k * 1.55, pl + 1.1, 1.1, 1.3, MR)
        # nomor kelas
        mb.box(u0 + 0.9, -0.04, pl + 2.4, u0 + 1.7, 0, pl + 2.75, MR["frame"], F, sides="-y")
        add_text(mb, "KELAS %d" % (r + 1), 0.12, M["sign"], F @ Matrix.Translation((u0 + 1.3, -0.05, pl + 2.57)) @ RX90)
        # sekat
        if r:
            mb.box(u0 - 0.06, -D / 2 - 0.02, pl, u0 + 0.06, -D / 2, pl + h, MR["wall2"])
    for side in ("back",):
        Fb = facade(side, W, D)
        for k in range(8):
            BR.window(mb, Fb, -W / 2 + 1.6 + k * 3.25, pl + 1.4, 1.2, 1.0, MR)
    for side in ("left", "right"):
        BR.window(mb, facade(side, W, D), 0, pl + 1.1, 1.1, 1.3, MR)
    # tiang selasar
    for k in range(10):
        x = -W / 2 + 0.3 + k * (W - 0.6) / 9
        mb.box(x - 0.13, -D / 2 - ver + 0.1, pl, x + 0.13, -D / 2 - ver + 0.36, pl + h, M["white_p"])
    # atap limas genteng menutup selasar
    e = 0.6
    x0, x1, y0, y1 = -W / 2 - e, W / 2 + e, -D / 2 - ver - e, D / 2 + e
    zr = pl + h
    dd = (y1 - y0) / 2
    zp = zr + 2.6
    ym = (y0 + y1) / 2
    R = MR["roof_t"]
    mb.face([(x0, y0, zr), (x1, y0, zr), (x1 - dd, ym, zp), (x0 + dd, ym, zp)], R)
    mb.face([(x1, y1, zr), (x0, y1, zr), (x0 + dd, ym, zp), (x1 - dd, ym, zp)], R)
    mb.face([(x1, y0, zr), (x1, y1, zr), (x1 - dd, ym, zp)], R)
    mb.face([(x0, y1, zr), (x0, y0, zr), (x0 + dd, ym, zp)], R)
    mb.face([(x0, y0, zr - 0.01), (x0, y1, zr - 0.01), (x1, y1, zr - 0.01), (x1, y0, zr - 0.01)], MR["fascia"])   # plafon
    for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        mb.box(min(a[0], b[0]) - 0.03, min(a[1], b[1]) - 0.03, zr - 0.25, max(a[0], b[0]) + 0.03, max(a[1], b[1]) + 0.03, zr, MR["fascia"])
    limb(mb, (x0 + dd, ym, zp), (x1 - dd, ym, zp), 0.12, 0.12, MR["ridge_t"], seg=6)
    # halaman depan: papan nama + tiang bendera
    yy = -D / 2 - ver - 4.0
    for x in (-3.2, 3.2):
        mb.box(x - 0.08, yy - 0.08, 0, x + 0.08, yy + 0.08, 2.6, M["galv"])
    mb.box(-3.4, yy - 0.06, 1.6, 3.4, yy + 0.06, 2.7, M["white_p"], bottom=True)
    add_text(mb, "SD NEGERI 1 NUSANTARA", 0.42, M["text_r"], Matrix.Translation((0, yy - 0.08, 2.28)) @ RX90)
    add_text(mb, "KECAMATAN DIGITAL", 0.22, M["sign"], Matrix.Translation((0, yy - 0.08, 1.85)) @ RX90)
    fx, fy = -8.0, yy - 1.0
    mb.box(fx - 0.8, fy - 0.8, 0, fx + 0.8, fy + 0.8, 0.3, M["conc"])
    mb.box(fx - 0.5, fy - 0.5, 0.3, fx + 0.5, fy + 0.5, 0.5, M["conc"])
    limb(mb, (fx, fy, 0.5), (fx, fy, 8.0), 0.05, 0.035, M["steel"], seg=8)
    mb.blob((fx, fy, 8.05), 0.07, M["gold"], subdiv=1, jitter=0)
    for (z0, z1, m) in ((7.85, 7.25, M["cloth_r"]), (7.25, 6.65, M["cloth_w"])):
        rows = []
        for k in range(7):
            t = k / 6
            rows.append((fx + 0.05 + 1.8 * t, 0.08 * math.sin(t * 6)))
        for (xa, ya), (xb, yb) in zip(rows, rows[1:]):
            mb.face([(xa, fy + ya, z1), (xb, fy + yb, z1), (xb, fy + yb, z0), (xa, fy + ya, z0)], m)
            mb.face([(xa, fy + ya, z0), (xb, fy + yb, z0), (xb, fy + yb, z1), (xa, fy + ya, z1)], m)
    return finish(mb, coll, "sekolah_sd_a", loc, dims=(W + 1.2, D + ver + 6.0, 8.0))


# ------------------------------------------------------------------ KURSI PLASTIK + MEJA (warung kopi)
def kursi_set(coll, M, loc):
    mb = C.MB("kursi_plastik_set_a_visual", tex_m=1.0)
    cols = [M["plastic_r"], C.material("M_plastic_blue", "#2f63b0", 0.5), C.material("M_plastic_green", "#3d8a4a", 0.5)]
    mb.cyl(0.42, 0.72, 0.76, M["white_p"], seg=12, top=True, bottom=True)
    mb.cyl(0.04, 0.0, 0.72, M["white_p"], seg=6, top=False)
    mb.cyl(0.25, 0.0, 0.03, M["white_p"], seg=8, top=True)
    for k in range(4):
        a = k * math.pi / 2 + 0.3
        cx, cy = 0.75 * math.cos(a), 0.75 * math.sin(a)
        R = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(a, 4, "Z")
        m = cols[k % 3]
        mb.box(-0.2, -0.2, 0.42, 0.2, 0.2, 0.46, m, R, bottom=True)
        mb.box(0.16, -0.2, 0.46, 0.2, 0.2, 0.85, m, R)
        for (x, y) in ((-0.18, -0.18), (0.18, -0.18), (0.18, 0.18), (-0.18, 0.18)):
            mb.box(x - 0.02, y - 0.02, 0, x + 0.02, y + 0.02, 0.42, m, R)
    # gelas kopi
    for (x, y) in ((0.15, 0.1), (-0.12, -0.15)):
        mb.cyl(0.04, 0.76, 0.86, M["glass"], seg=6, M=Matrix.Translation((x, y, 0)), top=True)
    return finish(mb, coll, "kursi_plastik_set_a", loc, dims=(2.0, 2.0, 0.9))


# ------------------------------------------------------------------ LAPANGAN BADMINTON
def tex_badminton(name, size=1024):
    H, W = size // 2, size
    a = np.zeros((H, W, 3), np.float32)
    a[:] = C.hex_srgb("#3f7f5a")
    a *= (0.95 + 0.1 * TR.fbm(W, 3, base=8, octaves=4)[:H, :])[..., None]
    wht = np.array([0.94, 0.94, 0.9], np.float32)
    L, Wd = 13.4, 6.1
    px = lambda x: int(round(x / L * (W - 1)))
    py = lambda y: int(round(y / Wd * (H - 1)))
    lw = 3
    for x in (0, 0.76, L / 2 - 1.98, L / 2, L / 2 + 1.98, L - 0.76, L):
        c = min(max(px(x), lw), W - lw)
        a[:, c - lw // 2:c + lw // 2 + 1] = wht
    for y in (0, 0.46, Wd - 0.46, Wd):
        c = min(max(py(y), lw), H - lw)
        a[c - lw // 2:c + lw // 2 + 1, :] = wht
    c = py(Wd / 2)
    a[c - 1:c + 2, :px(L / 2 - 1.98)] = wht
    a[c - 1:c + 2, px(L / 2 + 1.98):] = wht
    return C.image_from_array(name, a)


def badminton(coll, M, loc):
    mb = C.MB("lapangan_badminton_a_visual", tex_m=4.0)
    court = C.material("M_badminton_court", "#3f7f5a", 0.7, image=tex_badminton("T_badminton_court"))
    L, Wd = 13.4, 6.1
    mb.box(-L / 2 - 1.5, -Wd / 2 - 1.5, 0, L / 2 + 1.5, Wd / 2 + 1.5, 0.1, M["conc"])
    mb.face_uv([(-L / 2, -Wd / 2, 0.11), (L / 2, -Wd / 2, 0.11), (L / 2, Wd / 2, 0.11), (-L / 2, Wd / 2, 0.11)],
               [(0, 0), (1, 0), (1, 1), (0, 1)], court)
    for y in (-Wd / 2 - 0.3, Wd / 2 + 0.3):
        limb(mb, (0, y, 0.1), (0, y, 1.6), 0.03, 0.03, M["steel"], seg=6)
    net = C.material("M_net", "#222426", 0.8)
    mb.box(-0.01, -Wd / 2 - 0.3, 0.85, 0.01, Wd / 2 + 0.3, 1.55, net)
    mb.box(-0.02, -Wd / 2 - 0.3, 1.52, 0.02, Wd / 2 + 0.3, 1.58, M["white_p"])
    # lampu sorot di dua tiang
    for x in (-L / 2 - 1.2, L / 2 + 1.2):
        limb(mb, (x, Wd / 2 + 1.2, 0.1), (x, Wd / 2 + 1.2, 4.5), 0.05, 0.04, M["galv"], seg=6)
        mb.box(x - 0.25, Wd / 2 + 1.0, 4.4, x + 0.25, Wd / 2 + 1.15, 4.7, M["lamp"])
    return finish(mb, coll, "lapangan_badminton_a", loc, dims=(L + 3, Wd + 3, 0.2))


# ------------------------------------------------------------------ POHON MANGGA
def mangga(coll, M, loc, seed=41):
    rng = random.Random(seed)
    LM = BP.leaf_mats()
    mb = C.MB("tree_mango_a_visual", tex_m=1.5)
    H = 6.0
    top = Vector((0.1, 0.0, 2.0))
    limb(mb, (0, 0, 0), top, 0.3, 0.22, M["trunk"], seg=8)
    mb.cyl(0.42, 0, 0.25, M["trunk"], seg=8, r_top=0.3, top=False)
    cc = Vector((0.1, 0, 4.1))
    clumps = [(cc + Vector((0, 0, 0.4)), 2.0)]
    for k in range(7):
        a = k * 2 * math.pi / 7 + rng.uniform(-0.3, 0.3)
        c2 = cc + Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, rng.uniform(-0.6, 0.3)))
        clumps.append((c2, rng.uniform(1.25, 1.5)))
        limb(mb, top, c2 * 0.8 + top * 0.2, 0.14, 0.05, M["trunk"], seg=6)
    BP.leaf_cards(mb, rng, clumps, 260, 1.4, LM["card_g"], LM["card_d"], LM["inner"], cc.z)
    fr = [C.material("M_mango_green", "#8aa23a", 0.5), C.material("M_mango_ripe", "#e0a52f", 0.45)]
    for i in range(26):          # buah menggantung di bawah tajuk
        c2, r = clumps[rng.randrange(len(clumps))]
        a = rng.uniform(0, 2 * math.pi)
        p = c2 + Vector((math.cos(a) * r * 0.85, math.sin(a) * r * 0.85, -r * rng.uniform(0.2, 0.6)))
        mb.blob(tuple(p), 0.1, rng.choice(fr), subdiv=1, jitter=0.02, squash=1.5, seed=i)
    ob = finish(mb, coll, "tree_mango_a", loc, dims=(1.0, 1.0, H))
    C.soft_normals(ob, {"M_leafcard_green", "M_leafcard_dark", "M_leaf_inner"}, Vector((0.1, 0, 4.1)))
    return ob


# ------------------------------------------------------------------ PASAR KECIL
def pasar(coll, M, loc, seed=17):
    """Pasar tumpah kecil 13 x 9 m: 5 lapak beratap terpal warna-warni, meja dagangan (buah, sayur,
    ikan, kain), keranjang, peti, payung besar."""
    rng = random.Random(seed)
    mb = C.MB("pasar_kecil_a_visual", tex_m=2.0)
    tarps = [C.material("M_tarp_%d" % k, c, 0.75) for k, c in enumerate(("#2f6fb0", "#d0632b", "#3d8a4a", "#c9a23a", "#b33a3a"))]
    produce = [C.material("M_produce_%d" % k, c, 0.6) for k, c in enumerate(
        ("#d9442b", "#f0a830", "#e8d04a", "#5e9a34", "#3b7a2a", "#8a4f9c", "#c06a2a", "#a8c0c8", "#f2efe6", "#6b3a22"))]
    basket = C.material("M_basket", "#a07a43", 0.85)
    mb.box(-6.8, -4.8, 0, 6.8, 4.8, 0.08, M["conc"])
    stalls = [(-4.4, -2.2, 0), (0.0, -2.2, 0), (4.4, -2.2, 0), (-2.2, 2.4, math.pi), (2.2, 2.4, math.pi)]
    for k, (sx, sy, rz) in enumerate(stalls):
        R = Matrix.Translation((sx, sy, 0)) @ Matrix.Rotation(rz, 4, "Z")
        w, d = 3.6, 2.4
        for (x, y) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
            mb.box(x - 0.04, y - 0.04, 0.08, x + 0.04, y + 0.04, 2.4 + (0.4 if y > 0 else 0), M["wood_dk"], R)
        T = tarps[k % len(tarps)]
        mb.face([(-w / 2 - 0.2, -d / 2 - 0.4, 2.3), (w / 2 + 0.2, -d / 2 - 0.4, 2.3), (w / 2 + 0.2, d / 2 + 0.2, 2.85), (-w / 2 - 0.2, d / 2 + 0.2, 2.85)], T, R)
        mb.face([(-w / 2 - 0.2, d / 2 + 0.2, 2.85), (w / 2 + 0.2, d / 2 + 0.2, 2.85), (w / 2 + 0.2, -d / 2 - 0.4, 2.3), (-w / 2 - 0.2, -d / 2 - 0.4, 2.3)], T, R)
        mb.box(-w / 2 + 0.1, -d / 2 + 0.1, 0.75, w / 2 - 0.1, -d / 2 + 1.0, 0.82, M["wood"], R, bottom=True)   # meja
        for (x, y) in ((-w / 2 + 0.15, -d / 2 + 0.15), (w / 2 - 0.15, -d / 2 + 0.15), (w / 2 - 0.15, -d / 2 + 0.95), (-w / 2 + 0.15, -d / 2 + 0.95)):
            mb.box(x - 0.03, y - 0.03, 0.08, x + 0.03, y + 0.03, 0.75, M["wood_dk"], R)
        # tumpukan dagangan di meja (nampan + gundukan)
        for j in range(5):
            x = -w / 2 + 0.45 + j * 0.68
            mb.box(x - 0.3, -d / 2 + 0.2, 0.82, x + 0.3, -d / 2 + 0.9, 0.85, basket, R)
            m = rng.choice(produce)
            for q in range(5):
                p = R @ Vector((x + rng.uniform(-0.18, 0.18), -d / 2 + 0.55 + rng.uniform(-0.2, 0.2), 0.9 + q * 0.025))
                mb.blob(tuple(p), rng.uniform(0.08, 0.12), m, subdiv=1, jitter=0.1, squash=0.7, seed=k * 50 + j * 7 + q)
        # keranjang & peti di tanah
        for j in range(3):
            x = rng.uniform(-w / 2 + 0.3, w / 2 - 0.3)
            y = rng.uniform(0.1, d / 2 - 0.3)
            if rng.random() < 0.5:
                mb.cyl(0.25, 0.08, 0.45, basket, seg=8, M=R @ Matrix.Translation((x, y, 0)), r_top=0.3, top=True)
                mb.blob(tuple(R @ Vector((x, y, 0.45))), 0.22, rng.choice(produce), subdiv=1, jitter=0.15, squash=0.5, seed=j)
            else:
                mb.box(x - 0.3, y - 0.22, 0.08, x + 0.3, y + 0.22, 0.4, M["wood"], R)
    # payung besar di tengah + gerobak sayur
    limb(mb, (0, 0.2, 0.08), (0, 0.2, 2.7), 0.04, 0.04, M["galv"], seg=6)
    mb.cyl(1.8, 2.4, 2.95, M["umbrella"], seg=8, M=Matrix.Translation((0, 0.2, 0)), r_top=0.05, top=True, bottom=True, smooth=False)
    mb.box(-5.8, 2.6, 0.08, -4.6, 3.6, 0.7, M["wood"], bottom=True)
    for j in range(6):
        mb.blob((-5.6 + (j % 3) * 0.4, 2.85 + (j // 3) * 0.45, 0.8), 0.17, produce[3 + j % 2], subdiv=1, jitter=0.15, squash=0.8, seed=90 + j)
    # papan "PASAR KAMPUNG"
    mb.box(-1.6, -4.85, 2.5, 1.6, -4.75, 3.1, M["sign_green"], sides="-y+x-x+y")
    add_text(mb, "PASAR KAMPUNG", 0.32, M["text_w"], Matrix.Translation((0, -4.87, 2.8)) @ RX90)
    for x in (-1.5, 1.5):
        mb.box(x - 0.05, -4.85, 0.08, x + 0.05, -4.75, 2.5, M["galv"])
    return finish(mb, coll, "pasar_kecil_a", loc, dims=(13.6, 9.6, 3.2))


# ------------------------------------------------------------------ KOLAM IKAN + SAUNG
def kolam(coll, M, loc, seed=23):
    rng = random.Random(seed)
    mb = C.MB("kolam_ikan_a_visual", tex_m=2.0)
    water = C.material("M_pond_water", "#3e5f45", 0.06)
    try:
        b = next(n for n in water.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["IOR"].default_value = 1.333
    except Exception:
        pass
    for (cx, cy, w, d) in ((-3.0, 0, 6.0, 4.4), (3.6, 0, 5.0, 4.4)):
        T = Matrix.Translation((cx, cy, 0))
        t = 0.25
        mb.box(-w / 2 - t, -d / 2 - t, 0, w / 2 + t, -d / 2, 0.45, M["conc"], T, sides="-y+x-x+y")
        mb.box(-w / 2 - t, d / 2, 0, w / 2 + t, d / 2 + t, 0.45, M["conc"], T, sides="-y+x-x+y")
        mb.box(-w / 2 - t, -d / 2, 0, -w / 2, d / 2, 0.45, M["conc"], T, sides="-y+x-x+y")
        mb.box(w / 2, -d / 2, 0, w / 2 + t, d / 2, 0.45, M["conc"], T, sides="-y+x-x+y")
        mb.face([(-w / 2, -d / 2, 0.32), (w / 2, -d / 2, 0.32), (w / 2, d / 2, 0.32), (-w / 2, d / 2, 0.32)], water, T)
        for k in range(6):                                  # ikan di permukaan (siluet oranye/gelap)
            x, y = rng.uniform(-w / 2 + 0.4, w / 2 - 0.4), rng.uniform(-d / 2 + 0.4, d / 2 - 0.4)
            mb.blob(tuple(T @ Vector((x, y, 0.31))), 0.12, C.material("M_fish_%d" % (k % 2), ("#e07a2a", "#3a3f3a")[k % 2], 0.4), subdiv=1, jitter=0, squash=0.25, seed=k)
        for k in range(3):                                  # teratai
            x, y = rng.uniform(-w / 2 + 0.5, w / 2 - 0.5), rng.uniform(-d / 2 + 0.5, d / 2 - 0.5)
            mb.cyl(0.32, 0.325, 0.335, M["leaf_lt"], seg=8, M=T @ Matrix.Translation((x, y, 0)), top=True)
            mb.blob(tuple(T @ Vector((x + 0.1, y, 0.38))), 0.06, M["pink"], subdiv=1, jitter=0)
    # pancuran bambu masuk kolam
    limb(mb, (-6.6, 1.4, 0.0), (-6.6, 1.4, 0.9), 0.05, 0.05, M["bamboo"], seg=6)
    limb(mb, (-6.6, 1.4, 0.85), (-5.6, 1.4, 0.7), 0.05, 0.05, M["bamboo"], seg=6)
    # saung kayu di sisi belakang
    sx, sy = 0.6, 4.4
    T = Matrix.Translation((sx, sy, 0))
    for (x, y) in ((-1.4, -1.0), (1.4, -1.0), (1.4, 1.0), (-1.4, 1.0)):
        mb.box(x - 0.07, y - 0.07, 0, x + 0.07, y + 0.07, 2.4, M["wood_dk"], T)
    mb.box(-1.5, -1.1, 0.5, 1.5, 1.1, 0.58, M["wood"], T, bottom=True)
    zr, zp, o = 2.4, 3.3, 0.35
    for (pa, pb, pc, pd) in (((-1.5 - o, -1.1 - o, zr), (1.5 + o, -1.1 - o, zr), (1.5 + o, 0, zp), (-1.5 - o, 0, zp)),
                             ((1.5 + o, 1.1 + o, zr), (-1.5 - o, 1.1 + o, zr), (-1.5 - o, 0, zp), (1.5 + o, 0, zp))):
        thatch = C.material("M_thatch", "#9a7a45", 0.95, image=BP.tex_rows_v("T_thatch", "#9c7c47", "#7a5c30"))
        mb.face([pa, pb, pc, pd], thatch, T)
        mb.face([pd, pc, pb, pa], thatch, T)
    mb.box(-0.4, -0.3, 0.58, 0.4, 0.3, 0.64, M["wood_dk"], T)   # meja lesehan
    # pancing bersandar
    limb(mb, (2.6, 2.2, 0), (4.4, 0.6, 2.4), 0.015, 0.008, M["bamboo"], seg=4)
    return finish(mb, coll, "kolam_ikan_a", loc, dims=(13.0, 11.0, 3.3))


# ------------------------------------------------------------------ KERBAU, CAPING, ORANG-ORANGAN SAWAH, BOLA, KERUCUT
def kerbau(coll, M, loc):
    mb = C.MB("kerbau_a_visual", tex_m=1.0)
    hide = C.material("M_kerbau", "#4a4744", 0.8)
    horn = C.material("M_tanduk", "#2c2924", 0.5)
    mud = C.material("M_lumpur", "#6b5a3e", 0.95)
    mb.blob((0, 0, 1.0), 0.55, hide, subdiv=2, jitter=0.04, squash=0.75, seed=1, M=Matrix.Diagonal((1.75, 0.95, 1.0, 1.0)))
    mb.blob((1.05, 0, 1.15), 0.32, hide, subdiv=1, jitter=0.05, seed=2)
    mb.blob((1.35, 0, 1.0), 0.24, hide, subdiv=1, jitter=0.04, squash=0.9, seed=3, M=Matrix.Translation((1.35, 0, 1.0)) @ Matrix.Diagonal((1.3, 0.85, 1, 1)) @ Matrix.Translation((-1.35, 0, -1.0)))
    for sy in (-1, 1):                                    # tanduk melengkung ke belakang
        pts = [Vector((1.25, sy * 0.15, 1.3)), Vector((1.2, sy * 0.45, 1.42)), Vector((1.0, sy * 0.68, 1.5)), Vector((0.8, sy * 0.72, 1.62))]
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            limb(mb, a, b, 0.07 - k * 0.02, 0.05 - k * 0.02, horn, seg=6)
        mb.blob((1.25, sy * 0.24, 1.25), 0.07, hide, subdiv=1, jitter=0, squash=0.5)    # telinga
    for (x, y) in ((0.6, -0.28), (0.6, 0.28), (-0.6, -0.28), (-0.6, 0.28)):
        limb(mb, (x, y, 0.85), (x, y, 0.3), 0.12, 0.09, hide, seg=6)
        limb(mb, (x, y, 0.3), (x, y, 0.0), 0.09, 0.08, mud, seg=6)
    limb(mb, (-0.95, 0, 1.15), (-1.1, 0, 0.55), 0.03, 0.02, hide, seg=4)               # ekor
    ob = mb.finish(coll)
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    C.make_collider(ob, "kerbau_a_collider", coll, dims=(2.4, 1.0, 1.5))
    return ob


def caping(coll, M, loc):
    """Caping (topi petani) - ditaruh di atas kepala warga pada z ~1.62."""
    mb = C.MB("caping_a_visual", tex_m=0.5)
    straw = C.material("M_caping", "#d7b878", 0.85, image=BP.tex_rows_v("T_caping", "#d9bb7c", "#b8995a", n=24))
    mb.cyl(0.34, 0.0, 0.2, straw, seg=14, r_top=0.02, top=True, bottom=True, smooth=False)
    ob = mb.finish(coll)
    ob.location = Vector(loc)
    return ob


def orang_sawah(coll, M, loc):
    mb = C.MB("orang_sawah_a_visual", tex_m=1.0)
    limb(mb, (0, 0, 0), (0, 0, 2.1), 0.04, 0.035, M["bamboo"], seg=5)
    limb(mb, (-0.8, 0, 1.55), (0.8, 0, 1.55), 0.03, 0.03, M["bamboo"], seg=5)
    shirt = C.material("M_scarecrow_shirt", "#8a3b30", 0.9)
    mb.box(-0.6, -0.1, 1.1, 0.6, 0.1, 1.62, shirt, bottom=True)
    mb.blob((0, 0, 1.85), 0.17, C.material("M_karung", "#c9b48a", 0.9), subdiv=1, jitter=0.08)
    mb.cyl(0.36, 1.92, 2.1, C.material("M_caping", "#d7b878", 0.85), seg=12, r_top=0.02, top=True, bottom=True, smooth=False)
    for x in (-0.75, 0.75):                                # tali berkibar
        mb.face([(x, 0, 1.5), (x + 0.06, 0, 1.5), (x + 0.15, 0.05, 1.1), (x + 0.1, 0.05, 1.1)], M["cloth_w"])
    return finish(mb, coll, "orang_sawah_a", loc, dims=(1.6, 0.4, 2.1))


def bola(coll, M, loc):
    mb = C.MB("bola_a_visual", tex_m=0.3)
    mb.blob((0, 0, 0.11), 0.11, M["white_p"], subdiv=1, jitter=0)
    mb.blob((0.02, -0.03, 0.2), 0.04, M["dark"], subdiv=1, jitter=0, squash=0.4)
    ob = mb.finish(coll)
    ob.location = Vector(loc)
    return ob


def kerucut(coll, M, loc):
    mb = C.MB("kerucut_a_visual", tex_m=0.5)
    org = C.material("M_cone_orange", "#ef6a1f", 0.5)
    mb.box(-0.2, -0.2, 0, 0.2, 0.2, 0.04, org, bottom=True)
    mb.cyl(0.15, 0.04, 0.7, org, seg=10, r_top=0.03, top=True)
    mb.cyl(0.115, 0.32, 0.42, M["white_p"], seg=10, r_top=0.098, top=False)
    ob = mb.finish(coll)
    ob.location = Vector(loc)
    return ob


# ------------------------------------------------------------------ build
def build():
    sc = C.get_scene("SC_fasilitas")
    coll = C.get_collection("fasilitas", sc)
    C.clear_collection(coll)
    M = mats()
    objs = {
        "bts_tower_a": bts_tower(coll, M, (0, 0, 0)),
        "musholla_a": musholla(coll, M, (20, 0, 0)),
        "gapura_a": gapura(coll, M, (40, 0, 0)),
        "pos_ronda_a": pos_ronda(coll, M, (55, 0, 0)),
        "gerobak_bakso_a": gerobak(coll, M, (62, 0, 0)),
        "umbul_a": umbul(coll, M, (68, 0, 0)),
        "tiang_pln_a": tiang_pln(coll, M, (74, 0, 0)),
        "tiang_trafo_a": tiang_pln(coll, M, (80, 0, 0), trafo=True),
        "car_dinas_kit_a": car_dinas_kit(coll, M, (88, 0, 0)),
        "tangga_a": tangga(coll, M, (96, 0, 0)),
        "ayam_a": ayam(coll, M, (100, 0, 0)),
        "ayam_b": ayam(coll, M, (101, 0, 0), name="ayam_b", body_hex="#efe9dc", seed=5),
        "ayam_c": ayam(coll, M, (102, 0, 0), name="ayam_c", body_hex="#2b2b2b", seed=9),
        "kandang_ayam_a": kandang(coll, M, (105, 0, 0)),
        "becak_a": becak(coll, M, (110, 0, 0)),
        "sekolah_sd_a": sekolah(coll, M, (135, 0, 0)),
        "kursi_plastik_set_a": kursi_set(coll, M, (160, 0, 0)),
        "lapangan_badminton_a": badminton(coll, M, (175, 0, 0)),
        "tree_mango_a": mangga(coll, M, (195, 0, 0)),
        "pasar_kecil_a": pasar(coll, M, (215, 0, 0)),
        "kolam_ikan_a": kolam(coll, M, (235, 0, 0)),
        "kerbau_a": kerbau(coll, M, (250, 0, 0)),
        "caping_a": caping(coll, M, (255, 0, 0)),
        "orang_sawah_a": orang_sawah(coll, M, (258, 0, 0)),
        "bola_a": bola(coll, M, (262, 0, 0)),
        "kerucut_a": kerucut(coll, M, (264, 0, 0)),
    }
    cam = C.render_rig(sc)
    tiles = []
    for n, ob in objs.items():
        p = os.path.join(C.RENDERS, n + ".png")
        C.render_objects(sc, cam, [ob], p)
        im = bpy.data.images.load(p, check_existing=False)
        w, h = im.size
        a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
        bpy.data.images.remove(im)
        bg = np.array([0.93, 0.91, 0.86, 1], np.float32)
        t = a * a[..., 3:4] + bg * (1 - a[..., 3:4])
        t[..., 3] = 1
        tiles.append(t)
    ncol = 5
    while len(tiles) % ncol:
        tiles.append(np.ones_like(tiles[0]) * np.array([0.93, 0.91, 0.86, 1], np.float32))
    rows = [np.concatenate(tiles[r * ncol:(r + 1) * ncol], 1) for r in range(len(tiles) // ncol)]
    sheet = np.concatenate(rows[::-1], 0)[::2, ::2]   # baris bawah gambar = baris atas file; setengah ukuran
    o = bpy.data.images.new("fas_sheet", sheet.shape[1], sheet.shape[0])
    o.pixels.foreach_set(sheet.ravel())
    o.filepath_raw = os.path.join(C.RENDERS, "fasilitas_sheet.png")
    o.file_format = "PNG"
    o.save()
    bpy.data.images.remove(o)
    blend = C.save_group(sc, "fasilitas.blend")
    for n, ob in objs.items():
        print(n, "tris", C.tris(ob), "dims", tuple(round(v, 2) for v in ob.dimensions))
    print("saved", blend)
    return objs


if __name__ == "__main__":
    build()
