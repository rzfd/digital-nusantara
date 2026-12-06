"""Batch 11: bisnis P2 + e-commerce P2 (diminta user 2026-12-06 "gas bikin semuanya").
Hotel, rumah sakit, kantor pusat bank, kantor e-commerce, gedung kantor modular; famili WAREHOUSE (gudang kecil -> hub
nasional), rak gudang, conveyor, kardus paket, forklift, loading dock, loket pengiriman, scanner genggam.
Menghadap -Y, pivot tengah bawah. Semua merek fiktif (NUSA ...), tanpa logo/QR asli."""
import math, random
import numpy as np
import bpy
from mathutils import Matrix, Vector
import common as C
import build_rumah as BR
import dn_kits_env_p1 as E
import dn_kits_p1_biz as BZ
import dn_kits_p1_dc as DC

RX90 = Matrix.Rotation(math.radians(90), 4, "X")
RZ90 = Matrix.Rotation(math.radians(90), 4, "Z")
_M = {}


def mats():
    if _M:
        return _M
    M = _M
    M.update(DC.mats())
    g = C.material
    M["teal"] = g("M_paint_teal_hospital", "#2f7f7a", 0.5)
    M["orange"] = g("M_paint_orange_ecom", "#d9772e", 0.5)
    M["beam_o"] = g("M_rack_beam_orange", "#d9772e", 0.5)
    M["upright_b"] = g("M_rack_upright_blue", "#2b5f9e", 0.5)
    M["fork_y"] = g("M_forklift_yellow", "#e0a92a", 0.5)
    M["tape"] = g("M_parcel_tape", "#c9a35a", 0.5)
    M["label"] = g("M_parcel_label", "#f1efe8", 0.6)
    M["belt"] = g("M_conveyor_belt", "#262626", 0.85)
    M["granite"] = g("M_granite_dark", "#4a4744", 0.35, image=C.tex_noise("T_granite", "#4a4744", amount=0.12, seed=31, blur=1))
    M["water"] = g("M_fountain_water", "#5f8fa6", 0.08)
    M["foam"] = g("M_dock_shelter_foam", "#1d1d1f", 0.9)
    M["cream"] = M["wall_c"]
    return M


def txt(mb, text, size, m, T):
    E.txt(mb, text, size, m, T)


def finish(mb, coll, name, dims=None, pad=0.0):
    return BZ.finish(mb, coll, name, dims=dims, pad=pad)


def F_side(side, cx, cy, w, d):
    return Matrix.Translation((cx, cy, 0)) @ BR.facade_M(side, w, d)


def sign_front(mb, M, cx, y, z, w, h, text, size, bg, fg, depth=0.15):
    mb.box(cx - w / 2, y - depth, z, cx + w / 2, y, z + h, bg, sides="-y+x-x")
    txt(mb, text, size, fg, Matrix.Translation((cx, y - depth - 0.006, z + h / 2 - size * 0.35)) @ RX90)


def roof_sign(mb, M, cx, cy, z, w, h, text, size, bg, fg):
    """Papan nama di atap dengan rangka baja (menghadap -Y)."""
    for sx in (-1, 1):
        mb.box(cx + sx * (w / 2 - 0.4) - 0.08, cy - 0.08, z, cx + sx * (w / 2 - 0.4) + 0.08, cy + 0.6, z + 1.0, M["steel"])
    mb.box(cx - w / 2, cy - 0.15, z + 1.0, cx + w / 2, cy, z + 1.0 + h, bg, sides="-y+x-x+y")
    txt(mb, text, size, fg, Matrix.Translation((cx, cy - 0.156, z + 1.0 + h / 2 - size * 0.35)) @ RX90)


def block(mb, M, x0, y0, x1, y1, z0, floors, fh, style="ribbon", m_wall=None, roof=True, fin_step=1.6, m_fin=None, par=0.8):
    """Blok bangunan bertingkat. style: ribbon (pita kaca per lantai), curtain (tirai kaca + sirip), punch (jendela satuan)."""
    mw = m_wall or M["wall_w"]
    z1 = z0 + floors * fh
    if style == "curtain":
        mb.box(x0, y0, z0, x1, y1, z1, M["glass_m"], top=False)
        for f in range(1, floors):
            z = z0 + f * fh
            mb.box(x0 - 0.05, y0 - 0.05, z - 0.12, x1 + 0.05, y1 + 0.05, z + 0.12, M["alu"], top=False)
    else:
        mb.box(x0, y0, z0, x1, y1, z1, mw, top=False)
    if style == "ribbon":
        for f in range(floors):
            z = z0 + f * fh
            mb.box(x0 - 0.04, y0 - 0.04, z + 0.95, x1 + 0.04, y1 + 0.04, z + fh - 0.45, M["glass_m"], top=False)
    if style in ("ribbon", "curtain") and fin_step:
        mf = m_fin or M["alu"]
        for x in np.arange(x0 + fin_step, x1 - 0.2, fin_step):
            mb.box(x - 0.04, y0 - 0.12, z0, x + 0.04, y0 - 0.04, z1, mf, sides="-y+x-x")
            mb.box(x - 0.04, y1 + 0.04, z0, x + 0.04, y1 + 0.12, z1, mf, sides="+y+x-x")
        for y in np.arange(y0 + fin_step, y1 - 0.2, fin_step):
            mb.box(x1 + 0.04, y - 0.04, z0, x1 + 0.12, y + 0.04, z1, mf, sides="+x-y+y")
            mb.box(x0 - 0.12, y - 0.04, z0, x0 - 0.04, y + 0.04, z1, mf, sides="-x-y+y")
    if roof:
        BZ.flat_roof(mb, M, x0, y0, x1, y1, z1, par=par)
    return z1


def punch_windows(mb, M, x0, y0, x1, y1, z0, floors, fh, bay=3.2, ww=1.6, wh=1.5, sides=("front", "right", "back", "left")):
    w, d = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for side in sides:
        L = w if side in ("front", "back") else d
        F = F_side(side, cx, cy, w, d)
        n = max(1, int(L / bay))
        for k in range(n):
            u = -L / 2 + (k + 0.5) * L / n
            for f in range(floors):
                z = z0 + f * fh + 0.9
                mb.box(u - ww / 2, -0.06, z, u + ww / 2, -0.02, z + wh, M["glass_m"], F, sides="-y+x-x", top=False)
                mb.box(u - ww / 2 - 0.08, -0.12, z - 0.1, u + ww / 2 + 0.08, -0.0, z - 0.02, M["alu"], F, sides="-y+x-x")


def base_plot(mb, M, x0, y0, x1, y1):
    mb.box(x0, y0, 0, x1, y1, 0.12, M["concrete"])


def palm_pot(mb, M, x, y, s=1.0, seed=0):
    BZ.plant(mb, M, x, y, s=s, seed=seed)


# ================================================================== BIZ-006 hotel
def hotel(coll):
    M = mats()
    w, d, floors, fh = 22.0, 14.0, 7, 3.2
    mb = C.MB("hotel", tex_m=3.0)
    x0, y0, x1, y1 = -w / 2, -d / 2, w / 2, d / 2
    base_plot(mb, M, x0 - 3, y0 - 9, x1 + 3, y1 + 2)
    # lantai dasar: lobi kaca
    mb.box(x0, y0, 0.12, x1, y1, 4.2, M["wall_c"], top=False)
    F = F_side("front", 0, 0, w, d)
    BZ.storefront(mb, M, F, -7.0, 7.0, 0.12, 3.6, step=1.75, door=(0.0, 2.0))
    # lantai kamar
    z = block(mb, M, x0, y0, x1, y1, 4.2, floors - 1, fh, style="punch", m_wall=M["wall_c"], par=0.9)
    punch_windows(mb, M, x0, y0, x1, y1, 4.2, floors - 1, fh, bay=3.6, ww=2.0, wh=1.7, sides=("right", "back", "left"))
    # fasad depan: balkon per kamar
    n = 6
    for k in range(n):
        u = -w / 2 + (k + 0.5) * w / n
        for f in range(floors - 1):
            zf = 4.2 + f * fh
            mb.box(u - 1.2, y0 - 0.06, zf + 0.25, u + 1.2, y0 - 0.02, zf + 2.6, M["glass_m"], sides="-y+x-x", top=False)
            mb.box(u - 1.45, y0 - 1.0, zf + 0.02, u + 1.45, y0, zf + 0.2, M["slab"], bottom=True)
            mb.box(u - 1.45, y0 - 1.0, zf + 0.2, u + 1.45, y0 - 0.95, zf + 1.1, M["glass_p"], sides="-y+x-x", top=True)
    for k in range(n + 1):
        u = -w / 2 + k * w / n
        mb.box(u - 0.12, y0 - 1.05, 4.2, u + 0.12, y0, z, M["wall_w"], sides="-y+x-x")
    # kanopi porte-cochere + nama
    mb.box(-4.5, y0 - 6.0, 4.0, 4.5, y0, 4.35, M["slab"], bottom=True)
    for sx in (-1, 1):
        mb.cyl(0.2, 0.12, 4.0, M["wall_w"], seg=10, M=Matrix.Translation((sx * 3.8, y0 - 5.4, 0)), top=False)
    sign_front(mb, M, 0, y0 - 6.0, 4.35, 8.0, 0.7, "HOTEL NUSA INDAH", 0.42, M["gold"], M["navy"], depth=0.1)
    mb.box(-6.0, y0 - 8.5, 0.12, 6.0, y0 - 0.5, 0.14, M["asph_lot"])
    roof_sign(mb, M, 0, y0 + 1.0, z + 0.15, 12.0, 1.4, "NUSA INDAH", 0.9, M["navy"], M["gold"])
    for k in range(3):                                      # tangki air & AC atap
        mb.cyl(0.6, z + 0.15, z + 1.7, M["cool_w"], seg=12, M=Matrix.Translation((x1 - 2.0 - k * 1.6, y1 - 1.8, 0)), top=True)
    for k in range(4):
        palm_pot(mb, M, x0 - 1.5, y0 - 0.5 - k * 1.6, s=1.2, seed=k)
    ob, col = finish(mb, coll, "hotel")
    return dict(visual=ob, collider=col, sockets={"door": (0.0, y0 - 1.0, 0.0), "dropoff": (0.0, y0 - 4.5, 0.0), "fiber": (x1 - 0.3, y0 + 0.3, z)},
                meta={"floors": floors, "rooms_hint": (floors - 1) * 12, "brand": "fiktif (HOTEL NUSA INDAH)"})


# ================================================================== BIZ-007 rumah sakit
def hospital(coll):
    M = mats()
    w, d, floors, fh = 32.0, 16.0, 4, 3.8
    mb = C.MB("hospital", tex_m=3.0)
    x0, y0, x1, y1 = -w / 2, -d / 2, w / 2, d / 2
    base_plot(mb, M, x0 - 3, y0 - 10, x1 + 13, y1 + 2)
    z = block(mb, M, x0, y0, x1, y1, 0.12, floors, fh, style="ribbon", fin_step=3.2)
    mb.box(x0 - 0.06, y0 - 0.06, z - 1.1, x1 + 0.06, y1 + 0.06, z - 0.55, M["teal"], top=False)
    # lobi utama + kanopi
    mb.box(-5.0, y0 - 5.5, 4.0, 5.0, y0, 4.35, M["slab"], bottom=True)
    for sx in (-1, 1):
        mb.box(sx * 4.5 - 0.2, y0 - 5.2, 0.12, sx * 4.5 + 0.2, y0 - 4.8, 4.0, M["wall_w"])
    sign_front(mb, M, 0, y0 - 5.5, 4.35, 9.5, 0.75, "RS NUSANTARA SEHAT", 0.42, M["teal"], M["text_w"], depth=0.1)
    # salib merah di atap
    cx, cy, cz = x0 + 4.0, y0 + 1.2, z + 0.15
    for sx in (-1, 1):
        mb.box(cx + sx * 1.0 - 0.08, cy - 0.08, cz, cx + sx * 1.0 + 0.08, cy + 0.5, cz + 1.0, M["steel"])
    mb.box(cx - 1.4, cy - 0.15, cz + 1.0, cx + 1.4, cy, cz + 3.8, M["text_w"], sides="-y+x-x+y")
    mb.box(cx - 0.3, cy - 0.17, cz + 1.4, cx + 0.3, cy - 0.15, cz + 3.4, M["red"], sides="-y")
    mb.box(cx - 1.0, cy - 0.17, cz + 2.1, cx + 1.0, cy - 0.15, cz + 2.7, M["red"], sides="-y")
    # helipad
    T = Matrix.Translation((x1 - 7.0, 0.5, 0))
    mb.cyl(5.0, z + 0.15, z + 0.3, M["dark"], seg=20, M=T, top=True)
    hx, hy = x1 - 7.0, 0.5
    for sx in (-1, 1):
        mb.box(hx + sx * 1.0 - 0.25, hy - 1.6, z + 0.3, hx + sx * 1.0 + 0.25, hy + 1.6, z + 0.32, M["text_w"], sides="")
    mb.box(hx - 1.0, hy - 0.25, z + 0.3, hx + 1.0, hy + 0.25, z + 0.32, M["text_w"], sides="")
    # IGD (sayap 1 lantai di kanan) + teluk ambulans
    gx0, gx1 = x1, x1 + 12.0
    mb.box(gx0, y0 + 1.0, 0.12, gx1, y1 - 2.0, 4.2, M["wall_w"], top=False)
    BZ.flat_roof(mb, M, gx0, y0 + 1.0, gx1, y1 - 2.0, 4.2, par=0.5)
    BZ.storefront(mb, M, F_side("front", (gx0 + gx1) / 2, (y0 + 1.0 + y1 - 2.0) / 2, gx1 - gx0, y1 - 3.0 - y0), -3.0, 3.0, 0.12, 3.0,
                  step=1.5, door=(0.0, 1.8))
    mb.box(gx0 + 1.0, y0 - 6.0, 3.6, gx1 - 0.5, y0 + 1.0, 3.9, M["slab"], bottom=True)
    for xx in (gx0 + 1.5, gx1 - 1.0):
        mb.box(xx - 0.15, y0 - 5.7, 0.12, xx + 0.15, y0 - 5.4, 3.6, M["steel"])
    sign_front(mb, M, (gx0 + gx1) / 2, y0 - 6.0, 3.9, 5.0, 0.8, "IGD 24 JAM", 0.45, M["red"], M["text_w"], depth=0.1)
    mb.box(gx0 + 1.5, y0 - 5.8, 0.12, gx1 - 1.0, y0 - 0.2, 0.13, M["warn"], sides="")
    BZ.parking(mb, M, x0, y0 - 9.5, -6.0, y0 - 6.5, 8)
    ob, col = finish(mb, coll, "hospital")
    return dict(visual=ob, collider=col,
                sockets={"door": (0.0, y0 - 1.0, 0.0), "ambulance_bay": ((gx0 + gx1) / 2, y0 - 3.5, 0.0), "helipad": (hx, hy, z + 0.3),
                         "fiber": (x1 - 0.3, y0 + 0.3, z)},
                meta={"floors": floors, "contract": "B2B rumah sakit: SIMRS, jaringan redundan (fiktif)"})


# ================================================================== BIZ-009 kantor pusat bank
def bank_hq(coll):
    M = mats()
    mb = C.MB("bank_hq", tex_m=3.0)
    pw, pd, ph = 28.0, 22.0, 7.0
    base_plot(mb, M, -pw / 2 - 3, -pd / 2 - 12, pw / 2 + 3, pd / 2 + 2)
    # podium granit 2 lantai
    mb.box(-pw / 2, -pd / 2, 0.12, pw / 2, pd / 2, ph, M["granite"], top=False)
    BZ.storefront(mb, M, F_side("front", 0, 0, pw, pd), -10.0, 10.0, 0.12, 5.5, step=2.0, door=(0.0, 2.4))
    BZ.flat_roof(mb, M, -pw / 2, -pd / 2, pw / 2, pd / 2, ph, par=0.5, m_par=M["granite"])
    # menara kaca 11 lantai
    tw, td = 16.0, 16.0
    z = block(mb, M, -tw / 2, -td / 2 + 1.0, tw / 2, td / 2 + 1.0, ph + 0.15, 11, 3.6, style="curtain", fin_step=2.0, par=1.2)
    # mahkota + nama
    mb.box(-tw / 2 - 0.2, -td / 2 + 0.8, z + 0.15, tw / 2 + 0.2, td / 2 + 1.2, z + 2.6, M["navy"], top=True)
    txt(mb, "BANK NUSA", 1.1, M["gold"], Matrix.Translation((0, -td / 2 + 0.79, z + 0.85)) @ RX90)
    T = Matrix.Translation((tw / 2 + 0.21, 1.0, z + 0.85)) @ RZ90 @ RX90
    txt(mb, "BANK NUSA", 1.1, M["gold"], T)
    # kanopi masuk + tiang bendera + kolam
    mb.box(-6.0, -pd / 2 - 4.5, 5.0, 6.0, -pd / 2, 5.3, M["navy"], bottom=True)
    mb.box(-6.0, -pd / 2 - 4.52, 5.0, 6.0, -pd / 2 - 4.5, 5.3, M["gold"], sides="-y", top=False)
    for k in range(3):
        mb.cyl(0.06, 0.12, 9.0, M["steel"], seg=6, M=Matrix.Translation((-12.0 + k * 1.5, -pd / 2 - 8.0, 0)), top=True)
        mb.box(-12.0 + k * 1.5, -pd / 2 - 8.03, 7.8, -12.0 + k * 1.5 + 1.2, -pd / 2 - 7.97, 8.6, M["flag_r"] if k != 1 else M["navy"], sides="-y+y")
    T = Matrix.Translation((6.0, -pd / 2 - 8.0, 0))
    mb.cyl(3.0, 0.12, 0.6, M["granite"], seg=16, M=T, top=False)
    mb.cyl(2.8, 0.45, 0.5, M["water"], seg=16, M=T, top=True, r_top=2.8)
    mb.cyl(0.25, 0.5, 1.6, M["granite"], seg=8, M=T, top=True)
    ob, col = finish(mb, coll, "bank_hq")
    return dict(visual=ob, collider=col, sockets={"door": (0.0, -pd / 2 - 1.0, 0.0), "fiber": (pw / 2 - 0.3, -pd / 2 + 0.3, ph)},
                meta={"floors": 13, "height_m": round(z + 2.6, 1), "brand": "fiktif (BANK NUSA)"})


# ================================================================== BIZ-011 kantor e-commerce
def ecommerce_office(coll):
    M = mats()
    w, d, floors, fh = 24.0, 14.0, 4, 3.6
    mb = C.MB("ecommerce_office", tex_m=3.0)
    x0, y0, x1, y1 = -w / 2, -d / 2, w / 2, d / 2
    base_plot(mb, M, x0 - 3, y0 - 8, x1 + 9, y1 + 2)
    z = block(mb, M, x0, y0, x1, y1, 0.12, floors, fh, style="ribbon", fin_step=2.0, m_fin=M["orange"])
    BZ.storefront(mb, M, F_side("front", 0, 0, w, d), -8.0, 8.0, 0.12, 3.2, step=2.0, door=(-2.0, 2.0))
    roof_sign(mb, M, -2.0, y0 + 1.0, z + 0.15, 14.0, 1.6, "BELANJA NUSA", 1.0, M["orange"], M["text_w"])
    # titik ambil paket + loker
    px0, px1 = x1 + 0.5, x1 + 8.0
    mb.box(px0, y0 - 1.0, 3.0, px1, y0 + 6.0, 3.2, M["orange"], bottom=True)
    for xx in (px0 + 0.3, px1 - 0.3):
        for yy in (y0 - 0.7, y0 + 5.7):
            mb.box(xx - 0.1, yy - 0.1, 0.12, xx + 0.1, yy + 0.1, 3.0, M["steel"])
    for k in range(4):                                      # loker paket
        lx = px0 + 1.0 + k * 1.2
        mb.box(lx, y0 + 4.6, 0.12, lx + 1.1, y0 + 5.4, 2.1, M["cool_w"])
        for r in range(4):
            mb.box(lx + 0.05, y0 + 4.594, 0.25 + r * 0.45, lx + 1.05, y0 + 4.6, 0.62 + r * 0.45, M["orange"] if (k + r) % 3 == 0 else M["alu"], sides="-y", top=False)
    sign_front(mb, M, (px0 + px1) / 2, y0 - 1.0, 3.2, 5.0, 0.6, "AMBIL PAKET", 0.32, M["navy"], M["text_w"], depth=0.08)
    BZ.parking(mb, M, x0, y0 - 7.0, x0 + 9.0, y0 - 4.0, 6)
    rng = random.Random(3)
    for k in range(6):                                      # motor kurir (sederhana)
        mx = x0 + 11.0 + k * 0.9
        mb.box(mx - 0.15, y0 - 6.5, 0.3, mx + 0.15, y0 - 4.8, 0.85, M["orange"] if k % 2 else M["dark"])
    ob, col = finish(mb, coll, "ecommerce_office")
    return dict(visual=ob, collider=col, sockets={"door": (-2.0, y0 - 1.0, 0.0), "parcel_pickup": ((px0 + px1) / 2, y0 + 2.0, 0.0),
                                                  "fiber": (x1 - 0.3, y0 + 0.3, z)},
                meta={"floors": floors, "brand": "fiktif (BELANJA NUSA)"})


# ================================================================== BIZ-012 gedung kantor modular
def office_modular(coll, floors=5, bays=4):
    """Modul: bay 4.8 m x kedalaman 14 m; lantai 3.6 m; inti tangga/lift masif di kanan; jumlah lantai/bay parametrik."""
    M = mats()
    bay, d, fh = 4.8, 14.0, 3.6
    w = bays * bay
    mb = C.MB("office_modular", tex_m=3.0)
    x0, y0, x1, y1 = -w / 2, -d / 2, w / 2, d / 2
    base_plot(mb, M, x0 - 2, y0 - 6, x1 + 6, y1 + 2)
    mb.box(x0, y0, 0.12, x1, y1, 4.2, M["stone"], top=False)                                  # lantai dasar batu
    BZ.storefront(mb, M, F_side("front", 0, 0, w, d), x0 + 1.0, x1 - 1.0, 0.12, 3.6, step=bay / 2, door=(0.0, 2.0))
    z = block(mb, M, x0, y0, x1, y1, 4.2, floors - 1, fh, style="ribbon", fin_step=bay / 2, m_wall=M["wall_g"])
    # inti tangga/lift
    mb.box(x1, -3.0, 0.12, x1 + 4.0, 3.0, z + 2.5, M["wall_w"])
    mb.box(x1 - 0.1, -3.1, z + 2.5, x1 + 4.1, 3.1, z + 2.7, M["slab"], bottom=True)
    for k in range(floors):
        mb.box(x1 + 1.6, -3.06, 0.9 + k * fh + (0.0 if k == 0 else 0.6), x1 + 2.4, -3.0, 2.4 + k * fh + (0.0 if k == 0 else 0.6), M["glass_m"], sides="-y", top=False)
    sign_front(mb, M, 0, y0, 4.25, 8.0, 0.7, "NUSA OFFICE PARK", 0.4, M["navy"], M["text_w"], depth=0.12)
    for k in range(2):
        DC.chiller(mb, M, x0 + 3.0 + k * 3.0, y1 - 2.0, w=2.2, z=z + 0.15)
    ob, col = finish(mb, coll, "office_modular")
    return dict(visual=ob, collider=col, sockets={"door": (0.0, y0 - 1.0, 0.0), "fiber": (x1 + 0.3, -3.2, 0.5)},
                meta={"module": {"bay_m": bay, "depth_m": d, "floor_h_m": fh, "floors": floors, "bays": bays},
                      "note": "tambah lantai/bay dengan parameter builder office_modular(floors, bays)"})


# ================================================================== famili WAREHOUSE (ECOM-001)
WH = {
    1: dict(w=12.0, d=10.0, h=5.0, docks=1, name="GUDANG NUSA", office=False, solar=0, conveyor=False, yard=8.0),
    2: dict(w=24.0, d=18.0, h=7.0, docks=3, name="GUDANG REGIONAL", office=True, solar=0, conveyor=False, yard=12.0),
    3: dict(w=40.0, d=28.0, h=10.0, docks=6, name="NUSA FULFILLMENT", office=True, solar=0, conveyor=False, yard=18.0),
    4: dict(w=56.0, d=36.0, h=12.0, docks=8, name="NUSA AUTOMATED FC", office=True, solar=3, conveyor=True, yard=22.0),
    5: dict(w=84.0, d=46.0, h=14.0, docks=14, name="NUSA NATIONAL HUB", office=True, solar=4, conveyor=True, yard=26.0),
}


def wh_shell(mb, M, x0, y0, x1, y1, h, rise=None):
    w, d = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    mb.box(x0, y0, 0.12, x1, y1, 1.2, M["wall_g"], top=False)
    mb.box(x0, y0, 1.2, x1, y1, h, M["metal_w"], top=False)
    rz = rise if rise is not None else min(2.5, d * 0.08)
    a, b = w / 2 + 0.4, d / 2 + 0.5
    for sy in (-1, 1):
        mb.face_dir([(cx - a, cy + sy * b, h - 0.1), (cx + a, cy + sy * b, h - 0.1), (cx + a, cy, h + rz), (cx - a, cy, h + rz)], M["metal_roof"], (0, sy, 1))
    for sx in (-1, 1):
        mb.face_dir([(cx + sx * w / 2, y0, h), (cx + sx * w / 2, y1, h), (cx + sx * w / 2, cy, h + rz * (d / 2) / b)], M["metal_w"], (sx, 0, 0))
    mb.box(cx - a, cy - 0.12, h + rz - 0.05, cx + a, cy + 0.12, h + rz + 0.06, M["galv"])
    return rz


def dock_door(mb, M, u, y, w=3.0, h=3.4, z0=1.2, platform=True):
    mb.box(u - w / 2 - 0.25, y - 0.35, z0 - 0.05, u + w / 2 + 0.25, y, z0 + h + 0.3, M["foam"], sides="-y+x-x")    # shelter
    mb.box(u - w / 2, y - 0.38, z0, u + w / 2, y - 0.35, z0 + h, M["roller"], sides="-y")
    for su in (-w / 2 + 0.3, w / 2 - 0.3):
        mb.box(u + su - 0.15, y - 0.55, z0 - 0.45, u + su + 0.15, y - 0.35, z0 - 0.05, M["rubber"], sides="-y+x-x")
    mb.box(u - w / 2 - 0.4, y - 0.36, z0 + h + 0.4, u - w / 2 - 0.2, y - 0.3, z0 + h + 0.55, M["led"], sides="-y")


def fulfillment(coll, level):
    M = mats()
    S = WH[level]
    w, d, h = S["w"], S["d"], S["h"]
    mb = C.MB("fulfillment_l%d" % level, tex_m=4.0)
    x0, y0, x1, y1 = -w / 2, -d / 2, w / 2, d / 2
    base_plot(mb, M, x0 - 2, y0 - S["yard"] - 2, x1 + 2, y1 + (S["yard"] if level == 5 else 2))
    rz = wh_shell(mb, M, x0, y0, x1, y1, h)
    nd = S["docks"]
    front = nd if level < 5 else nd // 2
    span = (w - (8.0 if S["office"] else 3.0))
    dz = 1.2 if level > 1 else 0.12
    for k in range(front):
        u = x0 + 1.5 + (k + 0.5) * span / front
        if level > 1:
            dock_door(mb, M, u, y0, w=3.0, h=3.4, z0=dz)
        else:                                               # gudang kecil: pintu rol di permukaan tanah
            mb.box(u - 1.95, y0 - 0.08, 0.12, u + 1.95, y0, 4.3, M["dark"], sides="-y+x-x")
            mb.box(u - 1.8, y0 - 0.1, 0.12, u + 1.8, y0 - 0.08, 4.0, M["roller"], sides="-y")
    if level > 1:
        mb.box(x0, y0 - 1.6, 0.12, x0 + span + 3.0, y0, 1.2, M["concrete"])
        mb.box(x0, y0 - 1.6, 1.2, x0 + span + 3.0, y0 - 1.55, 1.25, M["warn"], sides="-y")
        mb.box(x0 - 0.05, y0 - 3.0, h - 1.4, x0 + span + 3.0, y0, h - 1.2, M["metal_roof"], bottom=True)
    if level == 5:                                          # dok di belakang juga
        for k in range(nd - front):
            u = x0 + 1.5 + (k + 0.5) * (w - 3.0) / (nd - front)
            mb.box(u - 1.75, y1, 0.12, u + 1.75, y1 + 0.38, 4.9, M["foam"], sides="+y+x-x")
            mb.box(u - 1.5, y1 + 0.38, 1.2, u + 1.5, y1 + 0.41, 4.6, M["roller"], sides="+y")
        mb.box(x0, y1, 0.12, x1, y1 + 1.6, 1.2, M["concrete"])
    # kantor
    if S["office"]:
        ow = 7.0 if level < 4 else 10.0
        floors = 2 if level < 5 else 3
        ox0, ox1 = x1 - ow, x1 + 0.06
        oy0 = y0 - 0.2
        block(mb, M, ox0, oy0, ox1, oy0 + 6.0, 0.12, floors, 3.5, style="ribbon", fin_step=1.75, par=0.6)
    # papan nama
    sw = min(w * 0.5, 2.0 + len(S["name"]) * (0.45 + level * 0.12))
    sh = min(2.2, 0.8 + level * 0.3)
    roof_sign(mb, M, x0 + sw / 2 + 2.0, y0 + 0.6, h + 0.05, sw, sh, S["name"], sh * 0.55, M["orange"], M["text_w"])
    # atap: panel surya
    for r in range(S["solar"]):
        for c in range(int((w - 6) / 2.4)):
            px = x0 + 3.0 + c * 2.4
            py = y0 + 2.5 + r * 2.4
            frac = (py - y0) / (d / 2)
            DC.solar_module(mb, M, px, py, h - 0.1 + rz * min(1.0, frac) + 0.05, tilt=8)
    # conveyor jembatan ke annex sortir
    if S["conveyor"]:
        ax0 = x1 + 4.0
        aw, ad, ah = (12.0, 14.0, 8.0) if level == 4 else (16.0, 20.0, 10.0)
        wh_shell(mb, M, ax0, -ad / 2, ax0 + aw, ad / 2, ah, rise=1.2)
        mb.box(x1, -1.0, 5.0, ax0, 1.0, 7.0, M["metal_w"])
        mb.box(x1 - 0.02, -1.02, 4.8, ax0 + 0.02, 1.02, 5.0, M["orange"])
        BZ.signboard(mb, M, Matrix.Translation((0, -ad / 2, 0)), ax0 + aw / 2, ah - 1.5, aw - 2.0, 0.9, "SORTIR OTOMATIS", 0.42,
                     M["navy"], M["text_w"], depth=0.12)
        mb.box(x1 + 0.4, -d / 2 - 0.4, 0.0, ax0 + aw + 2.0, d / 2 + 0.4, 0.12, M["concrete"])
    # halaman truk: marka parkir trailer
    yy0 = y0 - S["yard"]
    mb.box(x0 - 1.5, yy0, 0.12, x1 + 1.5, y0 - 1.6, 0.13, M["asph_lot"], sides="")
    if level >= 3:
        for k in range(int(w / 4.0)):
            x = x0 + 1.0 + k * 4.0
            mb.box(x - 0.06, yy0 + 1.0, 0.13, x + 0.06, yy0 + 14.0, 0.135, M["parking"], sides="")
    if level == 5:                                          # pos gerbang + menara kontrol
        mb.box(x0 - 1.0, yy0 + 0.5, 0.12, x0 + 2.0, yy0 + 3.0, 3.0, M["wall_w"])
        mb.box(x0 - 1.2, yy0 + 0.3, 3.0, x0 + 2.2, yy0 + 3.2, 3.15, M["slab"], bottom=True)
        mb.box(x1 - 4.0, y0 - 8.0, 0.12, x1 - 1.0, y0 - 5.0, 9.0, M["wall_w"])
        mb.box(x1 - 4.3, y0 - 8.3, 9.0, x1 - 0.7, y0 - 4.7, 11.0, M["glass_m"])
        mb.box(x1 - 4.5, y0 - 8.5, 11.0, x1 - 0.5, y0 - 4.5, 11.2, M["slab"], bottom=True)
    ob, col = finish(mb, coll, "fulfillment_l%d" % level)
    socks = {"door": (x1 - 3.0, y0 - 1.0, 0.0), "fiber": (x1 - 0.3, y0 + 0.3, h)}
    for k in range(min(front, 4)):
        socks["dock_%d" % (k + 1)] = (round(x0 + 1.5 + (k + 0.5) * span / front, 2), y0 - 2.5, 0.0)
    return dict(visual=ob, collider=col, sockets=socks,
                meta={"footprint_m": [w, d], "docks": nd, "dock_height_m": dz, "brand": "fiktif (NUSA)"})


# ================================================================== props gudang / logistik
def warehouse_rack(coll):
    M = mats()
    mb = C.MB("warehouse_rack", tex_m=1.0)
    bays, bw, dd, levels = 2, 2.7, 1.1, 3
    W = bays * bw
    for k in range(bays + 1):
        x = -W / 2 + k * bw
        for y in (-dd / 2, dd / 2):
            mb.box(x - 0.045, y - 0.04, 0, x + 0.045, y + 0.04, 5.0, M["upright_b"])
        for z in np.arange(0.4, 5.0, 0.9):
            mb.box(x - 0.02, -dd / 2, z, x + 0.02, dd / 2, z + 0.04, M["upright_b"], bottom=True)
    rng = random.Random(5)
    for lv in range(levels + 1):
        z = 0.12 + lv * 1.6
        if lv:
            for y in (-dd / 2, dd / 2):
                mb.box(-W / 2, y - 0.05, z - 0.12, W / 2, y + 0.05, z, M["beam_o"], bottom=True)
        for b in range(bays):
            for p in range(2):
                px = -W / 2 + b * bw + 0.15 + p * 1.25 + 0.55
                if rng.random() < 0.15:
                    continue
                mb.box(px - 0.55, -0.5, z, px + 0.55, 0.5, z + 0.14, M["pallet"])
                hh = rng.uniform(0.6, 1.2)
                mb.box(px - 0.5, -0.45, z + 0.14, px + 0.5, 0.45, z + 0.14 + hh, M["box_c"])
                mb.box(px - 0.08, -0.455, z + 0.14, px + 0.08, 0.455, z + 0.14 + hh + 0.002, M["tape"], sides="-y+y", top=True)
    ob, col = finish(mb, coll, "warehouse_rack")
    return dict(visual=ob, collider=col, sockets={"pick_front": (0.0, -1.2, 0.0)}, meta={"bays": bays, "levels": levels + 1, "size_m": [W, dd, 5.0]})


def conveyor(coll):
    M = mats()
    mb = C.MB("conveyor", tex_m=1.0)
    L, bw, z = 4.0, 0.7, 0.8
    mb.box(-L / 2, -bw / 2, z - 0.02, L / 2, bw / 2, z, M["belt"], bottom=False)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * bw / 2, sy * (bw / 2 + 0.06)))
        mb.box(-L / 2, y0, z - 0.18, L / 2, y1, z + 0.08, M["galv"], bottom=True)
    for x in (-L / 2, L / 2):                               # rol ujung
        T = Matrix.Translation((x, -bw / 2, z - 0.06)) @ Matrix.Rotation(math.radians(-90), 4, "X")
        mb.cyl(0.06, 0, bw, M["galv"], seg=10, M=T, top=True, bottom=True)
    for x in (-L / 2 + 0.3, 0.0, L / 2 - 0.3):
        for sy in (-1, 1):
            mb.box(x - 0.03, sy * (bw / 2 + 0.03) - 0.03, 0, x + 0.03, sy * (bw / 2 + 0.03) + 0.03, z - 0.18, M["steel"])
        mb.box(x - 0.025, -bw / 2, 0.25, x + 0.025, bw / 2, 0.3, M["steel"])
    rng = random.Random(9)
    for k in range(3):
        px = -1.3 + k * 1.3
        s = rng.uniform(0.25, 0.45)
        mb.box(px - s / 2, -s * 0.4, z, px + s / 2, s * 0.4, z + s * 0.7, M["box_c"])
        mb.box(px - 0.03, -s * 0.4 - 0.003, z, px + 0.03, s * 0.4 + 0.003, z + s * 0.7 + 0.003, M["tape"], sides="-y+y")
    mb.box(L / 2 - 0.2, bw / 2 + 0.06, z + 0.08, L / 2 - 0.05, bw / 2 + 0.2, z + 0.25, M["dark"])
    ob, col = finish(mb, coll, "conveyor")
    return dict(visual=ob, collider=col, sockets={"in": (-L / 2, 0.0, z), "out": (L / 2, 0.0, z)},
                meta={"segment_m": L, "belt_height_m": z, "note": "segmen lurus; sambung ujung in/out untuk jalur"})


def parcels(coll):
    M = mats()
    mb = C.MB("parcel", tex_m=1.0)
    rng = random.Random(12)
    spots = [(0.0, 0.0, 0.0), (0.55, 0.05, 0.0), (-0.5, 0.1, 0.0), (0.05, 0.0, 0.42), (0.6, -0.45, 0.0), (-0.45, -0.5, 0.0)]
    dims = [(0.5, 0.4, 0.42), (0.45, 0.35, 0.3), (0.4, 0.4, 0.4), (0.35, 0.3, 0.22), (0.3, 0.25, 0.2), (0.6, 0.35, 0.18)]
    for (x, y, z), (a, b, c) in zip(spots, dims):
        mb.box(x - a / 2, y - b / 2, z, x + a / 2, y + b / 2, z + c, M["box_c"], bottom=True)
        mb.box(x - 0.03, y - b / 2 - 0.002, z, x + 0.03, y + b / 2 + 0.002, z + c + 0.002, M["tape"], sides="-y+y")
        mb.box(x + a * 0.12, y - b / 2 - 0.004, z + c * 0.35, x + a * 0.4, y - b / 2 - 0.002, z + c * 0.75, M["label"], sides="-y", top=False)
    ob, col = finish(mb, coll, "parcel")
    return dict(visual=ob, collider=col, sockets={}, meta={"set": "6 kardus berbagai ukuran (S/M/L), lakban + label pengiriman polos"})


def forklift(coll):
    import dn_kits_p1_veh as VK
    M = VK.mats("#e0a92a")
    M.update({k: v for k, v in mats().items() if k not in M})
    mb = C.MB("forklift", tex_m=2.0)
    hw = 0.55
    # sasis + counterweight (menghadap +X sebelum _done)
    mb.box(-1.0, -hw, 0.18, 0.75, hw, 0.95, M["body"])
    mb.box(-1.25, -hw + 0.02, 0.18, -0.95, hw - 0.02, 1.15, M["dark"])
    mb.box(-0.6, -0.25, 0.95, -0.1, 0.25, 1.0, M["dark"])                                    # jok
    mb.box(-0.6, -0.25, 1.0, -0.5, 0.25, 1.45, M["dark"])
    mb.cyl(0.03, 0.95, 1.35, M["dark"], seg=6, M=Matrix.Translation((0.25, 0, 0)) @ Matrix.Rotation(math.radians(-20), 4, "Y"), top=False)
    mb.cyl(0.16, 0.0, 0.03, M["dark"], seg=10, M=Matrix.Translation((0.38, 0, 1.38)) @ Matrix.Rotation(math.radians(-70), 4, "Y"), top=True)
    # pelindung atas
    for x in (-0.85, 0.5):
        for sy in (-1, 1):
            mb.box(x - 0.035, sy * (hw - 0.05) - 0.035, 0.95, x + 0.035, sy * (hw - 0.05) + 0.035, 2.1, M["dark"])
    mb.box(-0.9, -hw, 2.1, 0.55, hw, 2.16, M["dark"], bottom=True)
    for k in range(5):
        mb.box(-0.8 + k * 0.3, -hw + 0.05, 2.16, -0.76 + k * 0.3, hw - 0.05, 2.18, M["body"])
    # tiang angkat + garpu
    for sy in (-1, 1):
        mb.box(0.78, sy * 0.33 - 0.05, 0.12, 0.88, sy * 0.33 + 0.05, 2.3, M["dark"])
    mb.box(0.78, -0.35, 2.25, 0.88, 0.35, 2.32, M["dark"])
    mb.box(0.9, -0.42, 0.25, 0.96, 0.42, 1.0, M["dark"])
    for sy in (-1, 1):
        mb.box(0.96, sy * 0.25 - 0.05, 0.12, 2.1, sy * 0.25 + 0.05, 0.17, M["steel"], bottom=True)
        mb.box(0.92, sy * 0.25 - 0.05, 0.12, 0.98, sy * 0.25 + 0.05, 0.9, M["steel"])
    mb.box(-1.26, -0.2, 0.7, -1.25, 0.2, 0.85, M["warn"], sides="-x")
    mb.box(0.2, -hw - 0.004, 0.55, 0.65, -hw, 0.75, M["text_k"], sides="-y")
    VK.wheels(mb, M, (0.45,), hw - 0.02, r=0.3, w=0.2, arch=False)
    VK.wheels(mb, M, (-0.75,), hw - 0.06, r=0.22, w=0.16, arch=False)
    return VK._done(mb, coll, "forklift", extra_sockets={"seat": (0.0, 0.3, 0.95), "forks": (0.0, -1.5, 0.15)},
                    meta={"length_m": 3.35, "capacity_hint_kg": 2500, "note": "forklift counterbalance; garpu di depan"})


def loading_dock(coll):
    M = mats()
    mb = C.MB("loading_dock", tex_m=2.0)
    W = 6.0
    mb.box(-W / 2, 0.0, 0, W / 2, 0.25, 6.0, M["metal_w"])                                    # potongan dinding gudang
    mb.box(-W / 2, -0.01, 0, W / 2, 0.0, 1.2, M["wall_g"], sides="-y", top=False)
    mb.box(-W / 2, -4.0, 0, W / 2, 0.0, 1.2, M["concrete"])                                  # platform dok (luar)
    dock_door(mb, M, 0.0, 0.0, w=3.0, h=3.4, z0=1.2)
    mb.box(-1.1, -4.2, 0.98, 1.1, -4.0, 1.2, M["steel"], sides="-y+x-x")                     # leveler
    mb.box(-1.1, -4.4, 1.15, 1.1, -4.0, 1.2, M["steel"])
    for su in (-1.15, 1.15):
        mb.box(su - 0.15, -4.25, 0.6, su + 0.15, -4.0, 1.1, M["rubber"])
    mb.box(-W / 2, -4.02, 1.2, W / 2, -3.98, 1.24, M["warn"], sides="-y")
    for k in range(4):                                      # tangga samping
        mb.box(W / 2, -3.6, 0.3 * k, W / 2 + 1.2 - k * 0.3, -2.4, 0.3 * (k + 1), M["concrete"])
    mb.box(-W / 2 - 2.0, -12.0, 0, W / 2 + 2.0, -4.0, 0.02, M["asph_lot"])
    for x in (-1.6, 1.6):
        mb.box(x - 0.06, -12.0, 0.02, x + 0.06, -4.6, 0.025, M["warn"], sides="")
    mb.box(1.8, -5.2, 0.02, 2.1, -4.9, 0.18, M["warn"])                                       # ganjal roda
    ob, col = finish(mb, coll, "loading_dock")
    return dict(visual=ob, collider=col, sockets={"truck_bay": (0.0, -8.0, 0.0), "door": (0.0, -0.4, 1.2)},
                meta={"dock_height_m": 1.2, "door_m": [3.0, 3.4], "note": "modul dok tunggal untuk ditempel di gudang"})


def shipping_counter(coll):
    M = mats()
    mb = C.MB("shipping_counter", tex_m=1.0)
    mb.box(-1.6, -0.35, 0, 1.6, 0.35, 1.05, M["counter"])
    mb.box(-1.65, -0.42, 1.05, 1.65, 0.4, 1.1, M["orange"], bottom=True)
    mb.box(-1.6, -0.356, 0.15, 1.6, -0.35, 0.9, M["orange"], sides="-y", top=False)
    txt(mb, "KIRIM PAKET", 0.18, M["text_w"], Matrix.Translation((0, -0.362, 0.45)) @ RX90)
    mb.box(0.8, -0.25, 1.1, 1.25, 0.15, 1.16, M["galv"])                                       # timbangan
    mb.box(0.85, 0.15, 1.1, 1.2, 0.2, 1.3, M["dark"])
    mb.box(-0.9, 0.0, 1.1, -0.5, 0.25, 1.12, M["mon"])
    DC.monitor(mb, M, -0.7, 0.18, 1.25, w=0.4, h=0.26)
    # rak paket di belakang
    for z in (0.0, 0.6, 1.2, 1.8):
        mb.box(-1.6, 1.1, z, 1.6, 1.6, z + 0.04, M["steel"], bottom=True)
    for x in (-1.6, 1.6):
        mb.box(x - 0.03, 1.1, 0, x + 0.03, 1.6, 2.2, M["steel"])
    rng = random.Random(2)
    for z in (0.04, 0.64, 1.24, 1.84):
        x = -1.5
        while x < 1.3:
            a = rng.uniform(0.25, 0.5)
            hgt = rng.uniform(0.2, 0.45)
            mb.box(x, 1.15, z, x + a, 1.55, z + hgt, M["box_c"])
            x += a + 0.05
    BZ.signboard(mb, M, Matrix.Translation((0, 1.7, 0)), 0.0, 2.3, 2.4, 0.5, "NUSA EKSPRES", 0.24, M["orange"], M["text_w"], depth=0.08)
    mb.box(-1.25, 1.62, 2.3, 1.25, 1.7, 2.8, M["wall_w"], sides="+y")
    ob, col = finish(mb, coll, "shipping_counter")
    return dict(visual=ob, collider=col, sockets={"customer": (0.0, -0.9, 0.0), "clerk": (0.0, 0.75, 0.0)},
                meta={"brand": "fiktif (NUSA EKSPRES)"})


def scanner(coll):
    M = mats()
    mb = C.MB("scanner", tex_m=0.2)
    # dudukan charger
    mb.box(-0.05, -0.06, 0, 0.05, 0.06, 0.03, M["dark"], bottom=True)
    mb.box(-0.03, -0.004, 0.03, 0.03, 0.05, 0.07, M["dark"])
    mb.box(0.03, -0.061, 0.012, 0.04, -0.06, 0.02, M["led_g"], sides="-y")
    # badan scanner (miring di dudukan)
    T = Matrix.Translation((0, 0.0, 0.035)) @ Matrix.Rotation(math.radians(-15), 4, "X")
    mb.box(-0.035, -0.02, 0.0, 0.035, 0.02, 0.15, M["dark"], T)
    mb.box(-0.04, -0.03, 0.15, 0.04, 0.025, 0.2, M["orange"], T)
    mb.box(-0.028, -0.021, 0.07, 0.028, -0.02, 0.14, M["scr_noc"], T, sides="-y", top=False)
    mb.box(-0.03, -0.031, 0.165, 0.03, -0.03, 0.19, M["led_b"], T, sides="-y", top=False)
    ob, col = finish(mb, coll, "scanner")
    return dict(visual=ob, collider=col, sockets={"hand_grip": (0.0, 0.0, 0.08)},
                meta={"size_m": [0.1, 0.12, 0.23], "note": "scanner genggam + dudukan charger; pasangkan ke socket hand_r NPC"})
