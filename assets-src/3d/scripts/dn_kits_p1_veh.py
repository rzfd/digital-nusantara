"""Batch kendaraan P1/P2 (diminta user 2026-12-06): pickup teknisi (FLEET L3), angkot, ambulans, truk instalasi (FLEET L5),
mobil kurir, bus kota. Dibangun menghadap +X lalu diputar ke -Y oleh dn_kits_veh._finish_vehicle (roda dipisah, pivot di poros).
Setir kanan / lalu lintas kiri. Semua tulisan fiktif."""
import math
from mathutils import Vector, Matrix
import common as C
import build_kendaraan as BK
import dn_kits_veh as V
import dn_kits_p1_biz as B

RXm = Matrix.Rotation(math.radians(90), 4, "X")
RXp = Matrix.Rotation(math.radians(-90), 4, "X")


def mats(body_hex):
    M = BK.mats(body_hex)
    M["body"] = C.material("M_veh_body_" + body_hex.strip("#"), body_hex, 0.25)
    BM = B.mats()
    for k in ("red_b", "blue_b", "yellow_b", "navy", "text_w", "galv", "dark", "box_c", "cable", "warn", "wood_sp", "steel", "orange"):
        if k in BM:
            M[k] = BM[k]
    M["beacon_o"] = C.material("M_beacon_orange", "#f08a1c", 0.3, emission=("#ff9a2a", 1.2))
    M["beacon_r"] = C.material("M_beacon_red", "#d42a22", 0.3, emission=("#ff3a2a", 1.2))
    M["beacon_b"] = C.material("M_beacon_blue", "#2a5ad4", 0.3, emission=("#3a6aff", 1.2))
    M["seat"] = C.material("M_seat_dark", "#2c2a28", 0.8)
    M["chassis"] = C.material("M_chassis", "#232426", 0.7)
    return M


def side_prism(mb, pts, hw, m, y0=None):
    """Ekstrusi profil samping (x, z) CCW selebar 2*hw (atau y0..hw)."""
    ya, yb = (-hw, hw) if y0 is None else (y0, hw)
    n = len(pts)
    mb.face_dir([(x, ya, z) for x, z in pts], m, (0, -1, 0))
    mb.face_dir([(x, yb, z) for x, z in pts], m, (0, 1, 0))
    cx = sum(p[0] for p in pts) / n
    cz = sum(p[1] for p in pts) / n
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
        nx, nz = (z1 - z0), -(x1 - x0)
        mx, mz = (x0 + x1) / 2 - cx, (z0 + z1) / 2 - cz
        if nx * mx + nz * mz < 0:
            nx, nz = -nx, -nz
        mb.face_dir([(x0, ya, z0), (x1, ya, z1), (x1, yb, z1), (x0, yb, z0)], m, (nx, 0, nz))


def glass_side(mb, M, x0, x1, z0, z1, hw, lean=0.0):
    """Kaca samping kiri-kanan (sedikit di luar bodi)."""
    for s in (-1, 1):
        y = s * (hw + 0.006)
        mb.face_dir([(x0, y, z0), (x1, y, z0), (x1 - lean, y, z1), (x0 + lean * 0, y, z1)], M["glass"], (0, s, 0))


def glass_quad(mb, M, a, b, hw_a, hw_b, out):
    """Kaca miring (kaca depan/belakang) antara titik profil a=(x,z) dan b=(x,z)."""
    (xa, za), (xb, zb) = a, b
    o = Vector(out) * 0.008
    mb.face_dir([(xa + o.x, -hw_a, za + o.z), (xa + o.x, hw_a, za + o.z), (xb + o.x, hw_b, zb + o.z), (xb + o.x, -hw_b, zb + o.z)],
                M["glass"], out)


def wheels(mb, M, xs, hw, r=0.33, w=0.2, arch=True):
    for x in xs:
        for sy in (-1, 1):
            Rw = RXm if sy < 0 else RXp
            if arch:
                Ta = Matrix.Translation((x, sy * (hw + 0.004), r))
                mb.cyl(r + 0.1, 0.0, 0.004, M["arch"], seg=18, M=Ta @ Rw, top=True, smooth=False)
            T = Matrix.Translation((x, sy * (hw - 0.18), r))
            mb.cyl(r, 0.0, w, M["tire"], seg=18, M=T @ Rw, top=False, smooth=True)
            mb.cyl(r, w, w + 0.015, M["tire"], seg=18, M=T @ Rw, r_top=r * 0.72, top=False, smooth=True)
            mb.cyl(r * 0.72, w + 0.015, w + 0.02, M["rim"], seg=18, M=T @ Rw, r_top=r * 0.69, top=True, smooth=False)


def lights(mb, M, xf, xr, hw, zf, zr, hf=0.1, hr=0.18):
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (hw - 0.32), sy * (hw - 0.06)))
        mb.box(xf - 0.03, y0, zf, xf + 0.01, y1, zf + hf, M["head"], sides="+x-y+y")
        mb.box(xr - 0.01, y0, zr, xr + 0.03, y1, zr + hr, M["tail"], sides="-x-y+y")


def side_text(mb, M, text, size, x, z, hw, m):
    for s in (-1, 1):
        R = RXm if s < 0 else (Matrix.Rotation(math.pi, 4, "Z") @ RXm)
        B.txt(mb, text, size, m, Matrix.Translation((x, s * (hw + 0.012), z)) @ R)


def mirrors(mb, M, x, z, hw):
    for s in (-1, 1):
        y0, y1 = sorted((s * hw, s * (hw + 0.16)))
        mb.box(x, y0, z, x + 0.12, y1, z + 0.14, M["trim"], bottom=True)


def _done(mb, coll, name, dims=None, extra_sockets=None, meta=None):
    ob = mb.finish(coll, sharp_angle=math.radians(40))
    C.set_origin_bottom_center(ob)
    ob.location = (0, 0, 0)
    vis, col, extras, sockets = V._finish_vehicle([ob], coll, name, dims=dims)
    sockets.update(extra_sockets or {})
    return dict(visual=vis, collider=col, extra=extras, sockets=sockets, meta=meta or {})


# ------------------------------------------------------------------ VEH-005 pickup teknisi (FLEET L3)
def pickup(coll):
    M = mats("#eeece6")
    mb = C.MB("pickup", tex_m=4.0)
    hw = 0.88
    cab = [(0.35, 0.42), (2.55, 0.42), (2.6, 0.9), (2.45, 1.0), (1.55, 1.08), (1.0, 1.78), (0.25, 1.8), (0.15, 1.05), (0.15, 0.42)]
    side_prism(mb, cab, hw, M["body"])
    glass_quad(mb, M, (1.55, 1.08), (1.0, 1.78), hw - 0.08, hw - 0.1, (0.8, 0, 0.6))
    glass_side(mb, M, 0.35, 1.45, 1.12, 1.7, hw)
    # bak belakang
    mb.box(-2.35, -hw, 0.42, 0.12, hw, 0.62, M["body"], bottom=True)
    for s in (-1, 1):
        y0, y1 = sorted((s * hw, s * (hw - 0.07)))
        mb.box(-2.35, y0, 0.62, 0.12, y1, 1.05, M["body"])
    mb.box(-2.4, -hw, 0.62, -2.33, hw, 1.05, M["body"])
    mb.box(0.05, -hw, 0.62, 0.12, hw, 1.05, M["body"])
    # rak tangga + tangga aluminium + toolbox + gulungan kabel
    for x in (-2.2, 0.0):
        for s in (-1, 1):
            mb.box(x - 0.03, s * (hw - 0.05) - 0.03, 1.05, x + 0.03, s * (hw - 0.05) + 0.03, 1.95, M["galv"])
        mb.box(x - 0.04, -hw + 0.02, 1.92, x + 0.04, hw - 0.02, 1.98, M["galv"])
    for s in (-1, 1):
        mb.box(-2.6, s * 0.25 - 0.03, 2.0, 0.6, s * 0.25 + 0.03, 2.06, M["steel"])
    for k in range(9):
        x = -2.4 + k * 0.36
        mb.box(x - 0.015, -0.25, 2.0, x + 0.015, 0.25, 2.04, M["steel"])
    mb.box(-0.6, -hw + 0.08, 0.62, 0.0, hw - 0.08, 1.0, M["red_b"])
    mb.cyl(0.32, 0.0, 0.3, M["cable"], seg=14, M=Matrix.Translation((-1.5, 0, 0.62)), top=True)
    mb.cyl(0.12, 0.3, 0.31, M["wood_sp"] if "wood_sp" in M else M["dark"], seg=10, M=Matrix.Translation((-1.5, 0, 0.62)), top=True)
    mb.box(0.55, -0.35, 1.8, 0.75, 0.35, 1.88, M["dark"])                                # lampu rotator
    mb.box(0.6, -0.12, 1.88, 0.7, 0.12, 1.98, M["beacon_o"])
    side_text(mb, M, "NUSANTARA NET", 0.13, 0.85, 0.72, hw, M["navy"])
    mb.box(2.55, -0.5, 0.55, 2.62, 0.5, 0.75, M["trim"], sides="+x-y+y")                # gril
    mirrors(mb, M, 1.45, 1.1, hw)
    lights(mb, M, 2.6, -2.4, hw, 0.78, 0.7)
    wheels(mb, M, (1.9, -1.55), hw)
    return _done(mb, coll, "pickup", extra_sockets={"door_driver": (-1.1, -0.9, 0.0), "tailgate": (0.0, 2.6, 0.6)},
                 meta={"upgrade_family": "FLEET", "tier": "L3 Pickup", "drive": "setir kanan", "length_m": 5.0,
                       "wheels": "4 roda terpisah, pivot di poros; socket steer_l/steer_r"})


# ------------------------------------------------------------------ VEH-006 angkot
def angkot(coll):
    M = mats("#3f8fc8")
    mb = C.MB("angkot", tex_m=4.0)
    hw = 0.8
    prof = [(-2.0, 0.38), (1.95, 0.38), (2.0, 0.85), (1.85, 1.0), (1.55, 1.85), (-2.0, 1.88)]
    side_prism(mb, prof, hw, M["body"])
    glass_quad(mb, M, (1.85, 1.0), (1.55, 1.85), hw - 0.06, hw - 0.08, (0.95, 0, 0.3))
    for s in (-1, 1):                                                                       # kaca samping deret
        y = s * (hw + 0.006)
        for x0, x1 in ((0.95, 1.5), (-0.2, 0.75), (-1.15, -0.35), (-1.9, -1.3)):
            mb.face_dir([(x0, y, 1.2), (x1, y, 1.2), (x1, y, 1.72), (x0, y, 1.72)], M["glass"], (0, s, 0))
    # pintu samping kiri terbuka (gelap) + tangga
    mb.face_dir([(-0.25, hw + 0.007, 0.42), (0.85, hw + 0.007, 0.42), (0.85, hw + 0.007, 1.72), (-0.25, hw + 0.007, 1.72)], M["seat"], (0, 1, 0))
    mb.box(-0.2, hw - 0.1, 0.3, 0.8, hw + 0.12, 0.36, M["chassis"])
    mb.box(-2.0, -hw - 0.012, 0.7, 1.95, -hw - 0.006, 0.82, M["yellow_b"], sides="-y", top=False)   # strip warna
    mb.box(-2.0, hw + 0.006, 0.7, -0.25, hw + 0.012, 0.82, M["yellow_b"], sides="+y", top=False)
    mb.box(1.0, -0.6, 1.86, 1.25, 0.6, 1.98, M["dark"])                                      # papan trayek atap
    B.txt(mb, "KAMPUNG - PASAR", 0.09, M["text_w"], Matrix.Translation((1.26, 0, 1.92)) @ Matrix.Rotation(math.radians(90), 4, "Z") @ RXm)
    side_text(mb, M, "03", 0.22, -1.6, 1.0, hw, M["text_w"])
    mb.box(-1.8, -0.6, 1.88, 0.6, 0.6, 1.92, M["galv"])                                      # rak atap
    mb.box(1.95, -0.45, 0.5, 2.02, 0.45, 0.7, M["trim"], sides="+x-y+y")
    mirrors(mb, M, 1.6, 1.05, hw)
    lights(mb, M, 2.0, -2.0, hw, 0.75, 0.7)
    wheels(mb, M, (1.35, -1.35), hw, r=0.3)
    return _done(mb, coll, "angkot", extra_sockets={"door_driver": (-0.9, -1.4, 0.0), "door_passenger": (1.0, -0.3, 0.0)},
                 meta={"length_m": 4.0, "route_sign": "KAMPUNG - PASAR (fiktif)", "drive": "setir kanan; pintu penumpang di kiri (+X setelah rotasi)"})


# ------------------------------------------------------------------ VEH-007 ambulans
def ambulance(coll):
    M = mats("#f1f0ec")
    mb = C.MB("ambulance", tex_m=4.0)
    hw = 0.95
    cab = [(1.0, 0.42), (2.55, 0.42), (2.6, 0.95), (2.4, 1.1), (1.75, 1.95), (1.0, 2.0)]
    side_prism(mb, cab, hw - 0.03, M["body"])
    glass_quad(mb, M, (2.4, 1.1), (1.75, 1.95), hw - 0.1, hw - 0.12, (0.8, 0, 0.6))
    glass_side(mb, M, 1.15, 1.75, 1.2, 1.85, hw - 0.03)
    mb.box(-2.6, -hw, 0.42, 1.05, hw, 2.55, M["body"], bottom=True)                       # boks pasien
    for s in (-1, 1):
        y0, y1 = sorted((s * (hw + 0.004), s * (hw + 0.01)))
        mb.box(-2.6, y0, 0.95, 1.05, y1, 1.15, M["red_b"], sides="-y+y")
        mb.box(-2.6, y0, 1.2, 1.05, y1, 1.27, M["yellow_b"], sides="-y+y")
        mb.face_dir([(-1.6, s * (hw + 0.006), 1.55), (-0.6, s * (hw + 0.006), 1.55), (-0.6, s * (hw + 0.006), 2.2), (-1.6, s * (hw + 0.006), 2.2)],
                    M["glass"], (0, s, 0))
    side_text(mb, M, "AMBULANS", 0.25, 0.0, 1.35, hw, M["red_b"])
    for s in (-1, 1):                                                                       # salib merah di sisi
        x, z, y = -2.1, 1.9, s * (hw + 0.012)
        mb.box(x - 0.08, min(y, y + s * 0.004), z - 0.25, x + 0.08, max(y, y + s * 0.004), z + 0.25, M["red_b"], sides="-y+y")
        mb.box(x - 0.25, min(y, y + s * 0.004), z - 0.08, x + 0.25, max(y, y + s * 0.004), z + 0.08, M["red_b"], sides="-y+y")
    mb.box(-2.65, -0.6, 0.9, -2.6, 0.6, 2.3, M["red_b"], sides="-x")
    mb.box(1.1, -0.7, 2.0, 1.5, 0.7, 2.12, M["dark"])                                       # light bar
    mb.box(1.15, -0.65, 2.12, 1.45, -0.05, 2.22, M["beacon_r"])
    mb.box(1.15, 0.05, 2.12, 1.45, 0.65, 2.22, M["beacon_b"])
    mb.box(2.55, -0.5, 0.55, 2.62, 0.5, 0.8, M["trim"], sides="+x-y+y")
    mirrors(mb, M, 1.7, 1.15, hw)
    lights(mb, M, 2.6, -2.6, hw, 0.8, 0.75)
    wheels(mb, M, (1.85, -1.6), hw, r=0.36)
    return _done(mb, coll, "ambulance", extra_sockets={"door_driver": (-1.15, -1.5, 0.0), "rear_door": (0.0, 2.8, 0.0)},
                 meta={"length_m": 5.25, "note": "ambulans klinik/rumah sakit fiktif; light bar emissive merah-biru"})


# ------------------------------------------------------------------ VEH-008 truk instalasi (FLEET L5)
def logistics_truck(coll):
    M = mats("#eeece6")
    mb = C.MB("truck", tex_m=4.0)
    hw = 1.15
    cab = [(2.0, 0.6), (3.7, 0.6), (3.75, 1.3), (3.6, 1.45), (3.45, 2.75), (2.0, 2.8)]
    side_prism(mb, cab, hw, M["body"])
    glass_quad(mb, M, (3.6, 1.45), (3.45, 2.75), hw - 0.1, hw - 0.12, (0.99, 0, 0.12))
    glass_side(mb, M, 2.6, 3.4, 1.7, 2.55, hw)
    mb.box(2.0, -hw - 0.012, 1.2, 3.7, -hw - 0.006, 1.32, M["blue_b"], sides="-y", top=False)
    mb.box(2.0, hw + 0.006, 1.2, 3.7, hw + 0.012, 1.32, M["blue_b"], sides="+y", top=False)
    side_text(mb, M, "NUSANTARA NET", 0.15, 2.85, 0.9, hw, M["navy"])
    mb.box(-4.0, -0.5, 0.45, 2.0, 0.5, 0.65, M["chassis"])                                  # sasis
    mb.box(-4.0, -hw, 0.65, 1.9, hw, 0.85, M["galv"], bottom=True)                          # bak datar
    for s in (-1, 1):
        y0, y1 = sorted((s * hw, s * (hw - 0.05)))
        mb.box(-4.0, y0, 0.85, 1.9, y1, 1.25, M["galv"])
    mb.box(1.8, -hw, 0.85, 1.9, hw, 2.6, M["galv"])                                         # pelindung kabin
    # crane knuckle-boom terlipat + 2 haspel kabel besar
    mb.cyl(0.3, 0.85, 2.55, M["warn"], seg=12, M=Matrix.Translation((1.35, 0, 0)), top=True)        # kolom crane
    T = Matrix.Translation((1.35, 0, 2.55)) @ Matrix.Rotation(math.radians(188), 4, "Y")           # boom terlipat ke belakang
    mb.box(0, -0.16, -0.16, 4.6, 0.16, 0.16, M["warn"], T)
    mb.box(-3.4, -0.25, 0.85, -3.1, 0.25, 3.0, M["warn"])                                          # penyangga ujung boom
    for x in (-0.5, -2.2):                                                                          # 2 haspel: flens kayu + gulungan kabel
        Rw = Matrix.Translation((x, 0, 1.65)) @ RXm
        for y in (-0.55, 0.45):
            mb.cyl(0.8, y, y + 0.1, M["wood_sp"] if "wood_sp" in M else M["dark"], seg=16, M=Rw, top=True, bottom=True)
        mb.cyl(0.62, -0.45, 0.45, M["cable"], seg=16, M=Rw, top=False, bottom=False)
    mb.box(2.4, -0.4, 2.8, 2.7, 0.4, 2.9, M["dark"])
    mb.box(2.45, -0.12, 2.9, 2.65, 0.12, 3.02, M["beacon_o"])
    mb.box(3.7, -0.7, 0.75, 3.78, 0.7, 1.15, M["trim"], sides="+x-y+y")
    mb.box(3.6, -hw, 0.45, 3.85, hw, 0.65, M["chassis"], bottom=True)
    mirrors(mb, M, 3.35, 1.6, hw)
    lights(mb, M, 3.78, -4.0, hw, 0.95, 0.9)
    wheels(mb, M, (2.85, -2.6), hw, r=0.48, w=0.3)
    return _done(mb, coll, "truck", extra_sockets={"door_driver": (-1.3, -2.9, 0.0), "crane": (0.0, -1.3, 1.4)},
                 meta={"upgrade_family": "FLEET", "tier": "L5 Truk instalasi", "length_m": 7.85,
                       "load": "bak datar + crane lipat + 2 haspel kabel fiber besar"})


# ------------------------------------------------------------------ VEH-009 mobil kurir
def courier_car(coll):
    M = mats("#e7e5df")
    mb = C.MB("courier", tex_m=4.0)
    hw = 0.85
    prof = [(-2.1, 0.38), (2.05, 0.38), (2.12, 0.85), (1.95, 0.98), (1.2, 1.15), (0.8, 1.95), (-2.1, 1.98)]
    side_prism(mb, prof, hw, M["body"])
    glass_quad(mb, M, (1.2, 1.15), (0.8, 1.95), hw - 0.07, hw - 0.09, (0.9, 0, 0.45))
    glass_side(mb, M, 0.25, 1.05, 1.2, 1.8, hw)
    for s in (-1, 1):
        y0, y1 = sorted((s * (hw + 0.004), s * (hw + 0.01)))
        mb.box(-2.1, y0, 0.55, 0.2, y1, 1.9, M["red_b"], sides="-y+y")
    side_text(mb, M, "NUSA EKSPRES", 0.2, -0.95, 1.35, hw + 0.004, M["text_w"])
    side_text(mb, M, "PAKET KILAT", 0.12, -0.95, 1.05, hw + 0.004, M["yellow_b"])
    mb.box(2.05, -0.45, 0.5, 2.12, 0.45, 0.7, M["trim"], sides="+x-y+y")
    mirrors(mb, M, 1.15, 1.1, hw)
    lights(mb, M, 2.12, -2.1, hw, 0.75, 0.7)
    wheels(mb, M, (1.45, -1.4), hw, r=0.31)
    return _done(mb, coll, "courier", extra_sockets={"door_driver": (-1.0, -0.6, 0.0), "rear_door": (0.0, 2.3, 0.0)},
                 meta={"length_m": 4.2, "brand": "fiktif (NUSA EKSPRES)"})


# ------------------------------------------------------------------ VEH-010 bus kota
def city_bus(coll):
    M = mats("#2f7a5a")
    mb = C.MB("bus", tex_m=4.0)
    hw = 1.25
    prof = [(-5.9, 0.35), (5.9, 0.35), (6.0, 1.1), (5.95, 3.05), (-5.95, 3.1)]
    side_prism(mb, prof, hw, M["body"])
    glass_quad(mb, M, (6.0, 1.1), (5.95, 3.0), hw - 0.08, hw - 0.08, (1, 0, 0))
    for s in (-1, 1):
        y = s * (hw + 0.006)
        x = -5.5
        while x < 4.8:
            mb.face_dir([(x, y, 1.45), (x + 1.3, y, 1.45), (x + 1.3, y, 2.65), (x, y, 2.65)], M["glass"], (0, s, 0))
            x += 1.45
        y2 = s * (hw + 0.01)
        mb.box(-5.9, min(y, y2), 0.9, 5.95, max(y, y2), 1.1, M["yellow_b"], sides="-y+y")
    for x0 in (3.9, -1.2):                                                                   # pintu kiri (+Y sebelum rotasi -> kiri kendaraan)
        mb.face_dir([(x0, hw + 0.012, 0.4), (x0 + 1.1, hw + 0.012, 0.4), (x0 + 1.1, hw + 0.012, 2.7), (x0, hw + 0.012, 2.7)], M["glass"], (0, 1, 0))
    mb.box(5.92, -0.9, 2.65, 6.0, 0.9, 2.95, M["dark"], sides="+x")                          # display trayek
    B.txt(mb, "KOTA NUSANTARA", 0.16, M["beacon_o"], Matrix.Translation((6.01, 0, 2.74)) @ Matrix.Rotation(math.radians(90), 4, "Z") @ RXm)
    side_text(mb, M, "TRANS NUSANTARA", 0.3, 0.0, 0.55, hw + 0.01, M["text_w"])
    mb.box(-3.0, -0.8, 3.1, 1.0, 0.8, 3.4, M["ac"] if "ac" in M else M["galv"])            # unit AC atap
    mirrors(mb, M, 5.9, 2.2, hw)
    lights(mb, M, 6.0, -5.95, hw, 0.6, 0.7)
    wheels(mb, M, (4.1, -3.4), hw, r=0.5, w=0.3)
    return _done(mb, coll, "bus", extra_sockets={"door_front": (1.7, -4.4, 0.0), "door_mid": (1.7, 0.6, 0.0)},
                 meta={"length_m": 12.0, "brand": "fiktif (TRANS NUSANTARA)", "doors": "kiri kendaraan (lalu lintas kiri)"})
