"""Properti kampung: tiang ODP, kantor Nusantara Net, pohon rindang, pohon berbunga kuning,
kelapa, pisang, semak bunga pink, tiang lampu jalan.
Jalankan: blender --background --python scripts/build_properti.py
Hasil: scene SC_properti, render ke renders/, file blend/properti.blend.
"""
import sys, os, math, random, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(globals().get("__file__", r"D:\Blender-DigitalNusantara\scripts\x.py"))))
import common as C
importlib.reload(C)
import bpy
import numpy as np
from mathutils import Matrix, Vector


def mats():
    M = {}
    M["concrete"] = C.material("M_concrete", "#a9a59d", 0.9, image=C.tex_noise("T_concrete", "#a7a39b", amount=0.07, seed=21, blur=1))
    M["metal"] = C.material("M_metal_gray", "#8d9296", 0.45, 0.6)
    M["odp"] = C.material("M_odp_box", "#d3d5d2", 0.5)
    M["dark"] = C.material("M_dark_plastic", "#1f2124", 0.6)
    M["cable"] = C.material("M_cable_black", "#141414", 0.5)
    M["label"] = C.material("M_label_blue", "#2c4a74", 0.5)
    M["white"] = C.material("M_office_white", "#f1efe9", 0.85, image=C.tex_noise("T_office_white", "#efede7", amount=0.025, seed=22))
    M["roof"] = C.material("M_flat_roof", "#b6b1a8", 0.95)
    M["plinth"] = C.material("M_plinth", "#9c9285", 0.95)
    M["glass"] = C.material("M_glass", "#3b4f5e", 0.15)
    M["frame"] = C.material("M_alu_frame", "#cfd2d4", 0.4, 0.5)
    M["sign"] = C.material("M_sign_navy", "#22324d", 0.5)
    M["sign_text"] = C.material("M_sign_text", "#f5f2ea", 0.4)
    M["dish"] = C.material("M_dish_white", "#ecebe6", 0.4)
    M["fence"] = C.material("M_fence_white", "#ece6da", 0.8)
    M["trunk"] = C.material("M_bark", "#5b4330", 0.9, image=C.tex_noise("T_bark", "#5a4230", amount=0.18, seed=23, blur=1, streaks=0.3))
    M["leaf"] = C.material("M_leaf_green", "#4f7a2c", 0.8, image=C.tex_noise("T_leaf", "#4d792b", amount=0.16, seed=24, blur=2))
    M["leaf_dk"] = C.material("M_leaf_dark", "#3a5f24", 0.8, image=C.tex_noise("T_leaf_dk", "#385d22", amount=0.16, seed=25, blur=2))
    M["leaf_lt"] = C.material("M_leaf_light", "#6f9a37", 0.8, image=C.tex_noise("T_leaf_lt", "#6c9735", amount=0.14, seed=26, blur=2))
    M["yellow"] = C.material("M_flower_yellow", "#d8a92c", 0.8, image=C.tex_noise("T_flower_yellow", "#d6a62a", amount=0.16, seed=27, blur=2))
    M["yellow_dk"] = C.material("M_flower_yellow_dk", "#b78a22", 0.8)
    M["palm_trunk"] = C.material("M_palm_trunk", "#8a7660", 0.9)
    M["palm_ring"] = C.material("M_palm_ring", "#6c5b49", 0.9)
    M["frond"] = C.material("M_frond", "#5e8a2d", 0.75)
    M["frond_dry"] = C.material("M_frond_dry", "#9b8a4c", 0.8)
    M["coconut"] = C.material("M_coconut", "#6f7a2a", 0.6)
    M["banana_leaf"] = C.material("M_banana_leaf", "#78a43a", 0.7)
    M["banana_stem"] = C.material("M_banana_stem", "#7d8f45", 0.8)
    M["pink"] = C.material("M_flower_pink", "#e18aac", 0.7)
    M["lamp"] = C.material("M_lamp_glow", "#fff2d2", 0.3, emission=("#ffe7b8", 2.0))
    return M


def limb(mb, a, b, r0, r1, m, seg=8, smooth=True):
    a, b = Vector(a), Vector(b)
    v = b - a
    Mx = Matrix.Translation(a) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mb.cyl(r0, 0, v.length, m, seg=seg, M=Mx, r_top=r1, top=True, smooth=smooth)


def finish(mb, coll, name, loc, dims=None, pad=0.0, bevel=0.0):
    ob = mb.finish(coll, bevel=bevel)
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    C.make_collider(ob, name + "_collider", coll, dims=dims, pad=pad)
    return ob


# ------------------------------------------------------------------ tiang ODP
def odp_pole(coll, M, loc):
    mb = C.MB("odp_pole_a_visual", tex_m=2.0)
    mb.box(-0.3, -0.3, 0, 0.3, 0.3, 0.25, M["concrete"])
    mb.cyl(0.14, 0.2, 7.5, M["concrete"], seg=10, r_top=0.09)
    mb.box(-0.7, -0.05, 6.95, 0.7, 0.05, 7.07, M["metal"], bottom=True)       # palang atas
    for x in (-0.6, 0.6):
        mb.cyl(0.035, 7.07, 7.2, M["dark"], seg=6, M=Matrix.Translation((x, 0, 0)))
    for z in (2.38, 2.72, 6.2):                                              # klem
        mb.cyl(0.135, z, z + 0.04, M["dark"], seg=10, top=False)
    # kotak ODP di sisi depan (-Y)
    mb.box(-0.19, -0.33, 2.25, 0.19, -0.13, 2.85, M["odp"], bottom=True)
    mb.box(-0.17, -0.345, 2.28, 0.17, -0.33, 2.82, M["odp"], sides="-y+x-x", top=False)   # pintu
    mb.box(-0.12, -0.35, 2.62, 0.12, -0.345, 2.74, M["label"], sides="-y", top=False)    # label
    mb.box(-0.04, -0.355, 2.45, 0.04, -0.345, 2.52, M["dark"], sides="-y+x-x")            # kunci
    # kabel drop keluar dari bawah ODP
    for i, (dx, dy) in enumerate(((-0.6, -0.8), (0.1, -1.0), (0.8, -0.6))):
        a = Vector((-0.1 + i * 0.1, -0.24, 2.27))
        dvec = Vector((dx, dy, 0)).normalized()
        # kabel drop keluar menyamping dengan lendutan, dipotong 1.4 m dari tiang (sisanya urusan game)
        pts = [a + dvec * (1.4 * t) + Vector((0, 0, -0.25 * math.sin(math.pi * t) + 0.35 * t)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
        for p, q in zip(pts, pts[1:]):
            limb(mb, p, q, 0.012, 0.012, M["cable"], seg=4, smooth=False)
    # gulungan kabel cadangan (slack) di 5.6 m
    pts = [Vector((0.28 * math.cos(t), -0.18 + 0.28 * math.sin(t) * 0.5, 5.6 + 0.28 * math.sin(t))) for t in
           [2 * math.pi * k / 10 for k in range(11)]]
    for p, q in zip(pts, pts[1:]):
        limb(mb, p, q, 0.018, 0.018, M["cable"], seg=4, smooth=False)
    # kabel utama ke atas tiang
    limb(mb, (0.0, -0.13, 2.85), (0.0, -0.11, 6.95), 0.015, 0.015, M["cable"], seg=4, smooth=False)
    return finish(mb, coll, "odp_pole_a", loc, dims=(0.6, 0.6, 7.5))


# ------------------------------------------------------------------ kantor
def office(coll, M, loc):
    w, d, h = 9.0, 7.0, 4.2
    mb = C.MB("office_nusantara_net_visual", tex_m=3.0)
    mb.box(-w / 2 - 0.25, -d / 2 - 0.25, 0, w / 2 + 0.25, d / 2 + 0.25, 0.3, M["plinth"])
    mb.box(-w / 2, -d / 2, 0.3, w / 2, d / 2, h, M["white"], top=False)
    mb.box(-w / 2 + 0.2, -d / 2 + 0.2, h - 0.2, w / 2 - 0.2, d / 2 - 0.2, h + 0.05, M["roof"], sides="")
    t = 0.22
    for x0, y0, x1, y1 in ((-w / 2 - 0.05, -d / 2 - 0.05, w / 2 + 0.05, -d / 2 + t), (-w / 2 - 0.05, d / 2 - t, w / 2 + 0.05, d / 2 + 0.05),
                           (-w / 2 - 0.05, -d / 2, -w / 2 + t, d / 2), (w / 2 - t, -d / 2, w / 2 + 0.05, d / 2)):
        mb.box(x0, y0, h, x1, y1, h + 0.45, M["white"])
    mb.box(-w / 2 - 0.08, -d / 2 - 0.08, h + 0.45, w / 2 + 0.08, d / 2 + 0.08, h + 0.52, M["frame"], sides="-y+x+y-x", top=False)
    F = Matrix.Translation((0, -d / 2, 0))
    Rr = Matrix.Translation((w / 2, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z")
    s = "-y+x-x"
    # pintu kaca ganda + kanopi
    du = -2.0
    mb.box(du - 1.0, -0.06, 0.3, du + 1.0, 0, 2.75, M["frame"], F, sides=s)
    mb.box(du - 0.92, -0.08, 0.3, du - 0.03, -0.05, 2.67, M["glass"], F, sides=s)
    mb.box(du + 0.03, -0.08, 0.3, du + 0.92, -0.05, 2.67, M["glass"], F, sides=s)
    mb.box(du - 1.5, -1.3, 2.95, du + 1.5, 0, 3.1, M["white"], F, bottom=True, sides=s)
    mb.box(du - 0.9, -1.6, 0, du + 0.9, -0.25, 0.15, M["plinth"], F)
    # papan nama + teks
    mb.box(-0.4, -0.12, 3.25, 3.9, 0, 4.05, M["sign"], F, sides=s)
    tm = C.text_mesh("NUSANTARA NET", size=0.5, extrude=0.015)
    T = F @ Matrix.Translation((1.75, -0.14, 3.65)) @ Matrix.Rotation(math.radians(90), 4, "X")
    mb.add_mesh(tm, M["sign_text"], T)
    import bpy
    bpy.data.meshes.remove(tm)
    # jendela
    def win(Mx, u, z0, ww, wh):
        mb.box(u - ww / 2 - 0.07, -0.05, z0 - 0.07, u + ww / 2 + 0.07, 0, z0 + wh + 0.07, M["frame"], Mx, sides=s)
        mb.box(u - ww / 2, -0.07, z0, u + ww / 2, -0.04, z0 + wh, M["glass"], Mx, sides=s, top=False)
        mb.box(u - 0.02, -0.09, z0, u + 0.02, -0.05, z0 + wh, M["frame"], Mx, sides=s)
    win(F, 0.6, 1.0, 1.6, 1.5)
    win(F, 2.9, 1.0, 1.6, 1.5)
    for u in (-2.2, 0.0, 2.2):
        win(Rr, u, 1.0, 1.4, 1.5)
    mb.box(1.0, -0.45, 2.5, 1.9, 0, 3.0, M["frame"], Rr, sides=s)  # unit AC luar
    # parabola + tiang antena di atap
    mb.box(1.6, 0.4, h + 0.05, 2.6, 1.4, h + 0.25, M["metal"])
    dish_c = Vector((2.1, 0.9, h + 1.1))
    nrm = Vector((1.0, -1.0, 1.25)).normalized()
    Md = Matrix.Translation(dish_c) @ nrm.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mb.cyl(0.14, 0.0, 0.32, M["dish"], seg=16, M=Md, r_top=0.95, top=False, bottom=True, smooth=True)
    limb(mb, (2.1, 0.9, h + 0.25), dish_c, 0.06, 0.06, M["metal"], seg=6)
    limb(mb, dish_c + nrm * 0.3 + Vector((0, 0, -0.6)), dish_c + nrm * 0.85, 0.02, 0.02, M["metal"], seg=4)
    mb.box(*(dish_c + nrm * 0.85 - Vector((0.06, 0.06, 0.06))), *(dish_c + nrm * 0.85 + Vector((0.06, 0.06, 0.06))), M["dark"])
    limb(mb, (-3.2, 2.2, h + 0.05), (-3.2, 2.2, h + 3.5), 0.06, 0.04, M["metal"], seg=6)
    for a in (0, 120, 240):
        r = math.radians(a)
        Ma = Matrix.Translation((-3.2 + 0.12 * math.cos(r), 2.2 + 0.12 * math.sin(r), h + 2.6)) @ Matrix.Rotation(r + math.pi / 2, 4, "Z")
        mb.box(-0.09, -0.03, 0, 0.09, 0.03, 0.7, M["dish"], Ma)
    mb.cyl(0.5, h + 0.05, h + 1.2, M["dark"], seg=12, M=Matrix.Translation((-2.6, -1.6, 0)))   # toren air
    # pagar depan rendah
    fy = -d / 2 - 2.6
    for a0, a1 in ((-w / 2 - 0.8, du - 1.1), (du + 1.1, w / 2 + 0.8)):
        mb.box(a0, fy - 0.07, 0, a1, fy + 0.07, 0.3, M["plinth"])
        mb.box(a0, fy - 0.03, 0.78, a1, fy + 0.03, 0.83, M["fence"])
        n = int((a1 - a0) / 0.3)
        for i in range(n + 1):
            xx = a0 + (a1 - a0) * i / n
            mb.box(xx - 0.025, fy - 0.025, 0.3, xx + 0.025, fy + 0.025, 0.85, M["fence"])
    for sx in (-w / 2 - 0.8, w / 2 + 0.8):
        mb.box(sx - 0.05, fy, 0, sx + 0.05, -d / 2 - 0.25, 0.3, M["plinth"])
    return finish(mb, coll, "office_nusantara_net", loc)


# ------------------------------------------------------------------ vegetasi
def canopy(mb, rng, center, spread, n, r_range, mats_seq, squash=0.85, jitter=0.22):
    cx, cy, cz = center
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        rr = spread * math.sqrt(rng.uniform(0.05, 1.0))
        z = cz + rng.uniform(-0.4, 0.5) * spread * 0.45 + (1 - rr / spread) * 0.5
        p = (cx + math.cos(a) * rr, cy + math.sin(a) * rr, z)
        m = mats_seq[0] if z < cz - 0.1 else mats_seq[min(len(mats_seq) - 1, 1 + (i % (len(mats_seq) - 1)))]
        mb.blob(p, rng.uniform(*r_range), m, subdiv=2, jitter=jitter, squash=squash, seed=rng.randint(0, 9999))


LEAF_GREEN = ["#4c7a2b", "#5e8c33", "#6f9b3a", "#83a845", "#98b552", "#466f28", "#a7b85c"]
LEAF_DARK = ["#3c6526", "#4a722b", "#557d30", "#355d22"]
LEAF_YELLOW = ["#d9a92a", "#e4bb3e", "#c99422", "#efc955", "#b7861f"]


def leaf_mats():
    M = {}
    M["card_g"] = C.material_alpha("M_leafcard_green", C.tex_leaf_cluster("T_leafcard_green", LEAF_GREEN, seed=31))
    M["card_d"] = C.material_alpha("M_leafcard_dark", C.tex_leaf_cluster("T_leafcard_dark", LEAF_DARK, seed=32))
    M["card_y"] = C.material_alpha("M_leafcard_yellow", C.tex_leaf_cluster("T_leafcard_yellow", LEAF_YELLOW + ["#6f9b3a"], seed=33, leaf_len=(22, 40)))
    M["card_p"] = C.material_alpha("M_leafcard_pink", C.tex_leaf_cluster("T_leafcard_pink", LEAF_GREEN, n=300, seed=34, leaf_len=(18, 34),
                                                                        flower=["#e88fb2", "#f2a9c4", "#d9739c"], flower_n=140))
    M["inner"] = C.material("M_leaf_inner", "#2e4a1d", 0.95)
    M["inner_y"] = C.material("M_leaf_inner_yellow", "#5e4814", 0.95)
    return M


def leaf_cards(mb, rng, clumps, n, size, mat_top, mat_low, inner_mat, cz):
    """clumps: list (center Vector, radius). Kartu daun di kulit tiap gumpalan + inti gelap."""
    for (cc, r) in clumps:
        mb.blob(tuple(cc), r * 0.58, inner_mat, subdiv=2, jitter=0.15, squash=0.85, seed=rng.randint(0, 9999))
    for i in range(n):
        cc, r = clumps[rng.randrange(len(clumps))]
        while True:
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 1)))
            if 0.2 < d.length <= 1:
                break
        d.normalize()
        p = cc + d * r * rng.uniform(0.55, 1.0)
        nrm = (d * 0.7 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.3).normalized()
        t = nrm.orthogonal().normalized()
        b = nrm.cross(t)
        a = rng.uniform(0, 2 * math.pi)
        t, b = t * math.cos(a) + b * math.sin(a), b * math.cos(a) - t * math.sin(a)
        s = size * rng.uniform(0.8, 1.2) / 2
        q = [p - t * s - b * s, p + t * s - b * s, p + t * s + b * s, p - t * s + b * s]
        m = mat_low if p.z < cz - 0.2 else mat_top
        mb.face_uv([tuple(v) for v in q], [(0, 0), (1, 0), (1, 1), (0, 1)], m)


def tree_cards(coll, M, L, name, loc, flower=False, seed=1, H=6.5, spread=2.6):
    rng = random.Random(seed)
    mb = C.MB(name + "_visual", tex_m=1.5)
    top = Vector((0.15, 0.05, H * 0.38))
    limb(mb, (0, 0, 0), top, 0.26, 0.17, M["trunk"], seg=8)
    mb.cyl(0.36, 0, 0.25, M["trunk"], seg=8, r_top=0.26, top=False)
    cc = Vector((0.1, 0.0, H * 0.66))
    clumps = [(cc + Vector((0, 0, 0.3)), 1.9)]
    for k in range(6):
        a = k * 2 * math.pi / 6 + rng.uniform(-0.3, 0.3)
        rr = spread * rng.uniform(0.6, 0.85)
        c2 = cc + Vector((math.cos(a) * rr, math.sin(a) * rr, rng.uniform(-0.5, 0.4)))
        clumps.append((c2, rng.uniform(1.2, 1.6)))
        limb(mb, top, c2 * 0.85 + top * 0.15, 0.13, 0.05, M["trunk"], seg=6)
    if flower:
        leaf_cards(mb, rng, clumps, 240, 1.5, L["card_y"], L["card_g"], L["inner_y"], cc.z)
        names = {"M_leafcard_yellow", "M_leafcard_green", "M_leaf_inner_yellow"}
    else:
        leaf_cards(mb, rng, clumps, 240, 1.5, L["card_g"], L["card_d"], L["inner"], cc.z)
        names = {"M_leafcard_green", "M_leafcard_dark", "M_leaf_inner"}
    ob = mb.finish(coll)
    C.soft_normals(ob, names, cc)
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    C.make_collider(ob, name + "_collider", coll, dims=(0.7, 0.7, H))
    return ob


def bush_cards(coll, M, L, loc, seed=5, name="bush_pink_a", pink=True):
    rng = random.Random(seed)
    mb = C.MB(name + "_visual", tex_m=1.0)
    clumps = [(Vector((0, 0, 0.55)), 0.6), (Vector((0.55, 0.2, 0.45)), 0.5), (Vector((-0.5, 0.3, 0.45)), 0.5),
              (Vector((0.1, -0.45, 0.42)), 0.45)]
    top, low = (L["card_p"], L["card_g"]) if pink else (L["card_g"], L["card_d"])
    leaf_cards(mb, rng, clumps, 46, 0.7, top, low, L["inner"], 0.35)
    ob = mb.finish(coll)
    C.soft_normals(ob, {top.name, low.name, "M_leaf_inner"}, (0, 0, 0.2), zscale=1.0)
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    C.make_collider(ob, name + "_collider", coll)
    return ob


def tree_round(coll, M, name, loc, flower=False, seed=1, H=6.5):
    rng = random.Random(seed)
    mb = C.MB(name + "_visual", tex_m=1.5)
    top = Vector((0.15, 0.05, H * 0.36))
    limb(mb, (0, 0, 0), top, 0.26, 0.17, M["trunk"], seg=8)
    mb.cyl(0.36, 0, 0.25, M["trunk"], seg=8, r_top=0.26, top=False)       # akar melebar
    cc = Vector((0.1, 0.0, H * 0.66))
    for k in range(5):
        a = k * 2 * math.pi / 5 + rng.uniform(-0.4, 0.4)
        tip = cc + Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, rng.uniform(-0.6, 0.2)))
        limb(mb, top, tip, 0.13, 0.05, M["trunk"], seg=6)
    if flower:
        seq = [M["leaf_dk"], M["yellow"], M["yellow"], M["yellow_dk"], M["yellow"]]
    else:
        seq = [M["leaf_dk"], M["leaf"], M["leaf_lt"], M["leaf"], M["leaf_dk"]]
    canopy(mb, rng, cc, 2.7, 30, (0.6, 0.95), seq, jitter=0.12, squash=0.75)
    return finish(mb, coll, name, loc, dims=(0.7, 0.7, H))


def frond(mb, base, ang, L, m, droop=1.7, rise=0.9, width=0.55, seg=8, tilt=0.0):
    d = Vector((math.cos(ang), math.sin(ang), 0))
    side = Vector((-d.y, d.x, 0))
    pts, ws = [], []
    for i in range(seg + 1):
        s = i / seg
        p = Vector(base) + d * L * s + Vector((0, 0, L * (rise * s - droop * s * s) * 0.5))
        pts.append(p)
        ws.append(width * (math.sin(math.pi * min(1.0, s * 1.05 + 0.05)) ** 0.7))
    for sgn in (1, -1):
        for i in range(seg):
            a, b = pts[i], pts[i + 1]
            ea = a + side * ws[i] * sgn + Vector((0, 0, -ws[i] * 0.35 - tilt))
            eb = b + side * ws[i + 1] * sgn + Vector((0, 0, -ws[i + 1] * 0.35 - tilt))
            q = [a, b, eb, ea] if sgn > 0 else [a, ea, eb, b]
            f = mb.face([tuple(v) for v in q], m)
            f.smooth = True


def frond_pinnate(mb, base, ang, L, m, droop=1.8, rise=0.9, leaflet=0.65, seg=12):
    """Pelepah kelapa: tulang daun + anak daun segitiga sempit di kedua sisi."""
    d = Vector((math.cos(ang), math.sin(ang), 0))
    side = Vector((-d.y, d.x, 0))
    pts = [Vector(base) + d * L * (i / seg) + Vector((0, 0, L * (rise * (i / seg) - droop * (i / seg) ** 2) * 0.5))
           for i in range(seg + 1)]
    for i in range(seg):
        a, b = pts[i], pts[i + 1]
        mb.face([tuple(a), tuple(b), tuple(b + Vector((0, 0, 0.03))), tuple(a + Vector((0, 0, 0.03)))], m)
        s = (i + 0.5) / seg
        ln = leaflet * (math.sin(math.pi * min(1.0, s * 1.1 + 0.1)) ** 0.6)
        fwd = (b - a).normalized()
        for sgn in (1, -1):
            tip = a + side * sgn * ln + fwd * ln * 0.55 + Vector((0, 0, -ln * 0.55))
            q = [tuple(a), tuple(b), tuple(tip)] if sgn < 0 else [tuple(b), tuple(a), tuple(tip)]
            f = mb.face(q, m)
            f.smooth = True


def palm(coll, M, loc, seed=3, H=8.0):
    rng = random.Random(seed)
    mb = C.MB("palm_coconut_a_visual", tex_m=1.0)
    n = 12
    bend = 1.3
    pts = [Vector((bend * (i / n) ** 2, 0.2 * (i / n) ** 2, H * i / n)) for i in range(n + 1)]
    for i in range(n):
        r0 = 0.2 - 0.07 * i / n
        r1 = 0.2 - 0.07 * (i + 1) / n
        limb(mb, pts[i], pts[i + 1], r0, r1, M["palm_trunk"] if i % 2 == 0 else M["palm_ring"], seg=8)
    top = pts[-1]
    mb.blob(tuple(top + Vector((0, 0, 0.1))), 0.28, M["palm_ring"], subdiv=1, jitter=0.1, seed=seed)
    for k in range(13):
        a = 2 * math.pi * k / 13 + rng.uniform(-0.15, 0.15)
        dry = (k % 7 == 6)
        frond_pinnate(mb, top, a, rng.uniform(3.0, 3.7), M["frond_dry"] if dry else M["frond"],
                      droop=2.6 if dry else rng.uniform(1.4, 2.1), rise=1.0 if k % 2 else 0.7)
    for k in range(5):
        a = 2 * math.pi * k / 5
        mb.blob(tuple(top + Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, -0.3))), 0.13, M["coconut"], subdiv=1, jitter=0.0, seed=k)
    return finish(mb, coll, "palm_coconut_a", loc, dims=(0.6, 0.6, H))


def banana(coll, M, loc, seed=4):
    rng = random.Random(seed)
    mb = C.MB("banana_a_visual", tex_m=1.0)
    limb(mb, (0, 0, 0), (0.05, 0.0, 2.1), 0.16, 0.11, M["banana_stem"], seg=8)
    limb(mb, (0.45, 0.3, 0), (0.48, 0.32, 1.1), 0.09, 0.07, M["banana_stem"], seg=6)   # anakan
    top = Vector((0.05, 0, 2.1))
    for k in range(7):
        a = 2 * math.pi * k / 7 + rng.uniform(-0.2, 0.2)
        dry = (k == 3)
        frond(mb, top, a, rng.uniform(1.9, 2.4), M["frond_dry"] if dry else M["banana_leaf"],
              droop=2.6 if dry else rng.uniform(1.2, 1.7), rise=1.3, width=0.42, seg=7)
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.4
        frond(mb, Vector((0.48, 0.32, 1.1)), a, 0.9, M["banana_leaf"], droop=1.0, rise=1.4, width=0.22, seg=5)
    return finish(mb, coll, "banana_a", loc, dims=(0.6, 0.6, 3.0))


def bush_pink(coll, M, loc, seed=5):
    rng = random.Random(seed)
    mb = C.MB("bush_pink_a_visual", tex_m=1.0)
    centers = [(0, 0, 0.6, 0.45), (0.55, 0.2, 0.45, 0.4), (-0.5, 0.3, 0.45, 0.4), (0.1, -0.45, 0.4, 0.38),
               (-0.3, -0.25, 0.75, 0.35), (0.35, -0.1, 0.8, 0.33), (0.0, 0.45, 0.7, 0.35), (-0.65, -0.15, 0.35, 0.3)]
    for i, (x, y, z, r) in enumerate(centers):
        mb.blob((x, y, z), r, (M["leaf"], M["leaf_dk"], M["leaf_lt"])[i % 3], subdiv=2, jitter=0.12, squash=0.85, seed=seed + i)
    for k in range(48):
        x, y, z, r = centers[k % len(centers)]
        a = rng.uniform(0, 2 * math.pi)
        e = rng.uniform(0.2, 1.3)
        p = (x + math.cos(a) * math.cos(e) * r * 0.95, y + math.sin(a) * math.cos(e) * r * 0.95, z + math.sin(e) * r * 0.82)
        mb.blob(p, rng.uniform(0.06, 0.09), M["pink"], subdiv=1, jitter=0.15, seed=k)
    return finish(mb, coll, "bush_pink_a", loc)


def street_lamp(coll, M, loc):
    mb = C.MB("street_lamp_a_visual", tex_m=2.0)
    mb.box(-0.18, -0.18, 0, 0.18, 0.18, 0.35, M["concrete"])
    mb.cyl(0.08, 0.35, 6.4, M["metal"], seg=8, r_top=0.055)
    pts = [Vector((0.0, 0, 6.2)), Vector((0.3, 0, 6.55)), Vector((0.8, 0, 6.7)), Vector((1.35, 0, 6.68))]
    for a, b in zip(pts, pts[1:]):
        limb(mb, a, b, 0.045, 0.04, M["metal"], seg=6)
    mb.box(1.2, -0.13, 6.52, 1.75, 0.13, 6.7, M["metal"], bottom=False)
    mb.box(1.25, -0.1, 6.48, 1.7, 0.1, 6.52, M["lamp"], bottom=True, top=False)
    return finish(mb, coll, "street_lamp_a", loc, dims=(0.4, 0.4, 6.7))


def tex_stripes(name, c1, c2, n=8, size=256):
    a = np.zeros((size, size, 3), np.float32)
    w = size // n
    for i in range(n):
        a[:, i * w:(i + 1) * w] = C.hex_srgb(c1 if i % 2 == 0 else c2)
    return C.image_from_array(name, a)


def warung(coll, M, loc):
    """Warung kecil 3.4 x 2.6 m: dinding papan, etalase, rak barang warna-warni, terpal belang, atap seng."""
    mb = C.MB("warung_a_visual", tex_m=2.0)
    wood = C.material("M_warung_wood", "#8a5a34", 0.8, image=C.tex_noise("T_warung_wood", "#87583a", amount=0.12, seed=61, blur=1, streaks=0.3))
    zinc = C.material("M_zinc_roof", "#9aa0a3", 0.45, 0.6, image=tex_rows_v("T_zinc", "#9ea4a7", "#7d8386"))
    awn = C.material("M_awning", "#2f7d57", 0.7, image=tex_stripes("T_awning", "#2f7d57", "#efeee6"))
    cols = ["#d8442f", "#f0c43a", "#2f6fb5", "#3f9d4b", "#e47b2a", "#f2f0e8"]
    goods = [C.material("M_goods_%d" % i, c, 0.5) for i, c in enumerate(cols)]
    w, d, h = 3.4, 2.6, 2.4
    mb.box(-w / 2, -d / 2, 0, w / 2, d / 2, 0.15, M["concrete"])
    mb.box(-w / 2, d / 2 - 0.1, 0.15, w / 2, d / 2, h, wood)                 # dinding belakang
    for sx in (-1, 1):
        mb.box(sx * w / 2 - 0.05, -d / 2, 0.15, sx * w / 2 + 0.05, d / 2, h, wood)
    mb.box(-w / 2, -d / 2, 0.15, w / 2, -d / 2 + 0.45, 1.0, wood)           # meja etalase
    mb.box(-w / 2 + 0.1, -d / 2 + 0.05, 1.0, w / 2 - 0.1, -d / 2 + 0.4, 1.35, M["glass"], top=True)
    rng = random.Random(3)
    for shelf_z in (1.1, 1.55, 2.0):
        mb.box(-w / 2 + 0.1, d / 2 - 0.45, shelf_z - 0.04, w / 2 - 0.1, d / 2 - 0.1, shelf_z, wood)
        x = -w / 2 + 0.15
        while x < w / 2 - 0.3:
            bw = rng.uniform(0.12, 0.28)
            mb.box(x, d / 2 - 0.4, shelf_z, x + bw, d / 2 - 0.15, shelf_z + rng.uniform(0.15, 0.32), rng.choice(goods))
            x += bw + 0.03
    # renceng (barang gantung) di depan
    for i in range(7):
        x = -w / 2 + 0.3 + i * 0.45
        mb.box(x, -d / 2 + 0.02, 1.7, x + 0.12, -d / 2 + 0.06, 2.25, rng.choice(goods))
    # atap seng miring + terpal
    mb.face([(-w / 2 - 0.2, -d / 2 - 0.2, h + 0.15), (w / 2 + 0.2, -d / 2 - 0.2, h + 0.15), (w / 2 + 0.2, d / 2 + 0.2, h + 0.5), (-w / 2 - 0.2, d / 2 + 0.2, h + 0.5)], zinc)
    mb.face([(-w / 2 - 0.2, d / 2 + 0.2, h + 0.5), (w / 2 + 0.2, d / 2 + 0.2, h + 0.5), (w / 2 + 0.2, -d / 2 - 0.2, h + 0.15), (-w / 2 - 0.2, -d / 2 - 0.2, h + 0.15)], zinc)
    mb.face([(-w / 2 - 0.1, -d / 2 - 1.3, h - 0.25), (w / 2 + 0.1, -d / 2 - 1.3, h - 0.25), (w / 2 + 0.1, -d / 2 - 0.15, h + 0.12), (-w / 2 - 0.1, -d / 2 - 0.15, h + 0.12)], awn)
    mb.face([(-w / 2 - 0.1, -d / 2 - 0.15, h + 0.12), (w / 2 + 0.1, -d / 2 - 0.15, h + 0.12), (w / 2 + 0.1, -d / 2 - 1.3, h - 0.25), (-w / 2 - 0.1, -d / 2 - 1.3, h - 0.25)], awn)
    for sx in (-1, 1):
        limb(mb, (sx * (w / 2 + 0.05), -d / 2 - 1.25, 0), (sx * (w / 2 + 0.05), -d / 2 - 1.25, h - 0.25), 0.03, 0.03, M["metal"], seg=6)
    mb.box(-1.2, -d / 2 - 1.0, 0, 1.2, -d / 2 - 0.7, 0.45, wood)                # bangku
    return finish(mb, coll, "warung_a", loc)


def tex_rows_v(name, a_hex, b_hex, size=256, n=16):
    a = np.zeros((size, size, 3), np.float32)
    w = size // n
    for i in range(size):
        t = 0.5 + 0.5 * math.sin(i / w * math.pi * 2)
        a[:, i] = C.hex_srgb(a_hex) * (0.85 + 0.15 * t)
    return C.image_from_array(name, a)


def jemuran(coll, M, loc, seed=8):
    rng = random.Random(seed)
    mb = C.MB("jemuran_a_visual", tex_m=1.0)
    cols = ["#e9e6dd", "#c94a3c", "#3b6ea8", "#e2b23c", "#7aa65a", "#d98ab0", "#4a4a4f"]
    cl = [C.material("M_cloth_%d" % i, c, 0.85) for i, c in enumerate(cols)]
    L = 3.2
    for x in (-L / 2, L / 2):
        limb(mb, (x, 0, 0), (x, 0, 1.9), 0.035, 0.03, M["metal"], seg=6)
        mb.box(x - 0.25, -0.02, 1.82, x + 0.25, 0.02, 1.86, M["metal"])
    for y in (-0.22, 0.22):
        limb(mb, (-L / 2, y, 1.84), (L / 2, y, 1.84), 0.008, 0.008, M["cable"], seg=4, smooth=False)
    x = -L / 2 + 0.15
    while x < L / 2 - 0.4:
        cw = rng.uniform(0.35, 0.6)
        ch = rng.uniform(0.45, 0.85)
        y = rng.choice((-0.22, 0.22))
        m = rng.choice(cl)
        mb.face([(x, y, 1.84 - ch), (x + cw, y, 1.84 - ch), (x + cw, y, 1.84), (x, y, 1.84)], m)
        mb.face([(x, y + 0.002, 1.84), (x + cw, y + 0.002, 1.84), (x + cw, y + 0.002, 1.84 - ch), (x, y + 0.002, 1.84 - ch)], m)
        x += cw + rng.uniform(0.05, 0.15)
    return finish(mb, coll, "jemuran_a", loc, dims=(3.4, 0.6, 1.9))


def perahu(coll, M, loc):
    """Perahu kayu kecil 4.6 x 1.3 m, lambung loft, cat biru-putih dengan lis merah."""
    mb = C.MB("perahu_a_visual", tex_m=2.0)
    blue = C.material("M_boat_blue", "#2f63a3", 0.5)
    white = C.material("M_boat_white", "#ecebe4", 0.6)
    red = C.material("M_boat_red", "#b7352b", 0.5)
    inner = C.material("M_boat_inner", "#8a6a45", 0.8)
    xs = [-2.3 + 4.6 * i / 10 for i in range(11)]
    def prof(x):
        t = x / 2.3
        hw = 0.65 * max(0.02, (1 - t ** 2)) ** 0.6
        zt = 0.75 + 0.25 * t ** 2
        return [(-hw, zt), (-hw * 0.85, 0.35), (-hw * 0.35, 0.05), (0, 0.0), (hw * 0.35, 0.05), (hw * 0.85, 0.35), (hw, zt)]
    rings = [[Vector((x, y, z)) for (y, z) in prof(x)] for x in xs]
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for j in range(len(A) - 1):
            m = white if j in (0, 5) else blue
            f = mb.face([tuple(A[j]), tuple(B[j]), tuple(B[j + 1]), tuple(A[j + 1])], m)
            f.smooth = True
            f2 = mb.face([tuple(A[j + 1] * 0.98 + Vector((0, 0, 0.02))), tuple(B[j + 1] * 0.98 + Vector((0, 0, 0.02))),
                          tuple(B[j] * 0.98 + Vector((0, 0, 0.02))), tuple(A[j] * 0.98 + Vector((0, 0, 0.02)))], inner)
        for s in (0, -1):
            limb(mb, A[s], B[s], 0.045, 0.045, red, seg=6)
    for x in (-0.9, 0.3, 1.3):
        hw = 0.65 * (1 - (x / 2.3) ** 2) ** 0.6
        mb.box(x - 0.12, -hw * 0.95, 0.55, x + 0.12, hw * 0.95, 0.6, inner)
    ob = mb.finish(coll)
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    C.make_collider(ob, "perahu_a_collider", coll, dims=(4.6, 1.3, 1.0))
    return ob


def klinik(coll, loc):
    import build_rumah as BR
    importlib.reload(BR)
    MR = BR.mats()
    sign = C.material("M_sign_white", "#f4f2ec", 0.5)
    red = C.material("M_cross_red", "#c8322b", 0.5)
    txt = C.material("M_sign_text_dark", "#2a3b57", 0.5)
    post = C.material("M_sign_post", "#8d9396", 0.5, metal=0.5)

    def extra(mb, w, d, zt, door_u):
        # Papan nama berkaki dua di halaman depan, di kanan teras. Papan di dinding tertutup
        # teritis 0.9 m dari sudut CAM_ISO (kasus yang sama dengan kantor ISP L1 di repo).
        F = BR.facade_M("front", w, d)          # u sepanjang fasad depan, -y = keluar dari dinding
        su, sy = door_u + 4.5, -2.4             # tengah papan (u), jarak dari dinding (m)
        bw, z0, z1 = 1.4, 1.15, 1.9             # setengah lebar papan, bawah/atas papan
        for pu in (su - bw + 0.15, su + bw - 0.15):
            mb.box(pu - 0.04, sy - 0.04, 0, pu + 0.04, sy + 0.04, z1 + 0.05, post, F)
        mb.box(su - bw, sy - 0.03, z0, su + bw, sy + 0.03, z1, sign, F, sides="-y+y+x-x")
        mb.box(su - bw, sy - 0.035, z0, su + bw, sy - 0.03, z0 + 0.06, red, F, sides="-y")   # lis merah bawah
        # salib merah di kiri papan
        cu, cz = su - bw + 0.42, (z0 + z1) / 2 + 0.02
        mb.box(cu - 0.08, sy - 0.05, cz - 0.26, cu + 0.08, sy - 0.03, cz + 0.26, red, F, sides="-y+x-x")
        mb.box(cu - 0.26, sy - 0.05, cz - 0.08, cu + 0.26, sy - 0.03, cz + 0.08, red, F, sides="-y")
        tm = C.text_mesh("KLINIK", size=0.4, extrude=0.015)
        T = F @ Matrix.Translation((su + 0.3, sy - 0.035, (z0 + z1) / 2 + 0.02)) @ Matrix.Rotation(math.radians(90), 4, "X")
        mb.add_mesh(tm, txt, T)
        bpy.data.meshes.remove(tm)
    import bpy
    ob, col = BR.build_house("klinik_a", coll, MR, w=10.0, d=8.0, roof="t", wall="wall2", porch=True, loc=loc, extra=extra)
    col.name = "klinik_a_collider"
    return ob


def build():
    sc = C.get_scene("SC_properti")
    coll = C.get_collection("properti", sc)
    C.clear_collection(coll)
    M = mats()
    L = leaf_mats()
    objs = {
        "odp_pole_a": odp_pole(coll, M, (0, 0, 0)),
        "office_nusantara_net": office(coll, M, (14, 0, 0)),
        "tree_shade_a": tree_cards(coll, M, L, "tree_shade_a", (30, 0, 0), flower=False, seed=11, H=6.8),
        "tree_yellow_a": tree_cards(coll, M, L, "tree_yellow_a", (40, 0, 0), flower=True, seed=12, H=6.2),
        "tree_shade_b": tree_cards(coll, M, L, "tree_shade_b", (90, 0, 0), flower=False, seed=21, H=7.5, spread=3.0),
        "palm_coconut_a": palm(coll, M, (50, 0, 0)),
        "banana_a": banana(coll, M, (58, 0, 0)),
        "bush_pink_a": bush_cards(coll, M, L, (64, 0, 0)),
        "bush_green_a": bush_cards(coll, M, L, (80, 0, 0), seed=9, name="bush_green_a", pink=False),
        "street_lamp_a": street_lamp(coll, M, (70, 0, 0)),
        "warung_a": warung(coll, M, (100, 0, 0)),
        "jemuran_a": jemuran(coll, M, (106, 0, 0)),
        "perahu_a": perahu(coll, M, (112, 0, 0)),
        "klinik_a": klinik(coll, (126, 0, 0)),
    }
    cam = C.render_rig(sc)
    for n, ob in objs.items():
        C.render_objects(sc, cam, [ob], os.path.join(C.RENDERS, n + ".png"))
    blend = C.save_group(sc, "properti.blend")
    for n, ob in objs.items():
        print(n, "tris", C.tris(ob), "dims", tuple(round(v, 2) for v in ob.dimensions))
    print("saved", blend)


if __name__ == "__main__":
    build()
