"""Batch jaringan P1 (diminta user 2026-12-06): ODP tembok, fiber termination box, manhole, famili TOWER L1-L5,
antena microwave, repeater. Menara L3 = bts_tower library desain (sama dengan peta kampung)."""
import math, random
from mathutils import Vector, Matrix
import common as C
import dn_kits as K
import dn_kits_p1_biz as B

RX90 = Matrix.Rotation(math.radians(90), 4, "X")
_M = {}


def mats():
    if _M:
        return _M
    import build_fasilitas as FS
    _M.update(B.mats())
    _M.update({k: v for k, v in FS.mats().items() if k not in _M})
    _M["red_t"] = C.material("M_tower_red", "#b8352b", 0.55)
    _M["white_t"] = C.material("M_tower_white", "#ece9e2", 0.55)
    _M["radome"] = C.material("M_radome_white", "#e8e8e4", 0.4)
    _M["cast"] = C.material("M_cast_iron", "#3b3d3f", 0.55, 0.5)
    return _M


def limb(mb, a, b, r, m, seg=4):
    K.limb(mb, a, b, r, r, m, seg=seg)


def _fin(mb, coll, name, sockets, meta, dims=None):
    ob, col = K.fin(mb, coll, name, dims=dims)
    return dict(visual=ob, collider=col, sockets=sockets, meta=meta)


# ------------------------------------------------------------------ NET-004 ODP tembok (ODP L1, 8 port)
def odp_wall(coll):
    M = mats()
    mb = C.MB("odp_wall", tex_m=0.5)
    mb.box(-0.22, 0.0, 0.0, 0.22, 0.02, 0.55, M["galv"])                       # pelat dudukan ke dinding (y = 0 = muka dinding)
    mb.box(-0.17, -0.11, 0.05, 0.17, 0.0, 0.5, M["odc"])                       # badan ODP
    mb.box(-0.175, -0.115, 0.48, 0.175, 0.005, 0.51, M["odc"], bottom=True)
    mb.box(-0.12, -0.112, 0.32, 0.12, -0.11, 0.42, M["label"], sides="-y", top=False)
    B.txt(mb, "ODP", 0.045, M["text_w"], Matrix.Translation((0, -0.113, 0.355)) @ RX90)
    for k in range(8):                                                          # grommet port di bawah
        x = -0.12 + k * 0.034
        mb.cyl(0.009, 0.02, 0.05, M["dark"], seg=6, M=Matrix.Translation((x, -0.05, 0)), top=False, bottom=True)
    for k, ang in enumerate((-0.5, -0.15, 0.25)):                               # 3 kabel drop turun lalu keluar
        x = -0.08 + k * 0.08
        limb(mb, (x, -0.05, 0.03), (x, -0.06, -0.25), 0.004, M["cable"])
        limb(mb, (x, -0.06, -0.25), (x + ang, -0.4, -0.45), 0.004, M["cable"])
    limb(mb, (0.0, -0.05, 0.5), (0.0, -0.05, 0.9), 0.006, M["cable"])           # kabel feeder dari atas
    return _fin(mb, coll, "odp_wall", {"wall": (0, 0.02, 0.0), "drop": (0, -0.06, 0.03), "feeder": (0, -0.05, 0.9)},
                {"upgrade_family": "ODP", "tier": "L1 8 port (pasang di tembok)", "mount": "y = 0 = muka dinding; pasang ~2.2 m di atas tanah",
                 "size_m": [0.35, 0.11, 0.46]})


# ------------------------------------------------------------------ NET-012 fiber termination box (indoor)
def fiber_terminal(coll):
    M = mats()
    mb = C.MB("fiber_terminal", tex_m=0.3)
    mb.box(-0.06, -0.035, 0.0, 0.06, 0.0, 0.16, M["dev_w"], bottom=True)
    mb.box(-0.055, -0.037, 0.09, 0.055, -0.035, 0.14, M["dev_w"], sides="-y", top=False)
    mb.box(-0.02, -0.04, 0.03, 0.02, -0.035, 0.05, M["sfp"], sides="-y+x-x")    # adaptor SC biru
    limb(mb, (0.0, -0.045, 0.04), (0.0, -0.09, -0.05), 0.0025, M["fiber_y"])    # patch cord kuning ke ONT
    limb(mb, (0.0, -0.09, -0.05), (0.08, -0.1, -0.25), 0.0025, M["fiber_y"])
    limb(mb, (0.0, -0.01, 0.16), (0.0, -0.01, 0.4), 0.003, M["cable"])          # kabel drop dari atas
    B.txt(mb, "FTB", 0.02, M["label"], Matrix.Translation((0, -0.038, 0.11)) @ RX90)
    return _fin(mb, coll, "fiber_terminal", {"wall": (0, 0, 0.08), "patch": (0.08, -0.1, -0.25)},
                {"form": "roset/termination box indoor di dinding rumah pelanggan (dekat ONT)", "size_m": [0.12, 0.035, 0.16]})


# ------------------------------------------------------------------ NET-013 manhole jaringan
def manhole(coll):
    M = mats()
    mb = C.MB("manhole", tex_m=1.0)
    mb.box(-0.65, -0.65, -0.02, 0.65, 0.65, 0.03, M["concrete"], sides="-y+x+y-x")     # bingkai beton (rata tanah, tebal 5 cm di atas tanah)
    mb.cyl(0.42, 0.03, 0.045, M["cast"], seg=20, top=True, smooth=False)
    for r in (0.34, 0.24):
        mb.cyl(r, 0.045, 0.05, M["dark"], seg=20, top=False, smooth=False)
    for k in range(6):
        a = k * math.pi / 3
        T = Matrix.Translation((0, 0, 0.045)) @ Matrix.Rotation(a, 4, "Z")
        mb.box(-0.012, 0.05, 0.0, 0.012, 0.33, 0.008, M["dark"], T)
    B.txt(mb, "FO", 0.13, M["warn"], Matrix.Translation((0, -0.03, 0.05)))
    mb.box(-0.6, 0.48, 0.03, -0.3, 0.62, 0.035, M["warn"], sides="")
    return _fin(mb, coll, "manhole", {"duct_n": (0, 0.65, -0.2), "duct_s": (0, -0.65, -0.2)},
                {"form": "manhole kabel fiber bawah tanah: bingkai beton rata tanah + tutup besi cor bertulisan FO",
                 "note": "permukaan z = 0.03..0.05 (sedikit di atas tanah); bagian bawah tanah tidak dimodelkan"}, dims=(1.3, 1.3, 0.05))


# ------------------------------------------------------------------ NET-015 antena microwave
def microwave_antenna(coll):
    M = mats()
    mb = C.MB("microwave_antenna", tex_m=0.5)
    mb.cyl(0.04, 0.0, 1.6, M["galv"], seg=8, top=True, bottom=True)            # pipa dudukan
    T = Matrix.Translation((0, -0.28, 0.9)) @ Matrix.Rotation(math.radians(90), 4, "X")
    mb.cyl(0.6, -0.05, 0.12, M["radome"], seg=20, M=T, top=True, bottom=True, smooth=True)   # radome 1.2 m
    mb.cyl(0.62, 0.11, 0.14, M["galv"], seg=20, M=T, top=False, smooth=True)
    mb.box(-0.12, -0.22, 0.75, 0.12, -0.04, 1.05, M["dev_w"])                  # ODU di belakang dish
    for z in (0.6, 1.2):
        limb(mb, (0, 0, z), (0, -0.2, 0.9 + (z - 0.9) * 0.6), 0.02, M["galv"])
    limb(mb, (0.05, -0.1, 0.75), (0.05, 0.0, 0.0), 0.008, M["cable"])
    return _fin(mb, coll, "microwave_antenna", {"mount": (0, 0, 0), "boresight": (0, -1.0, 0.9)},
                {"form": "antena microwave point-to-point 1.2 m (radome) + ODU, pada pipa dudukan 1.6 m",
                 "mount": "pasang di menara (TOWER L3+) atau atap gedung; arah pancar = -Y"})


# ------------------------------------------------------------------ NET-016 repeater
def repeater(coll):
    M = mats()
    mb = C.MB("repeater", tex_m=0.5)
    mb.box(-0.2, -0.2, 0, 0.2, 0.2, 0.15, M["concrete"])
    mb.cyl(0.05, 0.15, 3.2, M["galv"], seg=8, top=True)
    mb.box(-0.16, -0.16, 1.8, 0.16, -0.05, 2.25, M["odc"])                     # kotak repeater
    mb.box(-0.1, -0.162, 2.1, 0.1, -0.16, 2.18, M["label"], sides="-y", top=False)
    for sx in (-1, 1):                                                          # 2 antena panel
        T = Matrix.Translation((sx * 0.18, 0, 2.6)) @ Matrix.Rotation(math.radians(sx * 30), 4, "Z")
        mb.box(-0.09, -0.06, 0, 0.09, 0.0, 0.55, M["dev_w"], T, bottom=True)
        limb(mb, (sx * 0.06, -0.03, 2.6), (sx * 0.18, -0.03, 2.65), 0.015, M["galv"])
    mb.box(-0.3, -0.05, 3.0, 0.3, 0.05, 3.03, M["galv"])
    T = Matrix.Translation((0, 0.05, 3.05)) @ Matrix.Rotation(math.radians(30), 4, "X")
    mb.box(-0.32, 0, 0, 0.32, 0.45, 0.03, M["solar"], T, bottom=True)          # panel surya kecil
    limb(mb, (0, -0.1, 1.8), (0, -0.1, 0.15), 0.008, M["cable"])
    return _fin(mb, coll, "repeater", {"ground": (0, 0, 0), "link": (0, -0.5, 2.8)},
                {"form": "repeater nirkabel luar ruang di tiang 3.2 m: kotak IP65, 2 antena panel, panel surya kecil"})


# ------------------------------------------------------------------ NET-014 TOWER L1-L5
def _lattice(mb, M, H, b0, b1, nseg, z_start=0.6):
    hw = lambda z: b0 + (b1 - b0) * (z / H)
    corners = lambda z: [(-hw(z), -hw(z), z), (hw(z), -hw(z), z), (hw(z), hw(z), z), (-hw(z), hw(z), z)]
    for s in range(nseg):
        z0, z1 = H * s / nseg, H * (s + 1) / nseg
        col = M["red_t"] if s % 2 == 0 else M["white_t"]
        A, Bc = corners(max(z0, z_start) if s == 0 else z0), corners(z1)
        for i in range(4):
            j = (i + 1) % 4
            K.limb(mb, A[i], Bc[i], 0.11, 0.09, col, seg=4)
            limb(mb, Bc[i], Bc[j], 0.04, M["galv"])
            limb(mb, A[i], Bc[j], 0.03, M["galv"])
            limb(mb, A[j], Bc[i], 0.03, M["galv"])
    return hw


def _sectors(mb, M, z, r, n=3, h=2.2, rot=0.0):
    mb.box(-r - 0.2, -r - 0.2, z - 0.12, r + 0.2, r + 0.2, z, M["galv"], bottom=True)
    for k in range(n):
        a = math.radians(-60 + 360 / n * k) + rot
        Rz = Matrix.Translation((0, 0, z)) @ Matrix.Rotation(a, 4, "Z")
        mb.box(r, -0.05, 0.0, r + 0.06, 0.05, h + 0.2, M["galv"], Rz)
        for o in (-0.42, 0.42):
            mb.box(r + 0.1, o - 0.15, 0.4, r + 0.22, o + 0.15, h, M["dish"], Rz, bottom=True)


def _dish(mb, M, p, ang, r=0.6):
    d = Vector((math.cos(ang), math.sin(ang), 0))
    T = Matrix.Translation(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mb.cyl(r, -0.15, 0.25, M["radome"], seg=14, M=T, top=True, bottom=True, smooth=True)


def _fence(mb, M, f0, z=0.2, h=2.3, gate=True):
    for (a, b, c2, d2) in ((-f0, -f0, f0, -f0), (f0, -f0, f0, f0), (f0, f0, -f0, f0), (-f0, f0, -f0, -f0)):
        n = max(4, int(abs(c2 - a + d2 - b) / 1.0))
        for k in range(n + 1):
            x, y = a + (c2 - a) * k / n, b + (d2 - b) * k / n
            mb.box(x - 0.04, y - 0.04, z, x + 0.04, y + 0.04, z + h, M["galv"])
        for zz in (0.15, h * 0.5, h - 0.05):
            mb.box(min(a, c2) - 0.02, min(b, d2) - 0.02, z + zz, max(a, c2) + 0.02, max(b, d2) + 0.02, z + zz + 0.04, M["galv"])


def _shelter(mb, M, x0, y0, x1, y1, h, sign=None):
    mb.box(x0, y0, 0.2, x1, y1, h, M["white"])
    mb.box(x0 - 0.1, y0 - 0.1, h, x1 + 0.1, y1 + 0.1, h + 0.15, M["galv"], bottom=True)
    xm = (x0 + x1) / 2
    mb.box(xm - 0.45, y0 - 0.02, 0.2, xm + 0.45, y0, 2.2, M["galv"], sides="-y")
    mb.box(x1, y0 + 0.6, 1.3, x1 + 0.35, y0 + 1.5, 2.0, M["odp"])
    if sign:
        mb.box(xm - 1.6, y0 - 0.04, h - 0.75, xm + 1.6, y0, h - 0.15, M["sign"], sides="-y+x-x")
        B.txt(mb, sign, 0.24, M["sign_text"], Matrix.Translation((xm, y0 - 0.05, h - 0.55)) @ RX90)


def tower(coll, level):
    M = mats()
    mb = C.MB("tower_l%d" % level, tex_m=2.0)
    if level == 1:                                    # tiang pipa 12 m + 2 antena sektor + kabinet
        H = 12.0
        mb.box(-0.5, -0.5, 0, 0.5, 0.5, 0.3, M["concrete"])
        mb.cyl(0.16, 0.3, H, M["galv"], seg=12, r_top=0.11, top=True)
        for k, a in enumerate((-0.6, 1.4)):
            Rz = Matrix.Translation((0, 0, H - 2.4)) @ Matrix.Rotation(a, 4, "Z")
            mb.box(0.12, -0.04, 0, 0.5, 0.04, 0.06, M["galv"], Rz)
            mb.box(0.45, -0.15, 0.1, 0.57, 0.15, 1.9, M["dish"], Rz, bottom=True)
        mb.box(0.5, -0.4, 0.3, 1.2, 0.0, 1.5, M["odp"])
        limb(mb, (0.0, -0.17, 0.5), (0.0, -0.13, H - 2.2), 0.03, M["dark"])
        meta = {"tier": "L1 Tiang sederhana", "height_m": H}
        sockets = {"equipment": (0.85, -0.6, 0)}
        dims = (2.0, 2.0, H)
    elif level == 2:                                  # monopole 20 m + platform 3 sektor + kabinet + pagar kecil
        H = 20.0
        mb.box(-1.0, -1.0, 0, 1.0, 1.0, 0.3, M["concrete"])
        mb.cyl(0.42, 0.3, H, M["galv"], seg=14, r_top=0.24, top=True)
        _sectors(mb, M, H - 0.4, 0.9, n=3, h=2.0)
        limb(mb, (0, 0, H), (0, 0, H + 2.5), 0.03, M["galv"])
        mb.blob((0, 0, H + 2.55), 0.12, M["av_light"], subdiv=1, jitter=0)
        mb.box(1.5, -1.8, 0.2, 2.6, -1.0, 1.9, M["odp"])
        mb.box(-2.6, -1.8, 0.2, -1.5, -1.0, 1.9, M["odp"])
        mb.box(-3.0, -3.0, 0, 3.0, 3.0, 0.2, M["concrete"])
        _fence(mb, M, 2.95)
        meta = {"tier": "L2 Menara kecil (monopole 20 m)", "height_m": H + 2.6}
        sockets = {"gate": (0, -3.2, 0), "equipment": (2.0, -2.0, 0)}
        dims = (6.0, 6.0, H)
    elif level in (4, 5):                             # tower lattice besar / backbone hub
        H = 42.0 if level == 4 else 52.0
        f0 = 5.5 if level == 4 else 9.0
        mb.box(-f0 - 0.05, -f0 - 0.05, 0, f0 + 0.05, f0 + 0.05, 0.2, M["concrete"])
        b0 = 3.0 if level == 4 else 3.6
        for x in (-b0, b0):
            for y in (-b0, b0):
                mb.box(x - 0.55, y - 0.55, 0.2, x + 0.55, y + 0.55, 0.7, M["concrete"])
        hw = _lattice(mb, M, H, b0, 0.8, 11 if level == 4 else 13)
        _sectors(mb, M, H, 1.5, n=3, h=2.6)
        _sectors(mb, M, H - 6.0, hw(H - 6.0) + 0.3, n=3, h=2.2, rot=0.5)
        if level == 5:
            _sectors(mb, M, H - 12.0, hw(H - 12.0) + 0.3, n=3, h=2.2, rot=1.0)
        limb(mb, (0, 0, H), (0, 0, H + 4.0), 0.05, M["galv"])
        mb.blob((0, 0, H + 4.05), 0.16, M["av_light"], subdiv=1, jitter=0)
        mb.blob((0, 0, H * 0.5), 0.14, M["av_light"], subdiv=1, jitter=0)
        n_d = 4 if level == 4 else 8
        for k in range(n_d):
            z = H * (0.45 + 0.4 * (k % 4) / 4)
            ang = -0.6 + k * 2 * math.pi / n_d * 0.85
            h = hw(z)
            p = Vector((math.cos(ang) * (h + 0.4), math.sin(ang) * (h + 0.4), z))
            _dish(mb, M, p, ang, r=0.6 if k % 2 else 0.9)
        K.limb(mb, (0, -b0 + 0.3, 0.7), (0, -hw(H * 0.95) + 0.15, H * 0.95), 0.12, 0.12, M["dark"], seg=4)   # tangga feeder ikut kemiringan
        if level == 4:
            _shelter(mb, M, -4.8, 1.8, -1.6, 4.8, 2.9)
            mb.box(1.8, 2.8, 0.2, 3.2, 3.6, 1.9, M["odp"])
            meta = {"tier": "L4 Tower besar (lattice 42 m)", "height_m": H + 4.1}
        else:
            _shelter(mb, M, -8.4, 2.0, -2.0, 8.4, 3.4, sign="BACKBONE HUB")
            mb.box(2.5, 4.5, 0.2, 6.0, 6.5, 2.2, C.material("M_genset_container", "#3f6f5a", 0.6))                       # genset kontainer
            mb.box(2.5, 1.8, 0.2, 4.2, 3.6, 2.4, M["odp"])
            mb.box(5.0, 1.8, 0.2, 7.5, 3.4, 1.6, M["tank"])
            for x in (-6.0, -4.0):
                mb.box(x - 0.4, -8.0, 0.2, x + 0.4, -7.2, 0.25, M["cast"])
            meta = {"tier": "L5 Backbone hub (lattice 52 m + gedung perangkat + genset)", "height_m": H + 4.1}
        _fence(mb, M, f0)
        mb.box(-1.6, -f0 - 0.06, 1.0, 1.6, -f0 - 0.02, 1.75, M["sign"], sides="-y+x-x+y")
        B.txt(mb, "NUSANTARA NET", 0.3, M["sign_text"], Matrix.Translation((0, -f0 - 0.08, 1.38)) @ RX90)
        sockets = {"gate": (0, -f0 - 0.3, 0), "equipment": (-3.0, 3.0, 0), "fiber": (0, -f0, 0)}
        dims = (2 * f0, 2 * f0, H)
    ob, col = K.fin(mb, coll, "tower_l%d" % level, dims=dims)
    meta["upgrade_family"] = "TOWER"
    return dict(visual=ob, collider=col, sockets=sockets, meta=meta)
