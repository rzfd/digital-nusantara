"""Builder baru untuk katalog P0 yang belum ada di folder desain: jalan modular, trotoar/gang,
pagar/tembok, lampu PJU surya, vegetasi kecil, perangkat jaringan, tiang, ODC, rack, gulungan kabel, toolbox.
Semua fungsi: fn(coll) -> dict(visual=ob, collider=ob|None, sockets={...}, meta={...}).
Grid jalan: 1 tile = 8 x 8 m (aspal 5 m + trotoar 1.5 m kiri-kanan), marka putus 2 m / jeda 2 m."""
import math, random
import bpy
from mathutils import Vector, Matrix
import common as C
import texreal as TR

TILE = 8.0
RW = 2.5           # setengah lebar aspal
SW = 1.5           # lebar trotoar
CURB_H = 0.15
AZ = 0.03          # tinggi permukaan aspal

_M = {}


def mats():
    if _M:
        return _M
    M = _M
    M["asphalt"] = TR.pbr("M_asphalt", TR.asphalt(1024, seed=47, clean=True), normal=0.3, relief=3)
    M["walk"] = TR.pbr("M_sidewalk_concrete", TR.concrete("#b3ada3", seed=21, stain=0.03, speck=0.04), normal=0.25, relief=3)
    M["curb"] = C.material("M_curb", "#c9c4ba", 0.85)
    M["joint"] = C.material("M_paving_joint", "#8f8a82", 0.9)
    M["mark"] = C.material("M_road_mark", "#eeece4", 0.6)
    M["gutter"] = C.material("M_gutter", "#77736c", 0.95)
    M["plaster"] = TR.pbr("M_wall_fence", TR.plaster("#e9e1cf", seed=71), normal=0.1, relief=3)
    M["brick"] = C.material("M_brick_pillar", "#a85b3b", 0.9)
    M["coping"] = C.material("M_wall_coping", "#d7d0c2", 0.85)
    M["iron_w"] = C.material("M_iron_white", "#ece8de", 0.45, 0.3)
    M["bamboo"] = C.material("M_bamboo", "#b59a5a", 0.7)
    M["bamboo_dk"] = C.material("M_bamboo_node", "#8a7340", 0.75)
    M["metal"] = C.material("M_metal_gray", "#8d9296", 0.45, 0.6)
    M["galv"] = C.material("M_galvanized", "#b2b7ba", 0.4, 0.7)
    M["concrete"] = C.material("M_concrete", "#a9a59d", 0.9, image=C.tex_noise("T_concrete", "#a7a39b", amount=0.07, seed=21, blur=1))
    M["dark"] = C.material("M_dark_plastic", "#1f2124", 0.6)
    M["cable"] = C.material("M_cable_black", "#141414", 0.5)
    M["solar"] = C.material("M_solar_cell", "#1d2a44", 0.2, 0.3)
    M["led"] = C.material("M_led_glow", "#fff6e0", 0.3, emission=("#fff1d0", 2.0))
    M["grass"] = C.material("M_grass_blade", "#5f8a2e", 0.8)
    M["grass_dk"] = C.material("M_grass_blade_dark", "#47702a", 0.8)
    M["grass_dry"] = C.material("M_grass_blade_dry", "#9a9a4c", 0.85)
    M["pot"] = C.material("M_pot_terracotta", "#a8583a", 0.85)
    M["soil"] = C.material("M_soil", "#4a3a2a", 0.95)
    # perangkat jaringan
    M["dev_w"] = C.material("M_device_white", "#ecebe6", 0.45)
    M["dev_g"] = C.material("M_device_gray", "#5d6268", 0.45, 0.4)
    M["dev_k"] = C.material("M_device_black", "#25272a", 0.5, 0.2)
    M["port"] = C.material("M_port_dark", "#0e0f10", 0.6)
    M["led_g"] = C.material("M_led_green", "#4fdc6a", 0.3, emission=("#4fdc6a", 1.2))
    M["led_b"] = C.material("M_led_blue", "#4aa3ff", 0.3, emission=("#4aa3ff", 1.0))
    M["sfp"] = C.material("M_sfp_blue", "#3b6fb0", 0.4, 0.5)
    M["fiber_y"] = C.material("M_fiber_patch_yellow", "#e8c43a", 0.5)
    M["fiber_b"] = C.material("M_fiber_patch_blue", "#3a7fd0", 0.5)
    M["rack"] = C.material("M_rack_black", "#202326", 0.5, 0.5)
    M["glass_t"] = C.material("M_glass_tint", "#2c3a44", 0.1, 0.2)
    M["odc"] = C.material("M_odc_cabinet", "#b9bdb8", 0.5, 0.2)
    M["label"] = C.material("M_label_blue", "#2c4a74", 0.5)
    M["warn"] = C.material("M_warning_yellow", "#e2b52e", 0.6)
    M["wood_sp"] = TR.pbr("M_spool_wood", TR.wood("#9a7046", seed=81, planks=6), normal=0.4, relief=4)
    M["tool_r"] = C.material("M_toolbox_red", "#b8352b", 0.4, 0.3)
    M["tool_k"] = C.material("M_toolbox_black", "#232323", 0.6)
    M["steel"] = C.material("M_steel", "#c3c7ca", 0.3, 0.9)
    return M


def limb(mb, a, b, r0, r1, m, seg=6, smooth=False):
    a, b = Vector(a), Vector(b)
    v = b - a
    Mx = Matrix.Translation(a) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mb.cyl(r0, 0, v.length, m, seg=seg, M=Mx, r_top=r1, top=True, smooth=smooth)


def fin(mb, coll, name, dims=None, pad=0.0, origin=True, sharp=None):
    ob = mb.finish(coll, sharp_angle=sharp) if sharp else mb.finish(coll)
    if origin:
        C.set_origin_bottom_center(ob)
    ob.location = (0, 0, 0)
    col = C.make_collider(ob, name + "_collider", coll, dims=dims, pad=pad)
    return ob, col


# ================================================================ JALAN MODULAR (ENV-008)
def _quad(mb, x0, y0, x1, y1, z, m):
    mb.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m)


def _walk_block(mb, M, x0, y0, x1, y1, curb_sides):
    """Blok trotoar setinggi kerb; curb_sides = sisi yang menghadap aspal (diberi kerb terang)."""
    mb.box(x0, y0, 0, x1, y1, CURB_H, M["walk"], sides="")
    for s in ("-y", "+x", "+y", "-x"):
        mb.box(x0, y0, 0, x1, y1, CURB_H, M["curb"] if s in curb_sides else M["walk"], sides=s, top=False)
    # nat paving tiap 1 m (garis tipis) sepanjang sumbu terpanjang
    if (x1 - x0) >= (y1 - y0):
        t = math.floor(x0) + 1
        while t < x1 - 0.05:
            _quad(mb, t - 0.015, y0, t + 0.015, y1, CURB_H + 0.002, M["joint"])
            t += 1.0
    else:
        t = math.floor(y0) + 1
        while t < y1 - 0.05:
            _quad(mb, x0, t - 0.015, x1, t + 0.015, CURB_H + 0.002, M["joint"])
            t += 1.0


def _dashes(mb, M, axis, a0, a1):
    t = a0 + 1.0
    while t + 2.0 <= a1 - 1.0 + 1e-6:
        if axis == "x":
            _quad(mb, t, -0.07, t + 2.0, 0.07, AZ + 0.003, M["mark"])
        else:
            _quad(mb, -0.07, t, 0.07, t + 2.0, AZ + 0.003, M["mark"])
        t += 4.0


def _stopline(mb, M, axis, at, side):
    """Garis henti putih melintang di lajur kiri (lalu lintas kiri)."""
    if axis == "y":
        x0, x1 = (-RW + 0.1, -0.15) if side < 0 else (0.15, RW - 0.1)
        _quad(mb, x0, at - 0.2, x1, at + 0.2, AZ + 0.003, M["mark"])
    else:
        y0, y1 = (0.15, RW - 0.1) if side < 0 else (-RW + 0.1, -0.15)
        _quad(mb, at - 0.2, y0, at + 0.2, y1, AZ + 0.003, M["mark"])


def road(coll, kind):
    M = mats()
    h = TILE / 2
    mb = C.MB("road_" + kind, tex_m=8.0)
    mb.box(-h, -h, -0.05, h, h, AZ, M["asphalt"], sides="") if kind != "corner" else None
    if kind == "straight":
        _walk_block(mb, M, -h, RW, h, h, "-y")
        _walk_block(mb, M, -h, -h, h, -RW, "+y")
        _dashes(mb, M, "x", -h, h)
    elif kind == "t":
        _walk_block(mb, M, -h, RW, h, h, "-y")
        _walk_block(mb, M, -h, -h, -RW, -RW, "+y+x")
        _walk_block(mb, M, RW, -h, h, -RW, "+y-x")
        _dashes(mb, M, "x", -h, -RW - 0.5)
        _dashes(mb, M, "x", RW + 0.5, h)
        _stopline(mb, M, "y", -RW - 0.4, -1)
    elif kind == "cross":
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, x1 = sorted((sx * RW, sx * h))
                y0, y1 = sorted((sy * RW, sy * h))
                cs = ("-y" if sy > 0 else "+y") + ("-x" if sx > 0 else "+x")
                _walk_block(mb, M, x0, y0, x1, y1, cs)
        _stopline(mb, M, "y", -RW - 0.4, -1)
        _stopline(mb, M, "y", RW + 0.4, 1)
        _stopline(mb, M, "x", -RW - 0.4, 1)
        _stopline(mb, M, "x", RW + 0.4, -1)
    elif kind == "corner":
        # belokan 90 deg: masuk dari sisi -Y, keluar ke sisi +X; poros busur di sudut (+h, -h)
        cx, cy = h, -h
        n = 12
        r_in, r_out = h - RW, h + RW                     # 1.5 .. 6.5
        def P(r, a, z):
            return (cx + r * math.cos(a), cy + r * math.sin(a), z)
        def edge(a):                                      # sinar dari poros ke batas tile (x=-h atau y=+h)
            ca, sa = math.cos(a), math.sin(a)
            tx = (-h - cx) / ca if ca < -1e-6 else 1e9
            ty = (h - cy) / sa if sa > 1e-6 else 1e9
            t = min(tx, ty)
            return (cx + t * ca, cy + t * sa)
        angs = [math.pi / 2 + (math.pi / 2) * i / n for i in range(n + 1)]
        corner_a = math.atan2(h - cy, -h - cx)            # sudut ke pojok (-h, +h)
        UP = (0, 0, 1)
        for k, (a0, a1) in enumerate(zip(angs, angs[1:])):
            am = (a0 + a1) / 2
            rad = (math.cos(am), math.sin(am), 0)
            mb.face_dir([P(r_in, a0, AZ), P(r_in, a1, AZ), P(r_out, a1, AZ), P(r_out, a0, AZ)], M["asphalt"], UP)
            mb.face_dir([(cx, cy, CURB_H), P(r_in, a1, CURB_H), P(r_in, a0, CURB_H)], M["walk"], UP)
            mb.face_dir([P(r_in, a0, 0), P(r_in, a1, 0), P(r_in, a1, CURB_H), P(r_in, a0, CURB_H)], M["curb"], rad)
            e0, e1 = edge(a0), edge(a1)
            if a0 < corner_a < a1:
                mb.face_dir([P(r_out, a0, CURB_H), P(r_out, a1, CURB_H), (e1[0], e1[1], CURB_H), (-h, h, CURB_H), (e0[0], e0[1], CURB_H)], M["walk"], UP)
            else:
                mb.face_dir([P(r_out, a0, CURB_H), P(r_out, a1, CURB_H), (e1[0], e1[1], CURB_H), (e0[0], e0[1], CURB_H)], M["walk"], UP)
            mb.face_dir([P(r_out, a1, 0), P(r_out, a0, 0), P(r_out, a0, CURB_H), P(r_out, a1, CURB_H)], M["curb"], tuple(-v for v in rad))
            if k % 3 == 1:
                mb.face_dir([P(h - 0.07, a0, AZ + 0.003), P(h - 0.07, a1, AZ + 0.003), P(h + 0.07, a1, AZ + 0.003), P(h + 0.07, a0, AZ + 0.003)], M["mark"], UP)
        # potongan aspal lurus kosong tidak ada: busur menyentuh tepi tile tepat di tengah sisi -Y dan +X
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    col = C.make_collider(ob, "road_collider", coll, dims=(TILE, TILE, 0.2))
    sockets = {"edge_w": (-h, 0, 0), "edge_e": (h, 0, 0)} if kind == "straight" else \
              {"edge_w": (-h, 0, 0), "edge_e": (h, 0, 0), "edge_s": (0, -h, 0)} if kind == "t" else \
              {"edge_w": (-h, 0, 0), "edge_e": (h, 0, 0), "edge_s": (0, -h, 0), "edge_n": (0, h, 0)} if kind == "cross" else \
              {"edge_s": (0, -h, 0), "edge_e": (h, 0, 0)}
    return dict(visual=ob, collider=col, sockets=sockets, origin=False, meta={
        "tile_m": [TILE, TILE], "road_width_m": 2 * RW, "sidewalk_width_m": SW, "curb_height_m": CURB_H,
        "traffic": "lalu lintas kiri (Indonesia); garis henti di lajur kiri", "snap": "grid 8 m; socket edge_* = titik tengah tepi yang tersambung"})


# ================================================================ TROTOAR & GANG (ENV-009)
def sidewalk(coll, kind):
    M = mats()
    mb = C.MB("sidewalk_" + kind, tex_m=4.0)
    if kind == "straight":                      # 4 m x 1.5 m, kerb di sisi -Y (menghadap jalan)
        _walk_block(mb, M, -2.0, -SW / 2, 2.0, SW / 2, "-y")
        sockets = {"edge_w": (-2.0, 0, CURB_H), "edge_e": (2.0, 0, CURB_H)}
    elif kind == "corner":                      # siku L, lengan 4 m, lebar 1.5 m (pojok luar di -X,+Y)
        _walk_block(mb, M, -2.0, 0.5, 2.0, 2.0, "-y")
        _walk_block(mb, M, -2.0, -2.0, -0.5, 0.5, "+x")
        sockets = {"edge_e": (2.0, 1.25, CURB_H), "edge_s": (-1.25, -2.0, CURB_H)}
    else:                                       # gang beton 2 m + saluran terbuka kiri-kanan, panjang 4 m
        L, w, g = 4.0, 1.0, 0.3
        mb.box(-L / 2, -w, 0, L / 2, w, 0.1, M["walk"], sides="")
        for i in range(5):
            x = -L / 2 + i * 1.0
            if 0 < i < 4:
                _quad(mb, x - 0.02, -w, x + 0.02, w, 0.102, M["joint"])
        for s in (-1, 1):
            y0 = s * w
            y1 = s * (w + g)
            ya, yb = sorted((y0, y1))
            _quad(mb, -L / 2, ya, L / 2, yb, -0.18, M["gutter"])                   # dasar saluran
            for yy, flip in ((y0, s > 0), (y1, s < 0)):                           # dinding saluran
                pts = [(-L / 2, yy, -0.18), (L / 2, yy, -0.18), (L / 2, yy, 0.1), (-L / 2, yy, 0.1)]
                mb.face(pts if flip else pts[::-1], M["gutter"])
            yo = s * (w + g)
            _quad(mb, -L / 2, min(yo, yo + s * 0.12), L / 2, max(yo, yo + s * 0.12), 0.1, M["curb"])   # bibir luar
        sockets = {"edge_w": (-L / 2, 0, 0.1), "edge_e": (L / 2, 0, 0.1)}
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    col = C.make_collider(ob, "sw_collider", coll)
    return dict(visual=ob, collider=col, sockets=sockets, origin=False)


# ================================================================ PAGAR & TEMBOK (ENV-014)
def fence(coll, kind):
    M = mats()
    mb = C.MB("fence_" + kind, tex_m=2.0)
    L = 2.0
    if kind == "besi":            # tembok rendah 0.5 m + jeruji besi putih, pilar bata di kedua ujung
        mb.box(-L / 2 + 0.3, -0.09, 0, L / 2 - 0.3, 0.09, 0.5, M["plaster"], sides="-y+y")   # berhenti di dalam pilar
        mb.box(-L / 2 + 0.3, -0.11, 0.5, L / 2 - 0.3, 0.11, 0.55, M["coping"], bottom=True, sides="-y+y")
        for x in (-L / 2 + 0.15, L / 2 - 0.15):
            mb.box(x - 0.15, -0.15, 0, x + 0.15, 0.15, 1.35, M["brick"])
            mb.box(x - 0.18, -0.18, 1.35, x + 0.18, 0.18, 1.42, M["coping"], bottom=True)
        x = -L / 2 + 0.42
        while x < L / 2 - 0.35:
            mb.box(x - 0.012, -0.012, 0.55, x + 0.012, 0.012, 1.22, M["iron_w"], top=True)
            x += 0.12
        for z in (0.62, 1.15):
            mb.box(-L / 2 + 0.3, -0.02, z, L / 2 - 0.3, 0.02, z + 0.04, M["iron_w"], bottom=True)
    elif kind == "tembok":        # tembok plester 2 m dengan lis atas & pilar
        mb.box(-L / 2 + 0.31, -0.1, 0, L / 2 - 0.31, 0.1, 1.9, M["plaster"], sides="-y+y")
        mb.box(-L / 2 + 0.31, -0.13, 1.9, L / 2 - 0.31, 0.13, 1.98, M["coping"], bottom=True, sides="-y+y")
        mb.box(-L / 2 + 0.31, -0.115, 0, L / 2 - 0.31, 0.115, 0.3, M["coping"], sides="-y+y")
        for x in (-L / 2 + 0.15, L / 2 - 0.15):
            mb.box(x - 0.16, -0.16, 0, x + 0.16, 0.16, 2.05, M["plaster"])
            mb.box(x - 0.19, -0.19, 2.05, x + 0.19, 0.19, 2.12, M["coping"], bottom=True)
    else:                         # pagar bambu: tiang tegak + 2 palang
        x = -L / 2 + 0.05
        i = 0
        while x <= L / 2 - 0.04:
            hgt = 1.05 + (0.06 if i % 2 else 0.0)
            mb.cyl(0.03, 0, hgt, M["bamboo"], seg=6, M=Matrix.Translation((x, 0, 0)), top=True, smooth=False)
            mb.cyl(0.034, 0.45, 0.48, M["bamboo_dk"], seg=6, M=Matrix.Translation((x, 0, 0)), top=False, smooth=False)
            x += 0.1
            i += 1
        for z in (0.35, 0.85):
            limb(mb, (-L / 2, -0.05, z), (L / 2, -0.05, z), 0.025, 0.025, M["bamboo_dk"], seg=6)
    ob, col = fin(mb, coll, "fence")
    return dict(visual=ob, collider=col, sockets={"end_w": (-L / 2, 0, 0), "end_e": (L / 2, 0, 0)},
                meta={"segment_length_m": L, "snap": "sambung ujung ke ujung (end_w -> end_e)"})


# ================================================================ LAMPU PJU SURYA (ENV-015 v02)
def solar_lamp(coll):
    M = mats()
    mb = C.MB("solar_lamp", tex_m=2.0)
    mb.box(-0.2, -0.2, 0, 0.2, 0.2, 0.3, M["concrete"])
    mb.cyl(0.075, 0.3, 6.0, M["galv"], seg=8, r_top=0.05, smooth=False)
    mb.box(-0.12, -0.08, 2.4, 0.12, 0.08, 2.9, M["dev_w"], bottom=True)                  # kotak baterai
    limb(mb, (0, 0, 5.7), (0.9, 0, 5.95), 0.035, 0.03, M["galv"])
    mb.box(0.75, -0.14, 5.88, 1.25, 0.14, 6.0, M["dev_g"], bottom=False)                  # kepala LED
    mb.box(0.78, -0.11, 5.86, 1.22, 0.11, 5.88, M["led"], bottom=True, top=False)
    # panel surya miring di puncak (menghadap utara/atas)
    Mp = Matrix.Translation((0, 0, 6.15)) @ Matrix.Rotation(math.radians(-20), 4, "X")
    mb.box(-0.45, -0.35, 0, 0.45, 0.35, 0.04, M["galv"], Mp, bottom=True)
    mb.box(-0.42, -0.32, 0.04, 0.42, 0.32, 0.045, M["solar"], Mp, sides="")
    limb(mb, (0, 0, 6.0), (0, 0, 6.15), 0.04, 0.04, M["galv"])
    ob, col = fin(mb, coll, "solar_lamp", dims=(0.4, 0.4, 6.2))
    return dict(visual=ob, collider=col, sockets={"light": (1.0, 0, 5.85)})


# ================================================================ VEGETASI KECIL (ENV-013)
def grass_tuft(coll, seed=3):
    M = mats()
    rng = random.Random(seed)
    mb = C.MB("grass_tuft", tex_m=1.0)
    for i in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(0, 0.35) ** 0.8
        bx, by = math.cos(a) * r, math.sin(a) * r
        lean = rng.uniform(0.05, 0.25)
        la = a + rng.uniform(-0.6, 0.6)
        hgt = rng.uniform(0.25, 0.55)
        w = rng.uniform(0.02, 0.035)
        t = Vector((-math.sin(la), math.cos(la), 0)) * w
        tip = (bx + math.cos(la) * lean, by + math.sin(la) * lean, hgt)
        m = rng.choice([M["grass"], M["grass"], M["grass_dk"], M["grass_dry"]])
        p0 = (bx - t.x, by - t.y, 0)
        p1 = (bx + t.x, by + t.y, 0)
        mb.face([p0, p1, tip], m)
        mb.face([p1, p0, tip], m)
    ob, col = fin(mb, coll, "grass")
    return dict(visual=ob, collider=None, meta={"note": "rumput dekoratif tanpa collider"})


def potted_plant(coll, LM, seed=7):
    import build_properti as BP
    M = mats()
    rng = random.Random(seed)
    mb = C.MB("potted_plant", tex_m=1.0)
    mb.cyl(0.22, 0, 0.42, M["pot"], seg=12, r_top=0.28, top=False, smooth=True)
    mb.cyl(0.3, 0.42, 0.48, M["pot"], seg=12, r_top=0.3, top=False, smooth=True)
    mb.cyl(0.27, 0.40, 0.44, M["soil"], seg=12, top=True, smooth=False)
    clumps = [(Vector((0, 0, 0.8)), 0.32), (Vector((0.15, 0.08, 0.68)), 0.22), (Vector((-0.12, -0.1, 0.7)), 0.22)]
    BP.leaf_cards(mb, rng, clumps, 26, 0.38, LM["card_p"], LM["card_g"], LM["inner"], 0.7)
    ob, col = fin(mb, coll, "pot", dims=(0.6, 0.6, 1.1))
    C.soft_normals(ob, {"M_leafcard_pink", "M_leafcard_green", "M_leaf_inner"}, (0, 0, 0.6), zscale=1.0)
    return dict(visual=ob, collider=col)


def hedge(coll, LM, seed=9):
    import build_properti as BP
    rng = random.Random(seed)
    mb = C.MB("hedge", tex_m=1.0)
    clumps = [(Vector((x, rng.uniform(-0.05, 0.05), 0.55 + rng.uniform(-0.05, 0.05))), 0.42) for x in (-0.75, -0.25, 0.25, 0.75)]
    BP.leaf_cards(mb, rng, clumps, 70, 0.55, LM["card_g"], LM["card_d"], LM["inner"], 0.4)
    ob, col = fin(mb, coll, "hedge", dims=(2.0, 0.8, 1.0))
    C.soft_normals(ob, {"M_leafcard_green", "M_leafcard_dark", "M_leaf_inner"}, (0, 0, 0.2), zscale=1.0)
    return dict(visual=ob, collider=col, sockets={"end_w": (-1.0, 0, 0), "end_e": (1.0, 0, 0)}, meta={"segment_length_m": 2.0})
