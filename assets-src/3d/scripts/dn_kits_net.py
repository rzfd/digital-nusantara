"""Builder jaringan (NET) untuk katalog P0: tiang fiber, ODC, OLT L1-L5, router L1-L5, switch, ONT,
rack jaringan, kabel fiber span, gulungan kabel, toolbox teknisi.
Perangkat rack: lebar badan 0.44 m (19 inci, telinga 0.483 m), 1U = 0.0445 m; depan = -Y."""
import math, random
from mathutils import Vector, Matrix
import common as C
import dn_kits as K

U = 0.0445
W19, WEAR = 0.44, 0.483


def M_():
    return K.mats()


def _ports(mb, M, x0, x1, z, y, n, w=0.0135, h=0.0115, m="port", rows=1, gap_z=0.017):
    """Deretan port di muka depan (y), dari x0 ke x1, baris ke bawah dari z."""
    per = int(math.ceil(n / rows))
    step = (x1 - x0) / max(per, 1)
    k = 0
    for r in range(rows):
        for i in range(per):
            if k >= n:
                return
            cx = x0 + step * (i + 0.5)
            zz = z - r * gap_z
            mb.box(cx - w / 2, y - 0.002, zz - h / 2, cx + w / 2, y, zz + h / 2, M[m], sides="-y", top=False)
            k += 1


def _leds(mb, M, x0, z, y, n, m="led_g", step=0.012):
    for i in range(n):
        x = x0 + i * step
        mb.box(x - 0.002, y - 0.002, z - 0.002, x + 0.002, y, z + 0.002, M[m], sides="-y", top=False)


def rack_unit(mb, M, z0, nU, depth, body="dev_g", face=None, ears=True):
    """Badan perangkat rack nU di atas z0; return (y_front, z_top). Pivot di tengah-bawah tapak."""
    h = nU * U
    y0 = -depth / 2
    mb.box(-W19 / 2, y0, z0, W19 / 2, depth / 2, z0 + h, M[body], bottom=True)
    mb.box(-W19 / 2 + 0.004, y0 - 0.003, z0 + 0.003, W19 / 2 - 0.004, y0, z0 + h - 0.003, M[face or body], sides="-y", top=False)
    if ears:
        for s in (-1, 1):
            xa, xb = sorted((s * W19 / 2, s * WEAR / 2))
            mb.box(xa, y0 - 0.003, z0 + 0.002, xb, y0 + 0.002, z0 + h - 0.002, M[body])
    return y0 - 0.003, z0 + h


def _fin(mb, coll, name, sockets=None, meta=None, dims=None):
    ob, col = K.fin(mb, coll, name, dims=dims)
    return dict(visual=ob, collider=col, sockets=sockets or {}, meta=meta or {})


# ================================================================ OLT (NET-006, L1..L5)
OLT = {1: (1, 4, 0.25), 2: (1, 8, 0.30), 3: (1, 16, 0.40), 4: (2, 32, 0.45)}


def olt(coll, level):
    M = M_()
    mb = C.MB("olt", tex_m=0.5)
    if level <= 4:
        nU, pon, depth = OLT[level]
        yf, zt = rack_unit(mb, M, 0, nU, depth, body="dev_g", face="dev_k")
        rows = 2 if pon > 16 else 1
        zc = zt - U * 0.5 if rows == 1 else zt - U * 0.6
        _ports(mb, M, -0.17, 0.08, zc + (0.009 if rows == 2 else 0), yf, pon, m="sfp", rows=rows)
        _ports(mb, M, 0.10, 0.18, zc, yf, 4, m="port")                                  # uplink
        _leds(mb, M, -0.205, zt - 0.012, yf, 3)
        meta = {"pon_ports": pon, "rack_units": nU, "depth_m": depth}
        name_lv = {1: "4 port", 2: "8 port", 3: "16 port", 4: "32 port"}[level]
    else:
        # chassis modular 10U: 8 kartu PON vertikal x 16 port, 2 kartu kontrol, baki kipas, 2 PSU
        nU, depth = 10, 0.55
        yf, zt = rack_unit(mb, M, 0, nU, depth, body="dev_g", face="dev_k")
        cw = 0.36 / 10
        for i in range(10):
            x = -0.18 + i * cw
            ctrl = i in (4, 5)
            mb.box(x + 0.002, yf - 0.006, 0.07, x + cw - 0.002, yf, zt - 0.06, M["dev_g" if ctrl else "dev_k"], sides="-y-x+x", top=True)
            if not ctrl:
                for k in range(16):
                    zz = zt - 0.08 - k * 0.018
                    mb.box(x + cw / 2 - 0.006, yf - 0.008, zz - 0.006, x + cw / 2 + 0.006, yf - 0.006, zz + 0.006, M["sfp"], sides="-y", top=False)
            _leds(mb, M, x + cw / 2, zt - 0.068, yf - 0.006, 1, m="led_g" if not ctrl else "led_b")
        mb.box(-0.2, yf - 0.006, 0.01, 0.2, yf, 0.06, M["dev_g"], sides="-y", top=False)                     # baki kipas
        for i in range(8):
            mb.cyl(0.018, 0, 0.002, M["port"], seg=8, M=Matrix.Translation((-0.175 + i * 0.05, yf - 0.007, 0.035)) @ Matrix.Rotation(math.pi / 2, 4, "X"), top=True, smooth=False)
        meta = {"pon_ports": 128, "rack_units": nU, "depth_m": depth, "line_cards": 8, "control_cards": 2}
        name_lv = "modular chassis"
    meta["upgrade_family"] = "OLT"
    meta["tier"] = "L%d %s" % (level, name_lv)
    return _fin(mb, coll, "olt", sockets={"rack_mount": (0, 0, 0), "uplink": (0.14, -0.2, 0.02)}, meta=meta)


# ================================================================ ROUTER (NET-008, L1..L5)
def router(coll, level):
    M = M_()
    mb = C.MB("router", tex_m=0.5)
    if level == 1:         # SOHO: router desktop putih + 4 antena
        w, d, h = 0.22, 0.15, 0.035
        mb.box(-w / 2, -d / 2, 0.006, w / 2, d / 2, h, M["dev_w"], bottom=True)
        for x in (-0.08, 0.08):
            for y in (-0.05, 0.05):
                mb.box(x - 0.01, y - 0.01, 0, x + 0.01, y + 0.01, 0.006, M["dev_k"])           # kaki karet
        for i, x in enumerate((-0.09, -0.03, 0.03, 0.09)):
            mb.box(x - 0.006, d / 2 - 0.004, h - 0.01, x + 0.006, d / 2 + 0.01, h, M["dev_w"])
            mb.box(x - 0.006, d / 2 + 0.002, h, x + 0.006, d / 2 + 0.01, h + 0.16, M["dev_w"], bottom=True)
        _leds(mb, M, -0.05, h - 0.008, -d / 2, 6, m="led_b", step=0.018)
        _ports(mb, M, -0.08, 0.08, 0.02, d / 2 + 0.002, 5)
        meta = {"form": "desktop SOHO, 4 antena WiFi", "size_m": [w, d, h]}
    elif level == 2:       # SMB: desktop logam hitam, 8 RJ45 + 2 SFP
        w, d, h = 0.33, 0.2, 0.045
        mb.box(-w / 2, -d / 2, 0.005, w / 2, d / 2, h, M["dev_k"], bottom=True)
        mb.box(-w / 2, -d / 2 - 0.002, 0.008, w / 2, -d / 2, h - 0.003, M["dev_g"], sides="-y", top=False)
        _ports(mb, M, -0.12, 0.08, 0.025, -d / 2 - 0.002, 8)
        _ports(mb, M, 0.09, 0.14, 0.025, -d / 2 - 0.002, 2, m="sfp")
        _leds(mb, M, -0.15, 0.036, -d / 2 - 0.002, 2)
        meta = {"form": "desktop SMB, 8x RJ45 + 2x SFP", "size_m": [w, d, h]}
    elif level == 3:       # Enterprise 1U
        yf, zt = rack_unit(mb, M, 0, 1, 0.42, body="dev_g", face="dev_k")
        _ports(mb, M, -0.15, 0.05, zt - U / 2, yf, 8)
        _ports(mb, M, 0.07, 0.17, zt - U / 2, yf, 4, m="sfp")
        _leds(mb, M, -0.2, zt - 0.012, yf, 3)
        meta = {"form": "rack 1U enterprise, 8x RJ45 + 4x SFP+", "rack_units": 1}
    else:                  # Core 4U / Backbone 16U: chassis dengan kartu horizontal
        nU, cards = (4, 3) if level == 4 else (16, 10)
        yf, zt = rack_unit(mb, M, 0, nU, 0.6 if level == 4 else 0.75, body="dev_g", face="dev_k")
        ch = (zt - 0.05) / cards
        for i in range(cards):
            z0 = 0.03 + i * ch
            ctrl = level == 5 and i in (4, 5)
            mb.box(-0.2, yf - 0.006, z0 + 0.003, 0.2, yf, z0 + ch - 0.003, M["dev_g" if ctrl else "dev_k"], sides="-y+z", top=True)
            if not ctrl:
                _ports(mb, M, -0.16, 0.16, z0 + ch / 2, yf - 0.006, 12 if level == 4 else 16, m="sfp")
            _leds(mb, M, -0.19, z0 + ch / 2, yf - 0.006, 1, m="led_b" if ctrl else "led_g")
        if level == 5:     # kipas atas
            mb.box(-0.2, yf - 0.006, zt - 0.045, 0.2, yf, zt - 0.005, M["dev_g"], sides="-y", top=False)
        meta = {"form": ("chassis core 4U, 3 line card" if level == 4 else "chassis backbone 16U, 8 line card + 2 RP"), "rack_units": nU}
    meta["upgrade_family"] = "ROUTER"
    meta["tier"] = "L%d %s" % (level, ["SOHO", "SMB", "Enterprise", "Core", "Backbone"][level - 1])
    return _fin(mb, coll, "router", sockets={"wan": (0, 0.1, 0.02)}, meta=meta)


# ================================================================ SWITCH (NET-010) & ONT (NET-009)
def switch(coll):
    M = M_()
    mb = C.MB("switch", tex_m=0.5)
    yf, zt = rack_unit(mb, M, 0, 1, 0.3, body="dev_g", face="dev_k")
    _ports(mb, M, -0.18, 0.11, zt - U / 2, yf, 24, rows=2, gap_z=0.016)
    _ports(mb, M, 0.13, 0.19, zt - U / 2, yf, 4, m="sfp")
    _leds(mb, M, -0.205, zt - 0.01, yf, 2)
    return _fin(mb, coll, "switch", meta={"form": "rack 1U, 24x RJ45 + 4x SFP", "rack_units": 1})


def ont(coll):
    M = M_()
    mb = C.MB("ont", tex_m=0.3)
    w, d, h = 0.18, 0.12, 0.032
    mb.box(-w / 2, -d / 2, 0.004, w / 2, d / 2, h, M["dev_w"], bottom=True)
    mb.box(-w / 2 + 0.01, -d / 2 + 0.01, h, w / 2 - 0.01, d / 2 - 0.01, h + 0.002, M["dev_w"], sides="")
    for x in (-0.06, 0.06):
        mb.box(x - 0.005, d / 2 - 0.002, h - 0.012, x + 0.005, d / 2 + 0.008, h + 0.13, M["dev_w"], bottom=True)   # antena
    _leds(mb, M, -0.06, h - 0.01, -d / 2, 6, step=0.022)
    _ports(mb, M, -0.05, 0.05, 0.018, d / 2 + 0.001, 4)
    # kabel patch fiber kuning keluar dari belakang
    pts = [Vector((0.07, d / 2, 0.018)), Vector((0.075, d / 2 + 0.05, 0.012)), Vector((0.09, d / 2 + 0.12, 0.004)), Vector((0.13, d / 2 + 0.2, 0.004))]
    for a, b in zip(pts, pts[1:]):
        K.limb(mb, a, b, 0.0025, 0.0025, M["fiber_y"], seg=4)
    return _fin(mb, coll, "ont", sockets={"fiber_in": (0.07, d / 2, 0.018)}, meta={"form": "ONT GPON + WiFi, 4x LAN", "size_m": [w, d, h]})


# ================================================================ RACK JARINGAN (NET-007)
def network_rack(coll):
    M = M_()
    mb = C.MB("rack", tex_m=1.0)
    w, d, h = 0.6, 1.0, 2.0
    t = 0.02
    mb.box(-w / 2, -d / 2, 0, w / 2, d / 2, 0.1, M["rack"], bottom=True)                         # plinth
    mb.box(-w / 2, -d / 2, h - 0.05, w / 2, d / 2, h, M["rack"])                                   # atap
    for s in (-1, 1):
        xa, xb = sorted((s * w / 2, s * (w / 2 - t)))
        mb.box(xa, -d / 2, 0.1, xb, d / 2, h - 0.05, M["rack"])                                      # panel samping
    mb.box(-w / 2 + t, d / 2 - t, 0.1, w / 2 - t, d / 2, h - 0.05, M["rack"], sides="-y+y")          # belakang
    for s in (-1, 1):                                                                                 # rel depan 19"
        x = s * WEAR / 2
        mb.box(x - 0.012 * s - 0.01, -d / 2 + 0.06, 0.1, x - 0.012 * s + 0.01, -d / 2 + 0.08, h - 0.05, M["galv"])
    # isi rack (dari atas): patch panel, switch, OLT 8 port, router enterprise, ODF 2U, UPS 3U
    T = lambda z: Matrix.Translation((0, -d / 2 + 0.07 + 0.2, z))
    mbk = mb
    def dev(z, nU, depth, body, face):
        yf, zt = rack_unit_t(mbk, M, z, nU, depth, body, face, T(0))
        return yf, zt
    zs = h - 0.12
    items = [(1, 0.12, "dev_k", "dev_k", "patch"), (1, 0.3, "dev_g", "dev_k", "switch"), (1, 0.3, "dev_g", "dev_k", "olt"),
             (1, 0.4, "dev_g", "dev_k", "router"), (2, 0.25, "dev_w", "dev_w", "odf")]
    z = zs
    for nU, depth, body, face, kind in items:
        z -= nU * U + 0.01
        yf, zt = rack_unit_t(mb, M, z, nU, depth, body, face, Matrix.Translation((0, -d / 2 + 0.07 + depth / 2, 0)))
        if kind in ("patch", "switch"):
            _ports(mb, M, -0.18, 0.18, zt - U / 2, yf, 24, rows=2 if kind == "switch" else 1, gap_z=0.016)
        elif kind == "olt":
            _ports(mb, M, -0.17, 0.08, zt - U / 2, yf, 8, m="sfp")
            _leds(mb, M, -0.205, zt - 0.012, yf, 3)
        elif kind == "router":
            _ports(mb, M, -0.15, 0.17, zt - U / 2, yf, 10)
        else:
            _ports(mb, M, -0.18, 0.18, zt - U, yf, 12, m="fiber_b")
        z -= 0.0
    # patch cord kuning dari ODF ke OLT di depan
    zo, zl = zs - 5 * U - 0.05, zs - 3 * U - 0.03
    yfr = -d / 2 + 0.06
    for i, x in enumerate((-0.12, -0.06, 0.0)):
        pts = [Vector((x, yfr, zo)), Vector((x + 0.02, yfr - 0.05, (zo + zl) / 2)), Vector((x - 0.05, yfr, zl))]
        for a, b in zip(pts, pts[1:]):
            K.limb(mb, a, b, 0.003, 0.003, M["fiber_y"], seg=4)
    # UPS 3U di bawah
    yf, zt = rack_unit_t(mb, M, 0.12, 3, 0.6, "dev_k", "dev_k", Matrix.Translation((0, -d / 2 + 0.07 + 0.3, 0)))
    mb.box(-0.1, yf - 0.002, zt - 0.08, 0.05, yf, zt - 0.03, M["glass_t"], sides="-y", top=False)
    _leds(mb, M, 0.08, zt - 0.05, yf, 3)
    # kipas atap
    for x in (-0.12, 0.12):
        mb.cyl(0.07, h, h + 0.004, M["port"], seg=10, M=Matrix.Translation((x, 0, 0)), top=True, smooth=False)
    return _fin(mb, coll, "rack", sockets={"front": (0, -d / 2 - 0.8, 0), "cable_entry": (0, 0.2, h)},
                meta={"form": "rack 42U 600x1000 mm, terbuka depan, isi: patch panel, switch, OLT 8 port, router, ODF, UPS"})


def rack_unit_t(mb, M, z0, nU, depth, body, face, T):
    """rack_unit dengan transform tambahan (untuk isi rack)."""
    h = nU * U
    y0 = -depth / 2
    mb.box(-W19 / 2, y0, z0, W19 / 2, depth / 2, z0 + h, M[body], T, bottom=True)
    mb.box(-W19 / 2 + 0.004, y0 - 0.003, z0 + 0.003, W19 / 2 - 0.004, y0, z0 + h - 0.003, M[face], T, sides="-y", top=False)
    for s in (-1, 1):
        xa, xb = sorted((s * W19 / 2, s * WEAR / 2))
        mb.box(xa, y0 - 0.003, z0 + 0.002, xb, y0 + 0.002, z0 + h - 0.002, M[body], T)
    return (T @ Vector((0, y0 - 0.003, 0))).y, z0 + h


# ================================================================ TIANG FIBER (NET-001) & ODC (NET-005)
def fiber_pole(coll):
    M = M_()
    mb = C.MB("fiber_pole", tex_m=2.0)
    H = 7.0
    mb.box(-0.28, -0.28, 0, 0.28, 0.28, 0.22, M["concrete"])
    mb.cyl(0.13, 0.2, H, M["concrete"], seg=10, r_top=0.085)
    mb.cyl(0.135, 1.6, 1.9, M["warn"], seg=10, top=False, r_top=0.133)                          # cincin cat kuning
    # braket dead-end (2 arah) + klem suspensi
    for s in (-1, 1):
        K.limb(mb, (0, 0, H - 0.4), (s * 0.28, 0, H - 0.4), 0.02, 0.02, M["galv"])
        mb.cyl(0.035, H - 0.45, H - 0.35, M["galv"], seg=6, M=Matrix.Translation((s * 0.3, 0, 0)), top=True, bottom=True)
    for z in (H - 0.45, H - 0.35, 5.4, 2.4):
        mb.cyl(0.098 + 0.0 * z, z, z + 0.04, M["dark"], seg=10, top=False)
    # kabel fiber tersambung ke kiri/kanan (potongan 1.5 m) + slack loop
    for s in (-1, 1):
        pts = [Vector((s * (0.3 + 1.5 * t), 0, H - 0.4 - 0.12 * math.sin(math.pi * t * 0.5))) for t in (0, 0.33, 0.66, 1.0)]
        for a, b in zip(pts, pts[1:]):
            K.limb(mb, a, b, 0.009, 0.009, M["cable"], seg=4)
    pts = [Vector((0.3 * math.cos(t), -0.17 + 0.3 * math.sin(t) * 0.45, 5.7 + 0.3 * math.sin(t))) for t in [2 * math.pi * k / 10 for k in range(11)]]
    for a, b in zip(pts, pts[1:]):
        K.limb(mb, a, b, 0.016, 0.016, M["cable"], seg=4)
    K.limb(mb, (0.0, -0.12, 5.42), (0.0, -0.1, H - 0.45), 0.012, 0.012, M["cable"], seg=4)
    mb.box(-0.09, -0.13, 2.6, 0.09, -0.125, 2.85, M["label"], sides="-y", top=False)                 # plat nomor tiang
    return _fin(mb, coll, "fiber_pole", dims=(0.56, 0.56, H),
                sockets={"cable_a": (-0.3, 0, H - 0.4), "cable_b": (0.3, 0, H - 0.4)},
                meta={"height_m": H, "note": "tiang beton 7 m khusus kabel FO (tanpa ODP); kabel span ke tiang berikut = aset fiber_cable"})


def odc(coll):
    M = M_()
    mb = C.MB("odc", tex_m=1.0)
    w, d, h = 1.1, 0.5, 1.5
    mb.box(-w / 2 - 0.15, -d / 2 - 0.15, 0, w / 2 + 0.15, d / 2 + 0.15, 0.25, M["concrete"])
    z0 = 0.25
    mb.box(-w / 2, -d / 2, z0, w / 2, d / 2, z0 + h, M["odc"])
    mb.box(-w / 2 - 0.03, -d / 2 - 0.03, z0 + h, w / 2 + 0.03, d / 2 + 0.03, z0 + h + 0.05, M["odc"], bottom=True)   # topi
    for s in (-1, 1):                                                                                                # 2 pintu
        xa, xb = sorted((s * 0.01, s * (w / 2 - 0.03)))
        mb.box(xa, -d / 2 - 0.012, z0 + 0.05, xb, -d / 2, z0 + h - 0.05, M["odc"], sides="-y+x-x", top=True)
        mb.box(s * 0.05 - 0.012, -d / 2 - 0.03, z0 + 0.7, s * 0.05 + 0.012, -d / 2 - 0.012, z0 + 0.86, M["dark"])  # gagang
        for k in range(5):                                                                                           # kisi ventilasi
            zz = z0 + h - 0.2 - k * 0.04
            mb.box(min(s * 0.15, s * 0.45), -d / 2 - 0.016, zz, max(s * 0.15, s * 0.45), -d / 2 - 0.012, zz + 0.015, M["dev_g"], sides="-y", top=True)
    mb.box(-0.25, -d / 2 - 0.014, z0 + 0.95, -0.07, -d / 2 - 0.012, z0 + 1.08, M["label"], sides="-y", top=False)
    mb.box(0.07, -d / 2 - 0.014, z0 + 0.95, 0.22, -d / 2 - 0.012, z0 + 1.08, M["warn"], sides="-y", top=False)
    for x in (-0.3, 0.0, 0.3):                                                                                       # pipa kabel ke tanah
        mb.cyl(0.05, 0, 0.27, M["dark"], seg=8, M=Matrix.Translation((x, d / 2 + 0.08, 0)), top=True)
    return _fin(mb, coll, "odc", sockets={"front": (0, -d / 2 - 0.9, 0), "feeder": (0, d / 2 + 0.08, 0)},
                meta={"form": "ODC kabinet luar ruang 2 pintu di atas pondasi beton", "size_m": [w, d, h]})


# ================================================================ KABEL FIBER (NET-011)
def fiber_cable(coll, span=10.0, sag=0.35, z=6.6):
    M = M_()
    mb = C.MB("fiber_cable", tex_m=1.0)
    n = 16
    pts = [Vector((-span / 2 + span * i / n, 0, z - sag * (1 - (2 * i / n - 1) ** 2))) for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]):
        K.limb(mb, a, b, 0.008, 0.008, M["cable"], seg=5)
    # klem dead-end di kedua ujung + penanda kabel (tag) di tengah
    for s in (-1, 1):
        mb.cyl(0.02, 0, 0.12, M["galv"], seg=6, M=Matrix.Translation((s * span / 2, 0, z)) @ Matrix.Rotation(-s * math.pi / 2, 4, "Y"), top=True, bottom=True)
    mb.box(-0.04, -0.004, z - sag - 0.09, 0.04, 0.004, z - sag - 0.01, M["warn"])
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    return dict(visual=ob, collider=None, sockets={"anchor_a": (-span / 2, 0, z), "anchor_b": (span / 2, 0, z)},
                meta={"span_m": span, "sag_m": sag, "anchor_height_m": z,
                      "note": "pivot di tanah di tengah bentang; game boleh men-skala sumbu X untuk bentang lain atau menggambar kabel prosedural dari dua socket"})


# ================================================================ GULUNGAN KABEL (NET-017) & TOOLBOX (NET-018)
def cable_spool(coll):
    M = M_()
    mb = C.MB("spool", tex_m=0.5)
    R, r, w = 0.45, 0.2, 0.55
    RX = Matrix.Rotation(math.pi / 2, 4, "Y")
    for s in (-1, 1):                                               # piringan kayu (berdiri, poros sumbu X)
        x0 = s * w / 2
        mb.cyl(R, 0, 0.04, M["wood_sp"], seg=20, M=Matrix.Translation((x0 - (0.04 if s > 0 else 0), 0, R)) @ RX, top=True, bottom=True, smooth=False)
    mb.cyl(0.36, 0, w - 0.02, M["cable"], seg=20, M=Matrix.Translation((-w / 2 + 0.04 - 0.0, 0, R)) @ RX, top=False, smooth=True)   # lilitan kabel
    for s in (-1, 1):
        mb.cyl(0.06, 0, 0.01, M["galv"], seg=10, M=Matrix.Translation((s * (w / 2 + 0.005), 0, R)) @ RX, top=True, bottom=True, smooth=False)
    # ujung kabel lepas menjulur ke tanah
    pts = [Vector((0.1, -0.36, R)), Vector((0.12, -0.5, 0.25)), Vector((0.15, -0.65, 0.02)), Vector((0.2, -1.0, 0.012))]
    for a, b in zip(pts, pts[1:]):
        K.limb(mb, a, b, 0.012, 0.012, M["cable"], seg=5)
    mb.box(-0.06, -0.37, R + 0.18, 0.06, -0.33, R + 0.26, M["warn"], sides="-y")                         # label
    return _fin(mb, coll, "spool", meta={"form": "haspel kayu kabel FO d=0.9 m", "carry": "dua orang / didorong"})


def toolbox(coll):
    M = M_()
    mb = C.MB("toolbox", tex_m=0.3)
    w, d, h = 0.46, 0.22, 0.2
    mb.box(-w / 2, -d / 2, 0, w / 2, d / 2, h, M["tool_r"], bottom=True)
    mb.box(-w / 2 - 0.004, -d / 2 - 0.004, h - 0.012, w / 2 + 0.004, d / 2 + 0.004, h, M["tool_k"], top=False)   # bibir tutup
    mb.box(-w / 2 + 0.01, -d / 2 + 0.01, h, w / 2 - 0.01, d / 2 - 0.01, h + 0.035, M["tool_r"])                  # tutup
    for x in (-0.1, 0.1):
        mb.box(x - 0.01, -0.012, h + 0.035, x + 0.01, 0.012, h + 0.09, M["tool_k"])
    mb.box(-0.11, -0.014, h + 0.08, 0.11, 0.014, h + 0.1, M["tool_k"], bottom=True)                              # gagang
    for x in (-0.18, 0.18):
        mb.box(x - 0.02, -d / 2 - 0.012, h - 0.05, x + 0.02, -d / 2, h - 0.01, M["steel"], sides="-y+x-x")       # kancing
    return _fin(mb, coll, "toolbox", sockets={"hand": (0, 0, h + 0.09)}, meta={"form": "toolbox logam merah", "size_m": [w, d, h + 0.1]})
