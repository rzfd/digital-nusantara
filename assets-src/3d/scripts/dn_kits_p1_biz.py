"""Batch P1/P2 bisnis + iklan (diminta user 2026-12-06 "gas bikin semuanya").
Kedai kopi, minimarket, bank cabang, gudang logistik, terminal POS (fiktif), famili ADS (spanduk -> layar LED raksasa),
booth promosi. Sekolah & klinik memakai builder library desain (lihat dn_registry_p2.py).
Semua nama merek fiktif (NUSA / NUSANTARA NET); tidak ada logo/QR asli."""
import math, random
import numpy as np
import bpy
from mathutils import Vector, Matrix
import common as C
import texreal as TR
import build_rumah as BR
import dn_kits as K
import dn_kits_env_p1 as E

RX90 = Matrix.Rotation(math.radians(90), 4, "X")
_M = {}


def tex_stripes_v(name, hex_a, n=48, amp=0.14, size=512):
    """Seng/metal gelombang: garis vertikal halus (UV u = sepanjang dinding)."""
    x = np.arange(size) / size
    s = 1 - amp / 2 + amp / 2 * np.sin(2 * np.pi * n * x)
    rng = np.random.default_rng(len(name))
    a = np.tile(s[None, :], (size, 1))[..., None] * C.hex_srgb(hex_a)[None, None, :]
    a *= (0.97 + 0.06 * rng.random((size, 1, 1)))
    return C.image_from_array(name, a.astype(np.float32))


def mats():
    if _M:
        return _M
    M = _M
    M.update(E.mats())
    M["wood_clad"] = TR.pbr("M_wood_cladding", TR.wood("#7a5233", seed=111, planks=10, vertical=True), normal=0.5, relief=5)
    M["deck"] = TR.pbr("M_deck_wood", TR.wood("#8c6a46", seed=112, planks=8, vertical=False), normal=0.5, relief=5)
    M["awning_g"] = C.material("M_awning_green", "#2f5a43", 0.75)
    M["umb_c"] = C.material("M_umbrella_cream", "#e8dfcc", 0.7)
    M["umb_r"] = C.material("M_umbrella_terracotta", "#b5543a", 0.7)
    M["stool"] = C.material("M_stool_dark", "#3a3029", 0.6)
    M["navy"] = C.material("M_paint_navy", "#1f3556", 0.5)
    M["gold"] = C.material("M_paint_gold", "#c9a246", 0.4, 0.5)
    M["blue_b"] = C.material("M_brand_blue", "#2b5f9e", 0.5)
    M["red_b"] = C.material("M_brand_red", "#c23a2e", 0.5)
    M["yellow_b"] = C.material("M_brand_yellow", "#e1b437", 0.5)
    M["metal_w"] = C.material("M_metal_wall", "#b9bcb8", 0.6, 0.0, image=tex_stripes_v("T_metal_wall", "#b9bcb8"))
    M["metal_roof"] = C.material("M_metal_roof", "#8f9a9e", 0.55, 0.1, image=tex_stripes_v("T_metal_roof", "#8f9a9e", n=40))
    M["roller"] = C.material("M_roller_door", "#a8acab", 0.55, 0.0, image=tex_stripes_v("T_roller_door", "#a8acab", n=90, amp=0.2))
    M["rubber"] = C.material("M_rubber_black", "#1b1b1b", 0.8)
    M["pallet"] = C.material("M_pallet_wood", "#a7834f", 0.85)
    M["box_c"] = C.material("M_cardboard", "#b08a5a", 0.85)
    M["parking"] = C.material("M_parking_line", "#eeece4", 0.6)
    M["asph_lot"] = M["asphalt"]
    M["screen"] = C.material("M_screen_black", "#0d0f12", 0.25)
    M["led_w"] = C.material("M_led_ad_white", "#ffffff", 0.4, emission=("#fff8ec", 3.0))
    M["led_bg"] = C.material("M_led_ad_blue", "#1f5aa6", 0.35, emission=("#2a6cc4", 1.6))
    M["led_bg2"] = C.material("M_led_ad_orange", "#c9612b", 0.35, emission=("#e0702e", 1.6))
    M["led_bg3"] = C.material("M_led_ad_green", "#2f7d4f", 0.35, emission=("#38945c", 1.5))
    M["cloth_w"] = C.material("M_banner_white", "#f1eee6", 0.85)
    M["bamboo"] = M.get("bamboo") or C.material("M_bamboo", "#b59a5a", 0.7)
    M["tent_w"] = C.material("M_tent_white", "#efede8", 0.75)
    M["tent_b"] = C.material("M_tent_blue", "#2b5f9e", 0.7)
    M["counter"] = C.material("M_counter_white", "#e9e7e1", 0.5)
    M["pos_k"] = C.material("M_pos_black", "#24262a", 0.45)
    M["pos_g"] = C.material("M_pos_gray", "#6b7076", 0.45)
    M["acrylic"] = C.material("M_acrylic_white", "#f6f6f2", 0.25)
    return M


# ------------------------------------------------------------------ helper bangunan
def txt(mb, text, size, m, T):
    E.txt(mb, text, size, m, T)


def walls(mb, M, x0, y0, x1, y1, z0, z1, m):
    mb.box(x0, y0, z0, x1, y1, z1, m, top=False)


def flat_roof(mb, M, x0, y0, x1, y1, z, par=0.6, m_par=None, m_slab=None):
    """Atap dak + parapet keliling."""
    m_par = m_par or M["wall_w"]
    mb.box(x0 - 0.1, y0 - 0.1, z, x1 + 0.1, y1 + 0.1, z + 0.15, m_slab or M["slab"], bottom=True)
    t = 0.18
    for (a, b, c, d) in ((x0 - 0.1, y0 - 0.1, x1 + 0.1, y0 + t), (x0 - 0.1, y1 - t, x1 + 0.1, y1 + 0.1),   # sisi Y penuh,
                         (x0 - 0.1, y0 + t, x0 + t, y1 - t), (x1 - t, y0 + t, x1 + 0.1, y1 - t)):          # sisi X di antaranya (tanpa tumpang tindih)
        mb.box(a, b, z + 0.15, c, d, z + 0.15 + par, m_par)


def storefront(mb, M, F, u0, u1, z0, z1, step=1.3, door=None):
    """Etalase kaca dengan mullion aluminium. door=(u, w) menambah pintu kaca ganda."""
    s = "-y+x-x"
    mb.box(u0 - 0.06, -0.05, z0, u1 + 0.06, 0.0, z1 + 0.06, M["alu"], F, sides=s)
    mb.box(u0, -0.08, z0 + 0.05, u1, -0.04, z1, M["glass_m"], F, sides="-y", top=False)
    n = max(1, int(round((u1 - u0) / step)))
    for k in range(n + 1):
        u = u0 + (u1 - u0) * k / n
        mb.box(u - 0.035, -0.1, z0, u + 0.035, -0.05, z1, M["alu"], F, sides=s)
    mb.box(u0, -0.1, z0 + 2.3, u1, -0.05, z0 + 2.36, M["alu"], F, sides=s)       # transom
    if door:
        du, dw = door
        mb.box(du - 0.02, -0.11, z0, du + 0.02, -0.05, z0 + 2.3, M["alu"], F, sides=s)
        for sx in (-1, 1):
            mb.box(du + sx * 0.12 - 0.015, -0.14, z0 + 0.9, du + sx * 0.12 + 0.015, -0.11, z0 + 1.4, M["steel"], F, sides=s)


def signboard(mb, M, F, u, z, w, h, text, size, bg, fg, depth=0.14, sub=None, sub_size=None):
    mb.box(u - w / 2, -depth, z, u + w / 2, 0.0, z + h, bg, F, sides="-y+x-x")
    if sub:
        txt(mb, text, size, fg, F @ Matrix.Translation((u, -depth - 0.006, z + h * 0.58)) @ RX90)
        txt(mb, sub, sub_size or size * 0.45, fg, F @ Matrix.Translation((u, -depth - 0.006, z + h * 0.2)) @ RX90)
    else:
        txt(mb, text, size, fg, F @ Matrix.Translation((u, -depth - 0.006, z + h / 2 - size * 0.35)) @ RX90)


def ac_outdoor(mb, M, T):
    mb.box(-0.4, -0.15, 0, 0.4, 0.15, 0.55, M["ac"], T, bottom=True)
    mb.box(-0.3, -0.16, 0.1, 0.1, -0.15, 0.45, M["dark"], T, sides="-y", top=False)


def parking(mb, M, x0, y0, x1, y1, n, z=0.02, along="x"):
    mb.box(x0, y0, 0, x1, y1, z, M["asph_lot"])
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        mb.face([(x - 0.05, y0 + 0.3, z + 0.003), (x + 0.05, y0 + 0.3, z + 0.003), (x + 0.05, y1 - 0.3, z + 0.003), (x - 0.05, y1 - 0.3, z + 0.003)], M["parking"])


def umbrella_table(mb, M, x, y, m_umb, chairs=4):
    T = Matrix.Translation((x, y, 0))
    mb.cyl(0.35, 0.72, 0.75, M["table"], seg=12, M=T, top=True, bottom=True)
    mb.cyl(0.03, 0.0, 2.25, M["steel"], seg=6, M=T, top=False)
    mb.cyl(1.1, 2.0, 2.4, m_umb, seg=8, M=T, r_top=0.05, top=True, bottom=True, smooth=False)
    for k in range(chairs):
        a = k * 2 * math.pi / chairs + 0.4
        Tc = Matrix.Translation((x + 0.65 * math.cos(a), y + 0.65 * math.sin(a), 0))
        mb.cyl(0.17, 0.0, 0.45, M["stool"], seg=8, M=Tc, r_top=0.18, top=True)


def plant(mb, M, x, y, s=1.0, seed=0):
    mb.cyl(0.22 * s, 0, 0.45 * s, M["pot"], seg=10, M=Matrix.Translation((x, y, 0)), r_top=0.26 * s, top=True)
    mb.blob((x, y, 0.75 * s), 0.38 * s, M["grass_dk"], subdiv=1, jitter=0.25, squash=0.9, seed=seed)


def finish(mb, coll, name, dims=None, pad=0.0):
    ob = mb.finish(coll)
    C.set_origin_bottom_center(ob)
    ob.location = (0, 0, 0)
    col = C.make_collider(ob, name + "_collider", coll, dims=dims, pad=pad)
    return ob, col


# ------------------------------------------------------------------ BIZ-002 kedai kopi
def coffee_shop(coll):
    M = mats()
    w, d, h, pl = 7.5, 9.0, 3.6, 0.3
    zt = pl + h
    mb = C.MB("coffee_shop", tex_m=2.0)
    mb.box(-w / 2 - 0.2, -d / 2 - 0.2, 0, w / 2 + 0.2, d / 2 + 0.2, pl, M["r_plinth"])
    walls(mb, M, -w / 2, -d / 2, w / 2, d / 2, pl, zt, M["wall_c"])
    F = BR.facade_M("front", w, d)
    storefront(mb, M, F, -3.3, 1.6, pl, pl + 2.6, door=(0.9, 1.4))
    mb.box(1.75, -0.08, pl, w / 2 + 0.02, 0.0, zt, M["wood_clad"], F, sides="-y+x-x")                # kolom kayu kanan
    mb.box(-w / 2 - 0.02, -0.06, pl + 2.75, 1.75, 0.0, zt, M["wood_clad"], F, sides="-y+x-x")         # pita kayu atas etalase
    flat_roof(mb, M, -w / 2, -d / 2, w / 2, d / 2, zt, par=0.5, m_par=M["wall_c"])
    # papan nama di atas parapet depan (kotak lampu)
    signboard(mb, M, F, -0.8, zt + 0.7, 4.6, 0.9, "KOPI NUSA", 0.5, M["awning_g"], M["text_w"], depth=0.3,
              sub="SEDUH  MANUAL  &  ES KOPI SUSU", sub_size=0.16)
    # kanopi kain miring
    Fa = F
    for k in range(10):
        u0, u1 = -w / 2 + k * w / 10, -w / 2 + (k + 1) * w / 10
        q = [Fa @ Vector(p) for p in ((u0, 0.0, pl + 2.95), (u1, 0.0, pl + 2.95), (u1, -1.5, pl + 2.45), (u0, -1.5, pl + 2.45))]
        mb.face_dir([tuple(v) for v in q], M["awning_g"] if k % 2 == 0 else M["umb_c"], (0, -0.3, 1))
        q2 = [Fa @ Vector(p) for p in ((u0, -1.5, pl + 2.45), (u1, -1.5, pl + 2.45), (u1, -1.5, pl + 2.25), (u0, -1.5, pl + 2.25))]
        mb.face_dir([tuple(v) for v in q2], M["awning_g"] if k % 2 == 0 else M["umb_c"], (0, -1, 0))
    # teras kayu + meja payung
    mb.box(-w / 2 - 0.2, -d / 2 - 4.0, 0, w / 2 + 0.2, -d / 2 - 0.2, 0.18, M["deck"])
    for (x, mu) in ((-2.3, M["umb_c"]), (0.4, M["umb_r"]), (2.9, M["umb_c"])):
        umbrella_table(mb, M, x, -d / 2 - 2.3, mu)
    for x in (-w / 2 + 0.1, w / 2 - 0.1):
        plant(mb, M, x, -d / 2 - 3.8, 1.0, seed=int(x * 7) + 50)
    # papan menu berdiri
    mb.box(2.9, -d / 2 - 4.35, 0.18, 3.5, -d / 2 - 4.3, 1.2, M["dark"], sides="-y+y+x-x")
    txt(mb, "MENU", 0.13, M["text_w"], Matrix.Translation((3.2, -d / 2 - 4.36, 0.95)) @ RX90)
    ac_outdoor(mb, M, Matrix.Translation((w / 2 + 0.2, 1.5, 2.2)) @ Matrix.Rotation(math.radians(90), 4, "Z"))
    ob, col = finish(mb, coll, "coffee_shop")
    return dict(visual=ob, collider=col, sockets={"door": (0.9, -d / 2 - 4.3, 0.0), "fiber": (w / 2 - 0.2, -d / 2 + 0.3, 3.6)},
                meta={"footprint_m": [w + 0.4, d + 4.2], "brand": "fiktif (KOPI NUSA)", "contract": "B2B coffee shop / WiFi pelanggan"})


# ------------------------------------------------------------------ BIZ-003 minimarket
def minimarket(coll):
    M = mats()
    w, d, h, pl = 12.0, 11.0, 4.0, 0.3
    zt = pl + h
    mb = C.MB("minimarket", tex_m=2.0)
    mb.box(-w / 2 - 0.2, -d / 2 - 2.6, 0, w / 2 + 0.2, d / 2 + 0.2, pl, M["r_plinth"])
    walls(mb, M, -w / 2, -d / 2, w / 2, d / 2, pl, zt, M["wall_w"])
    F = BR.facade_M("front", w, d)
    storefront(mb, M, F, -5.6, 5.6, pl, pl + 2.9, step=1.4, door=(-2.8, 1.6))
    # pita fasad brand: biru + garis merah + kuning
    mb.box(-w / 2 - 0.05, -0.2, pl + 3.0, w / 2 + 0.05, 0.0, zt + 0.8, M["blue_b"], F, sides="-y+x-x")
    mb.box(-w / 2 - 0.05, -0.22, pl + 3.0, w / 2 + 0.05, -0.2, pl + 3.18, M["red_b"], F, sides="-y")
    mb.box(-w / 2 - 0.05, -0.22, pl + 3.18, w / 2 + 0.05, -0.2, pl + 3.26, M["yellow_b"], F, sides="-y")
    txt(mb, "MINIMART NUSA", 0.75, M["text_w"], F @ Matrix.Translation((0.5, -0.23, pl + 3.55)) @ RX90)
    flat_roof(mb, M, -w / 2, -d / 2, w / 2, d / 2, zt, par=0.8, m_par=M["wall_w"])
    # kanopi beton depan dengan tiang
    mb.box(-w / 2, -d / 2 - 2.6, pl + 2.95, w / 2, -d / 2, pl + 3.1, M["slab"], bottom=True)
    for x in (-w / 2 + 0.2, 0.0, w / 2 - 0.2):
        mb.box(x - 0.12, -d / 2 - 2.5, pl, x + 0.12, -d / 2 - 2.26, pl + 2.95, M["wall_w"])
    # ATM + rak galon + parkir motor/mobil
    mb.box(3.8, -d / 2 - 1.2, pl, 4.6, -d / 2 - 0.5, pl + 1.9, M["navy"])
    mb.box(3.9, -d / 2 - 1.21, pl + 1.0, 4.5, -d / 2 - 1.2, pl + 1.5, M["screen"], sides="-y", top=False)
    for k in range(4):
        mb.cyl(0.14, pl + 0.05 + 0.0, pl + 0.5, C.material("M_galon_blue", "#4a86c8", 0.15), seg=10,
               M=Matrix.Translation((-5.2 + k * 0.32, -d / 2 - 0.4, 0)), top=True)
    parking(mb, M, -w / 2 - 0.2, -d / 2 - 8.0, w / 2 + 0.2, -d / 2 - 2.6, 5)
    for x in (-3.0, 3.6):
        ac_outdoor(mb, M, Matrix.Translation((x, 2.0, zt + 0.15)))
    mb.box(-1.5, 3.0, zt + 0.15, -0.3, 4.2, zt + 1.0, M["tank"])
    ob, col = finish(mb, coll, "minimarket")
    return dict(visual=ob, collider=col, sockets={"door": (-2.8, -d / 2 - 2.8, 0.0), "parking": (0.0, -d / 2 - 5.3, 0.0),
                                                  "fiber": (w / 2 - 0.2, -d / 2 + 0.3, 4.0)},
                meta={"footprint_m": [w + 0.4, d + 8.2], "brand": "fiktif (MINIMART NUSA)", "contract": "B2B minimarket: POS/QRIS fiktif + CCTV"})


# ------------------------------------------------------------------ BIZ-008 bank cabang
def bank_branch(coll):
    M = mats()
    w, d, h1, h2, pl = 13.0, 11.0, 3.8, 3.4, 0.45
    z1, z2 = pl + h1, pl + h1 + h2
    mb = C.MB("bank_branch", tex_m=2.0)
    mb.box(-w / 2 - 0.3, -d / 2 - 2.4, 0, w / 2 + 0.3, d / 2 + 0.3, pl, M["r_plinth"])
    for k in range(3):
        mb.box(-2.5, -d / 2 - 2.4 - 0.3 * (k + 1), 0, 2.5, -d / 2 - 2.4 - 0.3 * k, pl - 0.15 * (k + 1), M["r_plinth"])
    walls(mb, M, -w / 2, -d / 2, w / 2, d / 2, pl, z2, M["wall_w"])
    F = BR.facade_M("front", w, d)
    storefront(mb, M, F, -3.0, 3.0, pl, pl + 3.2, step=1.5, door=(0.0, 1.8))
    for u in (-5.0, 4.6):
        E._win_modern(mb, M, F, u, pl + 0.9, 1.6, 2.0, mull=1)
    mb.box(-w / 2 - 0.05, -0.15, z1 - 0.1, w / 2 + 0.05, 0.0, z1 + 0.35, M["navy"], F, sides="-y+x-x")      # pita lantai
    for u in np.linspace(-5.2, 5.2, 7):                                                                    # jendela pita lt 2
        E._win_modern(mb, M, F, float(u), z1 + 0.8, 1.2, 1.7, mull=0)
    # portiko 4 kolom + balok atas
    for u in (-3.6, -1.2, 1.2, 3.6):
        mb.cyl(0.25, pl, z1 - 0.1, M["wall_w"], seg=12, M=F @ Matrix.Translation((u, -2.0, 0)), top=False)
    mb.box(-4.2, -2.4, z1 - 0.1, 4.2, 0.0, z1 + 0.35, M["navy"], F, sides="-y+x-x", bottom=True)
    signboard(mb, M, F, 0.0, z1 - 0.05, 6.0, 0.36, "BANK NUSA", 0.3, M["navy"], M["gold"], depth=2.42)
    flat_roof(mb, M, -w / 2, -d / 2, w / 2, d / 2, z2, par=0.7, m_par=M["wall_w"])
    signboard(mb, M, F, 0.0, z2 + 0.2, 7.0, 1.1, "BANK NUSA", 0.62, M["navy"], M["gold"], depth=0.25)
    # ATM 24 jam di sisi kanan
    Fr = BR.facade_M("right", w, d)
    mb.box(-4.5, -1.6, pl, -1.5, 0.0, pl + 2.8, M["navy"], Fr)
    for k in range(2):
        u = -3.7 + k * 1.3
        mb.box(u - 0.4, -1.62, pl + 0.8, u + 0.4, -1.6, pl + 1.6, M["screen"], Fr, sides="-y", top=False)
    txt(mb, "ATM 24 JAM", 0.22, M["gold"], Fr @ Matrix.Translation((-3.0, -1.63, pl + 2.2)) @ RX90)
    # tiang bendera + parkir
    limb_x, limb_y = -w / 2 + 0.8, -d / 2 - 3.6
    E.limb(mb, (limb_x, limb_y, 0), (limb_x, limb_y, 7.0), 0.045, M["galv"])
    mb.box(limb_x + 0.04, limb_y - 0.01, 6.35, limb_x + 1.3, limb_y + 0.01, 6.65, M["flag_r"], sides="-y+y")
    mb.box(limb_x + 0.04, limb_y - 0.01, 6.05, limb_x + 1.3, limb_y + 0.01, 6.35, M["flag_w"], sides="-y+y")
    parking(mb, M, -w / 2 - 0.3, -d / 2 - 9.5, w / 2 + 0.3, -d / 2 - 3.6, 5)
    for x in (-4.0, 0.5, 4.0):
        ac_outdoor(mb, M, Matrix.Translation((x, 2.5, z2 + 0.15)))
    ob, col = finish(mb, coll, "bank_branch")
    return dict(visual=ob, collider=col, sockets={"door": (0.0, -d / 2 - 3.4, 0.0), "parking": (0.0, -d / 2 - 6.5, 0.0),
                                                  "fiber": (w / 2 - 0.2, d / 2 - 0.3, 6.5)},
                meta={"footprint_m": [w + 0.6, d + 9.8], "brand": "fiktif (BANK NUSA)",
                      "contract": "B2B bank: link redundan + SLA (simulasi fiktif, tanpa data bank asli)"})


# ------------------------------------------------------------------ BIZ-010 gudang logistik
def logistics_warehouse(coll):
    M = mats()
    w, d, h = 22.0, 16.0, 6.5
    mb = C.MB("logistics_warehouse", tex_m=3.0)
    mb.box(-w / 2 - 0.3, -d / 2 - 0.3, 0, w / 2 + 0.3, d / 2 + 0.3, 0.2, M["concrete"])
    mb.box(-w / 2, -d / 2, 0.2, w / 2, d / 2, 1.2, M["wall_g"], top=False)                    # dinding beton bawah
    walls(mb, M, -w / 2, -d / 2, w / 2, d / 2, 1.2, h, M["metal_w"])
    # gable rendah, bubungan sepanjang X
    rz = 1.6
    a, b = w / 2 + 0.4, d / 2 + 0.5
    for sy in (-1, 1):
        mb.face_dir([(-a, sy * b, h - 0.1), (a, sy * b, h - 0.1), (a, 0, h + rz), (-a, 0, h + rz)], M["metal_roof"], (0, sy, 1))
    for sx in (-1, 1):
        mb.face_dir([(sx * w / 2, -d / 2, h), (sx * w / 2, d / 2, h), (sx * w / 2, 0, h + rz * (d / 2) / b)], M["metal_w"], (sx, 0, 0))
    mb.box(-a, -0.12, h + rz - 0.05, a, 0.12, h + rz + 0.06, M["galv"])
    # pintu rol + dok muat
    F = BR.facade_M("front", w, d)
    for u in (-6.5, -1.5, 3.5):
        mb.box(u - 1.6, -0.05, 1.2, u + 1.6, 0.0, 5.0, M["roller"], F, sides="-y+x-x")
        mb.box(u - 1.75, -0.12, 5.0, u + 1.75, 0.0, 5.35, M["dark"], F, sides="-y+x-x")
        for su in (-1.3, 1.3):
            mb.box(u + su - 0.15, -1.65, 0.75, u + su + 0.15, -1.55, 1.2, M["rubber"], F, sides="-y+x-x")
    mb.box(-w / 2, -d / 2 - 1.6, 0, 6.0, -d / 2, 1.2, M["concrete"])                         # platform dok
    mb.box(-w / 2, -d / 2 - 1.6, 1.2, 6.0, -d / 2 - 1.5, 1.25, M["warn"], sides="-y")
    mb.box(-w / 2 - 0.05, -d / 2 - 2.6, h - 1.2, -w / 2 + 14.5, -d / 2, h - 1.05, M["metal_roof"], bottom=True)   # kanopi dok
    # kantor kecil 2 lantai di kanan depan
    ox0, ox1 = 6.6, w / 2 + 0.06                                    # sedikit menonjol: hindari bidang berimpit dengan dinding gudang
    mb.box(ox0, -d / 2 - 0.2, 0.2, ox1, -d / 2 + 5.0, 6.0, M["wall_w"], sides="-y+x-x+y")
    for u in (7.6, 9.6):
        for z0 in (1.0, 3.8):
            E._win_modern(mb, M, Matrix.Translation((0, -d / 2 - 0.2, 0)), u, z0, 1.4, 1.3, mull=1)
    mb.box(ox0, -d / 2 - 0.2, 6.0, ox1, -d / 2 + 5.0, 6.15, M["slab"])
    signboard(mb, M, F, -1.5, h - 0.55, 10.0, 1.1, "GUDANG LOGISTIK", 0.6, M["navy"], M["text_w"], depth=0.15,
              sub="NUSA EKSPRES", sub_size=0.3)
    # palet & kardus di halaman
    rng = random.Random(4)
    for k in range(5):
        x, y = -9.5 + k * 1.4, -d / 2 - 4.2
        mb.box(x - 0.6, y - 0.5, 0, x + 0.6, y + 0.5, 0.14, M["pallet"])
        for j in range(rng.randint(1, 3)):
            mb.box(x - 0.5, y - 0.42, 0.14 + j * 0.42, x + 0.5, y + 0.42, 0.14 + (j + 1) * 0.42 - 0.02, M["box_c"])
    mb.box(-w / 2 - 0.3, -d / 2 - 12.0, 0, w / 2 + 0.3, -d / 2 - 0.3, 0.02, M["concrete"])   # halaman manuver truk
    ob, col = finish(mb, coll, "logistics_warehouse")
    return dict(visual=ob, collider=col, sockets={"dock_1": (-6.5, -d / 2 - 2.0, 0.0), "dock_2": (-1.5, -d / 2 - 2.0, 0.0),
                                                  "dock_3": (3.5, -d / 2 - 2.0, 0.0), "door": (8.8, -d / 2 - 0.6, 0.0),
                                                  "fiber": (w / 2 - 0.2, -d / 2 + 0.5, 6.0)},
                meta={"footprint_m": [w + 0.6, d + 12.3], "dock_height_m": 1.2, "contract": "B2B logistik: WMS + scanner + CCTV"})


# ------------------------------------------------------------------ BIZ-013 terminal POS (fiktif)
def qris_pos(coll):
    """Terminal kasir EDC + dudukan akrilik 'SCAN BAYAR' dengan pola kotak acak (bukan kode QR asli)."""
    M = mats()
    mb = C.MB("qris_pos", tex_m=0.5)
    mb.box(-0.09, -0.12, 0, 0.09, 0.12, 0.035, M["pos_k"], bottom=True)               # badan EDC
    T = Matrix.Translation((0, 0.02, 0.035)) @ Matrix.Rotation(math.radians(-12), 4, "X")
    mb.box(-0.08, -0.12, 0, 0.08, 0.1, 0.03, M["pos_k"], T)
    mb.box(-0.06, 0.0, 0.03, 0.06, 0.08, 0.032, M["screen"], T, sides="", top=True)
    for i in range(4):
        for j in range(3):
            mb.box(-0.05 + j * 0.035, -0.1 + i * 0.022, 0.03, -0.025 + j * 0.035, -0.084 + i * 0.022, 0.036, M["pos_g"], T)
    mb.box(-0.07, 0.1, 0.035, 0.07, 0.12, 0.06, C.material("M_receipt", "#f4f2ea", 0.7), sides="-y+y+x-x")
    # dudukan akrilik
    S = Matrix.Translation((0.2, 0.02, 0)) @ Matrix.Rotation(math.radians(-15), 4, "X")
    mb.box(0.14, -0.04, 0, 0.26, 0.04, 0.012, M["acrylic"], bottom=True)
    mb.box(-0.06, -0.004, 0, 0.06, 0.004, 0.17, M["acrylic"], S)
    rng = random.Random(13)
    for i in range(9):
        for j in range(9):
            if rng.random() < 0.5 or (i < 3 and j < 3) or (i < 3 and j > 5) or (i > 5 and j < 3):
                mb.box(-0.036 + j * 0.008, -0.0055, 0.045 + i * 0.008, -0.029 + j * 0.008, -0.004, 0.052 + i * 0.008, M["pos_k"], S, sides="-y", top=False)
    mb.box(-0.05, -0.006, 0.13, 0.05, -0.004, 0.16, M["red_b"], S, sides="-y", top=False)
    txt(mb, "SCAN BAYAR", 0.012, M["text_w"], S @ Matrix.Translation((0, -0.0065, 0.14)) @ RX90)
    ob, col = finish(mb, coll, "qris_pos")
    return dict(visual=ob, collider=col, sockets={"counter_top": (0.0, 0.0, 0.0)},
                meta={"note": "prop meja kasir (taruh di permukaan meja warung/minimarket); pola kotak acak, bukan QR/logo pembayaran asli",
                      "fictional": True})


# ------------------------------------------------------------------ ADS (spanduk -> layar LED raksasa)
def _pole(mb, M, x, y, h, r=0.18, m=None):
    mb.cyl(r, 0, h, m or M["galv"], seg=12, M=Matrix.Translation((x, y, 0)), top=True)


def _ad_face(mb, M, x0, x1, z0, z1, y, bg, lines, fg, led=False):
    """Bidang iklan menghadap -Y: latar + teks (baris: (teks, ukuran, z relatif 0..1))."""
    mb.box(x0 - 0.12, y, z0 - 0.12, x1 + 0.12, y + 0.35, z1 + 0.12, M["dark"] if led else M["galv"])
    mb.box(x0, y - 0.02, z0, x1, y, z1, bg, sides="-y", top=False)
    for text, size, zr, m in lines:
        txt(mb, text, size, m or fg, Matrix.Translation(((x0 + x1) / 2, y - 0.03, z0 + (z1 - z0) * zr)) @ RX90)


def ads(coll, level):
    M = mats()
    mb = C.MB("ads_l%d" % level, tex_m=1.0)
    if level == 1:                                    # spanduk kain di antara dua tiang bambu
        for x in (-2.3, 2.3):
            mb.cyl(0.05, 0, 3.0, M["bamboo"], seg=8, M=Matrix.Translation((x, 0, 0)), top=True)
        mb.box(-2.2, -0.01, 1.7, 2.2, 0.01, 2.6, M["cloth_w"], sides="-y+y")
        mb.box(-2.2, -0.015, 1.7, 2.2, -0.01, 1.82, M["red_b"], sides="-y")
        txt(mb, "INTERNET RUMAH  NUSANTARA NET", 0.2, M["red_b"], Matrix.Translation((0, -0.02, 2.22)) @ RX90)
        txt(mb, "PASANG HARI INI", 0.13, M["blue_b"], Matrix.Translation((0, -0.02, 1.92)) @ RX90)
        for x in (-2.2, 2.2):
            for z in (1.7, 2.6):
                E.limb(mb, (x, 0, z), (x + (0.1 if x < 0 else -0.1) * -1, 0, z), 0.006, M["cable"], seg=4)
        meta = {"tier": "L1 Spanduk", "size_m": [4.4, 0.9]}
        sockets = {"front": (0, -1.0, 0)}
    elif level == 2:                                  # billboard cetak tiang tunggal
        _pole(mb, M, 0, 0.2, 7.0, 0.22)
        mb.box(-3.2, 0.05, 6.8, 3.2, 0.55, 7.0, M["galv"])
        _ad_face(mb, M, -3.0, 3.0, 7.1, 10.1, 0.0, M["blue_b"],
                 [("NUSANTARA NET", 0.7, 0.55, M["text_w"]), ("INTERNET CEPAT SAMPAI KAMPUNG", 0.26, 0.25, M["yellow_b"])], M["text_w"])
        mb.box(-3.0, -0.9, 6.95, 3.0, 0.0, 7.0, M["galv"], bottom=True)            # catwalk
        for x in (-2.0, 2.0):
            E.limb(mb, (x, -0.1, 7.0), (x, -1.0, 6.85), 0.03, M["galv"])
            mb.box(x - 0.2, -1.1, 6.75, x + 0.2, -0.9, 6.9, M["led"])
        meta = {"tier": "L2 Billboard", "panel_m": [6.0, 3.0], "height_m": 10.2}
        sockets = {"front": (0, -2.0, 0)}
    elif level == 3:                                  # LED billboard tiang tunggal
        _pole(mb, M, 0, 0.25, 7.5, 0.25)
        _ad_face(mb, M, -3.2, 3.2, 7.6, 11.2, 0.0, M["led_bg"],
                 [("NUSANTARA NET", 0.75, 0.56, M["led_w"]), ("FIBER 100 MBPS", 0.4, 0.22, M["led_w"])], M["led_w"], led=True)
        mb.box(-0.6, -0.4, 0, 0.6, 0.9, 1.2, M["dark"])                             # kabinet kontrol
        meta = {"tier": "L3 LED billboard", "panel_m": [6.4, 3.6], "height_m": 11.3, "emissive": True}
        sockets = {"front": (0, -2.0, 0), "power": (0, -0.4, 0.6)}
    elif level == 4:                                  # papan digital dua muka (V) di tiang tinggi
        _pole(mb, M, 0, 0, 10.0, 0.3)
        for sgn, bg in ((-1, M["led_bg2"]), (1, M["led_bg"])):
            R = Matrix.Translation((0, 0, 0)) @ Matrix.Rotation(math.radians(sgn * 25), 4, "Z")
            T = R @ Matrix.Translation((sgn * 3.6, -0.6, 0))
            mb.box(-3.5, 0.0, 10.0, 3.5, 0.4, 14.2, M["dark"], T)
            mb.box(-3.35, -0.02, 10.15, 3.35, 0.0, 14.05, bg, T, sides="-y", top=False)
            for text, size, zr in (("NUSANTARA NET", 0.7, 0.6), ("CLOUD & DATA CENTER" if sgn > 0 else "INTERNET BISNIS", 0.34, 0.25)):
                txt(mb, text, size, M["led_w"], T @ Matrix.Translation((0, -0.03, 10.15 + 3.9 * zr)) @ RX90)
        mb.box(-0.8, -0.8, 0, 0.8, 0.8, 0.4, M["concrete"])
        meta = {"tier": "L4 Jaringan iklan digital (papan V dua muka)", "panel_m": [7.0, 4.2], "height_m": 14.4, "emissive": True}
        sockets = {"front": (0, -3.0, 0), "power": (0, -0.9, 0.4)}
    else:                                             # layar LED raksasa di rangka baja 4 kaki + kabin kontrol
        for x in (-6.5, 6.5):
            for y in (0.4, 2.4):
                mb.box(x - 0.25, y - 0.25, 0, x + 0.25, y + 0.25, 13.0, M["galv"])
        for z in (3.0, 6.0, 9.0, 12.5):
            mb.box(-6.75, 0.15, z, 6.75, 0.65, z + 0.25, M["galv"])
            mb.box(-6.75, 2.15, z, 6.75, 2.65, z + 0.25, M["galv"])
        _ad_face(mb, M, -7.0, 7.0, 5.0, 12.8, 0.0, M["led_bg3"],
                 [("NUSANTARA NET", 1.45, 0.6, M["led_w"]), ("JARINGAN NASIONAL  #TERHUBUNG", 0.55, 0.26, M["led_w"])], M["led_w"], led=True)
        mb.box(-2.0, 0.8, 0, 2.0, 3.0, 2.8, M["wall_g"])
        E._win_modern(mb, M, Matrix.Translation((0, 0.8, 0)), 0.0, 1.1, 1.4, 1.0, mull=0)
        meta = {"tier": "L5 Platform iklan nasional (layar LED 14 x 7.8 m)", "panel_m": [14.0, 7.8], "height_m": 13.0, "emissive": True}
        sockets = {"front": (0, -4.0, 0), "power": (0, 0.6, 1.0)}
    ob, col = finish(mb, coll, "ads_l%d" % level)
    meta.update({"upgrade_family": "ADS", "brand": "fiktif (NUSANTARA NET)"})
    return dict(visual=ob, collider=col, sockets=sockets, meta=meta)


# ------------------------------------------------------------------ ECOM-011 booth promosi
def promo_booth(coll):
    M = mats()
    mb = C.MB("promo_booth", tex_m=1.0)
    s = 1.5
    for x in (-s, s):
        for y in (-s, s):
            mb.box(x - 0.03, y - 0.03, 0, x + 0.03, y + 0.03, 2.4, M["galv"])
    for k in range(4):
        a0 = [(-s, -s), (s, -s), (s, s), (-s, s)][k]
        a1 = [(-s, -s), (s, -s), (s, s), (-s, s)][(k + 1) % 4]
        mb.face_dir([(a0[0], a0[1], 2.4), (a1[0], a1[1], 2.4), (0, 0, 3.3)], M["tent_w"] if k % 2 else M["tent_b"], (a0[0] + a1[0], a0[1] + a1[1], 1))
        mb.face_dir([(a0[0], a0[1], 2.4), (a1[0], a1[1], 2.4), (a1[0], a1[1], 2.15), (a0[0], a0[1], 2.15)], M["tent_b"],
                    (a0[0] + a1[0], a0[1] + a1[1], 0))
    txt(mb, "NUSANTARA NET", 0.22, M["text_w"], Matrix.Translation((0, -s - 0.01, 2.22)) @ RX90)
    mb.box(-1.1, -0.9, 0, 1.1, -0.4, 0.95, M["blue_b"])                     # meja promo
    mb.box(-1.15, -0.95, 0.95, 1.15, -0.35, 1.0, M["counter"])
    txt(mb, "DAFTAR SEKARANG", 0.13, M["text_w"], Matrix.Translation((0, -0.91, 0.6)) @ RX90)
    mb.box(-0.3, -0.75, 1.0, 0.0, -0.55, 1.2, M["dev_w"])                   # modem contoh
    mb.box(0.2, -0.7, 1.0, 0.5, -0.5, 1.02, M["screen"])                    # tablet
    for x in (-0.6, 0.6):                                                    # kursi
        mb.box(x - 0.2, 0.2, 0.42, x + 0.2, 0.6, 0.46, M["chair"])
        mb.box(x - 0.2, 0.56, 0.46, x + 0.2, 0.6, 0.85, M["chair"])
    mb.box(1.9, -1.2, 0, 2.5, -1.0, 0.08, M["galv"])                        # roll-up banner
    mb.box(2.0, -1.12, 0.08, 2.4, -1.1, 2.0, M["blue_b"], sides="-y+y")
    txt(mb, "PROMO", 0.12, M["yellow_b"], Matrix.Translation((2.2, -1.13, 1.6)) @ RX90)
    txt(mb, "WIFI", 0.12, M["text_w"], Matrix.Translation((2.2, -1.13, 1.35)) @ RX90)
    ob, col = finish(mb, coll, "promo_booth")
    return dict(visual=ob, collider=col, sockets={"front": (0, -2.2, 0)}, meta={"footprint_m": [3.2, 3.2], "brand": "fiktif (NUSANTARA NET)"})
