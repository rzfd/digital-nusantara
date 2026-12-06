"""Kit lingkungan P1 (diminta user 2026-12-06): sungai modular, jembatan, sawah/lahan kosong, balai RW, rumah modern.
Mushola (ENV-006) memakai build_fasilitas.musholla dari folder desain (lihat dn_registry_p1.py).

Grid: jalan P0 = tile 8 x 8 m. Sungai, jembatan dan lahan = 16 x 16 m (2 x 2 tile jalan), pivot di tengah tile.
Profil tebing sungai identik di setiap tepi tile -> varian lurus / belok / pertemuan bisa disambung bebas.
Semua fungsi: fn(coll) -> dict(visual=ob, collider=ob|None, sockets={...}, meta={...})."""
import math, random
import numpy as np
import bpy
from mathutils import Vector, Matrix
import common as C
import texreal as TR
import air_kampung as AK
import build_rumah as BR
import dn_kits as K

RT = 16.0                 # tile sungai / jembatan / lahan
H = RT / 2
WZ = -0.40                # permukaan air sungai modular
BANK_TOP = 6.5            # |s| tempat tebing mulai turun dari z = 0
BANK_FOOT = 4.5           # |s| kaki tebing (z = -0.5)
BED_DEPTH = 1.4           # z dasar di garis tengah = -1.4
RX90 = Matrix.Rotation(math.radians(90), 4, "X")
_M = {}


def mats():
    if _M:
        return _M
    M = _M
    M.update(K.mats())
    R = BR.mats()
    for k, v in R.items():
        M["r_" + k] = v
    M["bridge"] = TR.pbr("M_bridge_concrete", TR.concrete("#b5b0a6", seed=54, stain=0.12), normal=0.4, relief=5)
    M["rail_w"] = C.material("M_bridge_rail", "#e9e5dc", 0.6)
    M["deck_wood"] = TR.pbr("M_footbridge_planks", TR.wood("#8a6440", seed=91, planks=8, vertical=False), normal=0.5, relief=5)
    M["ochre"] = C.material("M_paint_ochre", "#b8954a", 0.55, 0.2)
    M["cable_s"] = C.material("M_steel_cable", "#5b5f62", 0.45, 0.8)
    M["dyke"] = C.material("M_pematang", "#7c7444", 0.95)
    M["chan"] = C.material("M_irrigation_concrete", "#9c978c", 0.9)
    M["chan_w"] = C.material("M_irrigation_water", "#4b5f4f", 0.12)
    M["cascade"] = C.material("M_weir_cascade", "#d9e6e3", 0.35, image=C.tex_noise("T_weir_cascade", "#d5e3e0", amount=0.18, seed=105, blur=1, streaks=0.8))
    M["sign_g"] = C.material("M_sign_green", "#1f5a3a", 0.5)
    M["sign_w"] = C.material("M_sign_white", "#f2f0ea", 0.5)
    M["text_w"] = C.material("M_text_white", "#f6f3ea", 0.5)
    M["text_k"] = C.material("M_text_dark", "#24272b", 0.5)
    M["red"] = C.material("M_paint_red", "#b8302a", 0.55)
    M["flag_r"] = C.material("M_cloth_flag_red", "#cf2f2a", 0.8)
    M["flag_w"] = C.material("M_cloth_flag_white", "#f4f2ec", 0.8)
    M["rubble"] = TR.pbr("M_rubble", TR.concrete("#8f877b", seed=93, stain=0.25, speck=0.2), normal=0.7, relief=7)
    M["brick_b"] = C.material("M_brick_broken", "#9a5a3c", 0.9)
    M["chair"] = C.material("M_plastic_chair", "#3d6fa8", 0.5)
    M["table"] = C.material("M_table_wood", "#7a5232", 0.7)
    M["board_w"] = C.material("M_whiteboard", "#f4f4f0", 0.3)
    M["notice"] = C.material("M_notice_cork", "#9b7a4f", 0.9)
    # rumah modern
    M["roof_grey"] = TR.pbr("M_roof_modern_grey", TR.roof_tiles("#5a5d60", seed=7, slate=True, clean=True), normal=0.35, relief=6)
    M["wall_w"] = TR.pbr("M_wall_modern_white", TR.plaster("#eeebe4", seed=95), normal=0.1, relief=3)
    M["wall_g"] = TR.pbr("M_wall_modern_grey", TR.plaster("#8e9296", seed=96), normal=0.1, relief=3)
    M["wall_c"] = TR.pbr("M_wall_modern_cream", TR.plaster("#e6d9c2", seed=97), normal=0.1, relief=3)
    M["slat"] = TR.pbr("M_wood_slat", TR.wood("#8a5a34", seed=98, planks=10), normal=0.5, relief=5)
    M["stone"] = TR.pbr("M_stone_cladding", TR.concrete("#7d7468", seed=99, stain=0.3, speck=0.35), normal=0.9, relief=9)
    M["alu"] = C.material("M_alu_dark", "#2b2d2f", 0.4, 0.6)
    M["glass_m"] = C.material("M_glass_modern", "#33454f", 0.08)
    M["slab"] = C.material("M_concrete_slab", "#cfcac0", 0.85)
    M["floor_c"] = C.material("M_carport_floor", "#a9a59d", 0.9, image=C.tex_noise("T_carport_floor", "#a7a39b", amount=0.06, seed=101, blur=1))
    M["fence_k"] = C.material("M_fence_black", "#222426", 0.5, 0.4)
    M["tank"] = C.material("M_water_tank", "#2f6fb0", 0.5)
    M["solar"] = C.material("M_solar_heater", "#1d2a44", 0.2, 0.3)
    M["ac"] = C.material("M_ac_unit", "#e8e8e4", 0.5)
    return M


def preview_ground(z):
    """Preview dengan shadow catcher diturunkan ke z (aset yang permukaannya di z <= 0: sungai, sawah, jembatan)."""
    def fn(sc_asset, objs, path, size=512):
        P = __import__("dn_preview")
        sc = P._scene()
        C.render_rig(sc)
        g = bpy.data.objects["RIG_GROUND_" + sc.name]
        g.location.z = z
        return P.preview(sc_asset, objs, path, size=size)
    return fn


def txt(mb, text, size, m, T):
    tm = C.text_mesh(text, size=size, extrude=0.015)
    mb.add_mesh(tm, m, T)
    bpy.data.meshes.remove(tm)


def limb(mb, a, b, r, m, seg=6):
    K.limb(mb, a, b, r, r, m, seg=seg)


def smooth01(x, a, b):
    t = np.clip((np.asarray(x, np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ================================================================ SUNGAI MODULAR (ENV-011)
def river_bed(s):
    """Tinggi dasar/tebing (m) dari |jarak ke garis tengah|; z = 0 di luar BANK_TOP."""
    s = np.abs(np.asarray(s, np.float64))
    bank = -0.5 * smooth01((BANK_TOP - s) / (BANK_TOP - BANK_FOOT), 0, 1)
    u = np.clip(s / BANK_FOOT, 0, 1)
    inner = -0.5 - (BED_DEPTH - 0.5) * (1 - u * u)
    return np.where(s >= BANK_TOP, 0.0, np.where(s >= BANK_FOOT, bank, inner))


def _waterline():
    s = np.linspace(BANK_FOOT, BANK_TOP, 4001)
    return float(s[np.argmin(np.abs(river_bed(s) - WZ))])


def _smin(a, b, k):
    k = np.maximum(k, 1e-6)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


NARROW = 2.0              # kali kecil / anak sungai: jarak diskalakan 2x -> lebar air ~5 m (sungai utama ~10 m)
MEANDER = 1.6             # amplitudo kelokan (m); nol + kemiringan nol di tepi tile -> sambungan tetap lurus


def _meander(t, amp=MEANDER):
    """Geser garis tengah (m) sepanjang t = 0..1: kelok S, nol dan datar di kedua ujung."""
    return amp * np.sin(2 * np.pi * t) * np.sin(np.pi * t) ** 2


def _meander_dt(t, amp=MEANDER):
    a, b = 2 * np.pi * t, np.pi * t
    return amp * (2 * np.pi * np.cos(a) * np.sin(b) ** 2 + np.sin(a) * 2 * np.pi * np.sin(b) * np.cos(b))


def _bank_noise(X, Y):
    """Tepian tidak lurus penggaris: gelombang analitik (sama untuk mesh dan tekstur), nol di tepi tile."""
    n = (np.sin(0.73 * X + 1.31 * Y + 0.4) + np.sin(-1.17 * X + 0.59 * Y + 1.9)
         + 0.6 * np.sin(2.1 * X + 1.7 * Y + 3.1) + 0.6 * np.sin(1.9 * Y - 2.3 * X + 0.7)) / 3.2
    edge_d = np.minimum(H - np.abs(X), H - np.abs(Y))
    return 0.45 * n * smooth01(edge_d, 0.5, 3.0)


def river_field(kind, X, Y):
    """Jarak efektif ke garis tengah (m, skala sungai utama), arah arus satuan (tx, ty) dan
    koordinat sepanjang arus t (0..1, untuk fase riak gelombang)."""
    if kind in ("straight", "narrow"):                  # mengalir sepanjang +Y (tepi -Y -> +Y), kelok S
        k = 1.0 if kind == "straight" else NARROW
        amp = MEANDER if kind == "straight" else MEANDER * 0.6
        t = (Y + H) / RT
        s = np.abs(X - _meander(t, amp)) * k
        tx, ty = _meander_dt(t, amp) / RT, np.ones_like(X)
        m = np.hypot(tx, ty)
        tx, ty = tx / m, ty / m
    elif kind == "widen":                               # transisi kali kecil (tepi -Y) -> sungai (tepi +Y)
        t = (Y + H) / RT
        k = NARROW - (NARROW - 1) * smooth01(t, 0.15, 0.85)
        s = np.abs(X) * k
        tx, ty = np.zeros_like(X), np.ones_like(X)
    elif kind == "bend":                                # masuk dari tepi -Y, keluar ke tepi +X; poros di (+H, -H)
        dx, dy = X - H, Y + H
        r = np.hypot(dx, dy) + 1e-9
        t = np.arctan2(dy, -dx) / (np.pi / 2)
        s = np.abs(r - (H + _meander(np.clip(t, 0, 1), MEANDER * 0.8)))
        tx, ty = dy / r, -dx / r
    elif kind == "junction":                            # sungai utama sepanjang Y + anak sungai sempit dari tepi -X
        s1 = np.abs(X)
        s2 = np.where(X <= 0, np.abs(Y), np.hypot(X, Y)) * NARROW
        rr = np.hypot(X, Y)
        kk = 2.5 * np.clip(1 - rr / 6.0, 0, 1)           # sudut tebing dibulatkan dekat pertemuan saja
        s = _smin(s1, s2, kk)
        wb = smooth01(s1 - s2, -1.5, 1.5)               # 1 = lebih dekat ke anak sungai
        tx, ty = wb, 1 - wb
        tx = np.where(X > -1.0, tx * np.clip(-X / 4.0 + 0.75, 0, 1), tx)
        ty = np.where(X > -1.0, np.maximum(ty, 0.6), ty)
        m = np.hypot(tx, ty) + 1e-9
        tx, ty = tx / m, ty / m
        t = (1 - wb) * (Y + H) / RT + wb * (X + H) / RT
    else:
        raise ValueError(kind)
    s = np.maximum(s + _bank_noise(X, Y), 0)
    return s, tx, ty, t


def _waves(X, Y, t, depth, fade, seed, n_waves=10):
    """Riak gelombang melintang arus: puncak terputus-putus (dash), hanya di air cukup dalam."""
    warp = TR.fbm(X.shape[0], 500 + seed, base=6, octaves=3) - 0.5
    ph = 2 * np.pi * (n_waves * t) + 5.0 * warp
    crest = np.clip((np.cos(ph) - 0.6) / 0.4, 0, 1) ** 2
    dash = smooth01(TR.fbm(X.shape[0], 510 + seed, base=22, octaves=3), 0.5, 0.68)
    deep = np.clip((depth - 0.12) / 0.35, 0, 1)
    return crest * dash * deep * fade, np.cos(ph) * deep * fade


def river(coll, kind, size=512, seed=0):
    M = mats()
    px = RT / size
    cols = -H + (np.arange(size) + 0.5) * px
    rows = H - (np.arange(size) + 0.5) * px              # baris 0 = +Y (image_from_array membalik)
    X, Y = np.meshgrid(cols, rows)
    s, tx, ty, ta = river_field(kind, X, Y)
    edge_d = np.minimum(H - np.abs(X), H - np.abs(Y))
    fade = smooth01(edge_d, 0.3, 1.8)                   # detail acak -> 0 di tepi tile (sambungan mulus)
    swl = _waterline()

    # ---- tekstur tanah: rumput + tanah tebing (+ lumpur di bawah air)
    gr = TR.grass([0.50, 0.55, 0.24], size=size, seed=41 + seed, dry_amt=0.3)
    so = TR.soil_bank(size=size, seed=46 + seed)
    nb = TR.fbm(size, 300 + seed, base=8, octaves=4)
    edge_soil = 6.75 + (nb - 0.5) * 0.9 * fade          # batas rumput/tanah bergerigi, rata di tepi tile
    msoil = 1 - smooth01(s, edge_soil - 0.35, edge_soil + 0.35)
    mud = TR.srgb("#4d4634")
    msub = 1 - smooth01(s, swl - 0.6, swl + 0.2)
    gcol = gr["col"] * (1 - msoil[..., None]) + so["col"] * msoil[..., None]
    gcol = gcol * (1 - msub[..., None]) + mud * msub[..., None]
    ground = {"col": gcol,
              "rough": gr["rough"] * (1 - msoil) + so["rough"] * msoil,
              "height": gr["height"] * (1 - msoil) + so["height"] * msoil}
    mg = TR.pbr("M_river_ground_" + kind, ground, normal=0.5, relief=5)

    # ---- tekstur air (metode yang sama dengan sungai kampung, detail diredam di tepi tile) + riak gelombang
    depth = np.maximum(WZ - river_bed(s), 0)
    ux, uy = tx.astype(np.float32), (-ty).astype(np.float32)   # piksel: kolom = +x, baris turun = -y
    wcol, wrough, wnrm = AK.bake(s - swl, ux, uy, depth, px, 0.0, seed=71 + seed, fade=fade, grain_m=0.12, nrm_k=22.0)
    crest, wave_h = _waves(X, Y, ta, depth, fade, seed)
    hi = (0.20 * crest)[..., None]
    wcol = wcol * (1 - hi) + TR.srgb("#cfe3e0") * hi                # puncak riak memantulkan langit
    wcol = wcol * (1 - 0.06 * np.clip(-wave_h, 0, 1))[..., None]      # lembah sedikit lebih gelap
    gyh, gxh = np.gradient(wave_h * 0.5)
    nv = wnrm * 2 - 1
    nv = nv + np.stack([-gxh * 10.0, gyh * 10.0, np.zeros_like(gxh)], -1)
    nv /= np.linalg.norm(nv, axis=-1, keepdims=True)
    wnrm = nv * 0.5 + 0.5
    wrough = np.clip(wrough + 0.25 * crest[..., None], 0, 1)
    mw = AK.make_material("M_river_water_" + kind, "T_river_water_" + kind, wcol, wrough, wnrm)

    # ---- mesh tanah (grid 0.5 m, UV = posisi di tile) + bidang air
    mb = C.MB("river_" + kind, tex_m=RT)
    n = int(RT / 0.5)
    g = np.linspace(-H, H, n + 1)
    GX, GY = np.meshgrid(g, g)
    sg = river_field(kind, GX, GY)[0]
    Z = river_bed(sg)
    for j in range(n):
        for i in range(n):
            q = [(GX[j, i], GY[j, i], Z[j, i]), (GX[j, i + 1], GY[j, i + 1], Z[j, i + 1]),
                 (GX[j + 1, i + 1], GY[j + 1, i + 1], Z[j + 1, i + 1]), (GX[j + 1, i], GY[j + 1, i], Z[j + 1, i])]
            uv = [((p[0] + H) / RT, (p[1] + H) / RT) for p in q]
            f = mb.face_uv(q, uv, mg)
            f.smooth = True
    mb.face_uv([(-H, -H, WZ), (H, -H, WZ), (H, H, WZ), (-H, H, WZ)], [(0, 0), (1, 0), (1, 1), (0, 1)], mw)
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    for p in ob.data.polygons:
        p.use_smooth = p.material_index == 0
    sockets = {"straight": {"edge_s": (0, -H, 0), "edge_n": (0, H, 0)},
               "narrow": {"edge_s": (0, -H, 0), "edge_n": (0, H, 0)},
               "widen": {"edge_s": (0, -H, 0), "edge_n": (0, H, 0)},
               "bend": {"edge_s": (0, -H, 0), "edge_e": (H, 0, 0)},
               "junction": {"edge_s": (0, -H, 0), "edge_n": (0, H, 0), "edge_w": (-H, 0, 0)}}[kind]
    ww = round(2 * swl, 2)
    width = {"narrow": {"water_width_m": round(ww / NARROW, 2)},
             "junction": {"water_width_m": ww, "branch_water_width_m": round(ww / NARROW, 2)}}.get(kind, {"water_width_m": ww})
    meta = {"tile_m": [RT, RT], "grid": "2 x 2 tile jalan 8 m; pivot tengah tile, z = 0 = permukaan tanah",
            "water_level_z_m": WZ,
            "width_class": {"narrow": "kali kecil (~5 m)", "widen": "transisi kali kecil (~5 m, tepi -Y) -> sungai (~10 m, tepi +Y)"}.get(kind, "sungai (~10 m)"),
            "progression": "kampung" if kind == "narrow" else "kampung -> kelurahan" if kind == "widen" else "kelurahan / kecamatan",
            "bank": "tebing tanah %.1f-%.1f m dari garis tengah (kali kecil: setengahnya)" % (BANK_FOOT, BANK_TOP),
            "flow": {"straight": "-Y -> +Y, kelok S", "narrow": "-Y -> +Y, kelok S", "widen": "-Y -> +Y, melebar", "bend": "masuk tepi -Y, keluar tepi +X",
                     "junction": "utama -Y -> +Y; anak sungai (kali kecil) masuk dari tepi -X"}[kind],
            "connects": {"junction": "edge_s/edge_n -> sungai (v01/v02); edge_w -> kali kecil (v04)",
                         "narrow": "edge_s/edge_n -> kali kecil v04 atau edge_w pertemuan v03",
                         "widen": "edge_s -> kali kecil v04; edge_n -> sungai v01/v02/v03"}.get(kind, "edge_* -> sungai v01/v02/v03 (lebar ~10 m)"),
            "seamless": "profil tebing identik di setiap tepi; kelok, tepian bergelombang dan riak diredam ke nol di tepi tile",
            "collider": "tidak ada: area air ditandai tidak bisa dilewati di grid game",
            "known_issues": ["Tekstur air di-bake per tile (512 px): riak tidak bergerak; animasi aliran perlu shader/flow-map di engine.",
                             "Rumput di tepi tile tidak otomatis menyambung dengan tanah dasar game (warna/tekstur tanah dasar belum ditetapkan)."]}
    meta.update(width)
    return dict(visual=ob, collider=None, sockets=sockets, preview=preview_ground(-1.6), meta=meta)


# ---------------------------------------------------------------- sungai besar bertalud (tile 32 m) + transisi
RT2, H2 = 32.0, 16.0      # tile sungai besar = 4 x 4 tile jalan
WZ_BIG = -1.2             # muka air sungai besar (lebih rendah: turun lewat bendung di tile transisi)
T_FOOT, T_TOP, T_PATH = 10.5, 12.0, 13.5   # kaki talud, bibir talud, tepi jalan inspeksi (m dari garis tengah)
T_BED = -1.8
WEIR_T = 0.8              # posisi bendung di tile transisi (0..1 sepanjang arus)


def talud_bed(d):
    """Penampang sungai besar: talud beton miring 1.5 m (z 0 -> -1.8), dasar melengkung sampai -2.6."""
    d = np.abs(np.asarray(d, np.float64))
    slope = T_BED * (T_TOP - d) / (T_TOP - T_FOOT)
    u = np.clip(d / T_FOOT, 0, 1)
    inner = T_BED - 0.8 * (1 - u * u)
    return np.where(d >= T_TOP, 0.0, np.where(d >= T_FOOT, slope, inner))


def big_field(kind, X, Y):
    """Tinggi tanah, bobot talud c (0 = tebing alami, 1 = talud beton) dan muka air per titik."""
    t = (Y + H2) / RT2
    if kind == "big":
        c = np.ones_like(X)
        h = talud_bed(X)
        wz = np.full_like(X, WZ_BIG)
        k = np.full_like(X, 0.5)
    else:                                                # "big_transition": sungai 10 m (tepi -Y) -> sungai besar (tepi +Y)
        k = 1 - 0.5 * smooth01(t, 0.0, 0.55)
        c = smooth01(t, 0.5, 0.85)
        dn = np.abs(X) * k + _bank_noise(X, Y * 0.5) * (1 - c)
        h = (1 - c) * river_bed(dn) + c * talud_bed(X)
        yw = H2 * (2 * WEIR_T - 1) + 0.3
        wz = np.where(Y < yw, WZ, WZ_BIG)
    return h, c, wz, k, t


def river_big(coll, kind, size=1024, seed=0):
    M = mats()
    px = RT2 / size
    cols = -H2 + (np.arange(size) + 0.5) * px
    rows = H2 - (np.arange(size) + 0.5) * px
    X, Y = np.meshgrid(cols, rows)
    h, c, wz, k, t = big_field(kind, X, Y)
    dX = np.abs(X)
    edge_d = np.minimum(H2 - dX, H2 - np.abs(Y))
    fade = smooth01(edge_d, 0.3, 1.8)
    depth = np.maximum(wz - h, 0)
    # garis air per baris (jarak dari garis tengah ke titik pertama yang kering) -> jarak bertanda untuk bake
    wet = depth > 0
    dwl = np.where(wet.any(1), (np.argmax(~wet[:, size // 2:], axis=1) + 0.5) * px, 0.0)
    sd = dX - dwl[:, None]

    # ---- tekstur tanah: rumput, tanah tebing alami, talud beton berblok, jalan inspeksi, lumut di bawah air
    gr = TR.grass([0.50, 0.55, 0.24], size=size, seed=81 + seed, dry_amt=0.3)
    so = TR.soil_bank(size=size, seed=82 + seed)
    tc = TR.concrete("#a7a297", size=size, seed=83 + seed, stain=0.25, speck=0.12)
    pc = TR.concrete("#bdb7ab", size=size, seed=84 + seed, stain=0.08, speck=0.06)
    nb = TR.fbm(size, 320 + seed, base=12, octaves=4)
    edge_soil = 6.75 + (nb - 0.5) * 0.9 * fade
    m_soil = (1 - smooth01(dX * k, edge_soil - 0.35, edge_soil + 0.35)) * (1 - c)
    m_tal = c * (1 - smooth01(dX, T_TOP - 0.03, T_TOP + 0.03))
    m_path = c * smooth01(dX, T_TOP - 0.03, T_TOP + 0.03) * (1 - smooth01(dX, T_PATH - 0.03, T_PATH + 0.03))
    jy = (np.abs(((Y + H2) % 2.0) - 1.0) > 0.975).astype(np.float64)          # nat blok talud tiap 2 m
    jx = (np.abs(dX - (T_FOOT + T_TOP) / 2) < 0.025).astype(np.float64)
    joint = np.clip(jy + jx, 0, 1) * (dX > T_FOOT) * (dX < T_TOP)
    tcol = tc["col"] * (1 - 0.35 * joint[..., None])
    pj = (np.abs(((Y + H2) % 1.5) - 0.75) > 0.735).astype(np.float64) * m_path   # nat pelat jalan inspeksi
    col = gr["col"]
    col = col * (1 - m_soil[..., None]) + so["col"] * m_soil[..., None]
    col = col * (1 - m_tal[..., None]) + tcol * m_tal[..., None]
    col = col * (1 - m_path[..., None]) + pc["col"] * (1 - 0.3 * pj[..., None]) * m_path[..., None]
    msub = np.clip(depth / 0.3, 0, 1) * 0.85
    under = TR.srgb("#4d4634") * (1 - c[..., None]) + TR.srgb("#4f5a3e") * c[..., None]   # lumpur / lumut talud
    col = col * (1 - msub[..., None]) + under * msub[..., None]
    rough = gr["rough"] * (1 - m_soil - m_tal - m_path) + so["rough"] * m_soil + tc["rough"] * m_tal + pc["rough"] * m_path
    hgt = gr["height"] * (1 - m_soil - m_tal - m_path) + so["height"] * m_soil + (tc["height"] - 0.6 * joint) * m_tal + pc["height"] * m_path
    mg = TR.pbr("M_river_ground_" + kind, {"col": col, "rough": rough, "height": hgt}, normal=0.5, relief=5)

    # ---- air: metode sama + riak + buih bendung
    ux, uy = np.zeros_like(X, np.float32), -np.ones_like(X, np.float32)
    wcol, wrough, wnrm = AK.bake(sd, ux, uy, depth, px, 0.0, seed=91 + seed, fade=fade, grain_m=0.12, nrm_k=22.0)
    crest, wave_h = _waves(X, Y, t, depth, fade, seed, n_waves=20)
    hi = (0.20 * crest)[..., None]
    wcol = wcol * (1 - hi) + TR.srgb("#cfe3e0") * hi
    wcol = wcol * (1 - 0.06 * np.clip(-wave_h, 0, 1))[..., None]
    gyh, gxh = np.gradient(wave_h * 0.5)
    nv = wnrm * 2 - 1 + np.stack([-gxh * 10.0, gyh * 10.0, np.zeros_like(gxh)], -1)
    nv /= np.linalg.norm(nv, axis=-1, keepdims=True)
    wnrm = nv * 0.5 + 0.5
    wrough = np.clip(wrough + 0.25 * crest[..., None], 0, 1)
    yw = H2 * (2 * WEIR_T - 1)
    if kind == "big_transition":                         # buih putih di bawah bendung, memudar ke hilir
        fn = TR.fbm(size, 530 + seed, base=40, octaves=4)
        dy = Y - (yw + 0.3)
        fb = np.where(dy > 0, np.exp(-dy / 2.2), 0) * np.clip((fn - 0.25) * 2.2, 0, 1) * (depth > 0.05)
        fb = np.clip(fb * 1.3, 0, 1)
        wcol = wcol * (1 - fb[..., None]) + TR.srgb("#eef2ee") * fb[..., None]
        wrough = np.clip(wrough + 0.6 * fb[..., None], 0, 1)
    mw = AK.make_material("M_river_water_" + kind, "T_river_water_" + kind, wcol, wrough, wnrm)

    # ---- mesh tanah: grid 0.5 m melintang (kena tepat bibir/kaki talud), 4 m (lurus) / 1 m (transisi) memanjang
    mb = C.MB("river_" + kind, tex_m=RT2)
    gx = np.linspace(-H2, H2, 65)
    gy = np.linspace(-H2, H2, 9 if kind == "big" else 33)
    GX, GY = np.meshgrid(gx, gy)
    Z = big_field(kind, GX, GY)[0]
    for j in range(len(gy) - 1):
        for i in range(len(gx) - 1):
            q = [(GX[j, i], GY[j, i], Z[j, i]), (GX[j, i + 1], GY[j, i + 1], Z[j, i + 1]),
                 (GX[j + 1, i + 1], GY[j + 1, i + 1], Z[j + 1, i + 1]), (GX[j + 1, i], GY[j + 1, i], Z[j + 1, i])]
            f = mb.face_uv(q, [((p[0] + H2) / RT2, (p[1] + H2) / RT2) for p in q], mg)
            f.smooth = True
    def wquad(y0, y1, z):
        mb.face_uv([(-H2, y0, z), (H2, y0, z), (H2, y1, z), (-H2, y1, z)],
                   [(0, (y0 + H2) / RT2), (1, (y0 + H2) / RT2), (1, (y1 + H2) / RT2), (0, (y1 + H2) / RT2)], mw)
    if kind == "big":
        wquad(-H2, H2, WZ_BIG)
        rail_y0 = -H2
    else:
        wquad(-H2, yw + 0.3, WZ)
        wquad(yw + 0.3, H2, WZ_BIG)
        # bendung: mercu beton melintang + tirai air terjun (menghadap hilir +Y)
        mb.box(-T_TOP + 0.1, yw - 0.35, -2.6, T_TOP - 0.1, yw + 0.3, WZ + 0.05, M["bridge"], sides="-y+y")
        mb.face_dir([(-11.7, yw + 0.31, WZ), (11.7, yw + 0.31, WZ), (11.0, yw + 0.31, WZ_BIG), (-11.0, yw + 0.31, WZ_BIG)],
                    M["cascade"], (0, 1, 0))
        rail_y0 = -H2 + RT2 * 0.8
    # pagar pipa di bibir talud + lubang pembuangan (drainase) di talud
    for sx in (-1, 1):
        xr = sx * (T_TOP + 0.2)
        ys = np.clip(np.arange(rail_y0, H2 + 0.01, 2.0), -H2 + 0.1, H2 - 0.1)   # tiang tidak keluar dari tile
        for y in ys:
            mb.box(xr - 0.08, y - 0.08, 0, xr + 0.08, y + 0.08, 1.0, M["bridge"])
        for zz in (0.55, 0.92):
            mb.box(xr - 0.035, ys[0], zz, xr + 0.035, ys[-1], zz + 0.06, M["galv"], sides="-y+x+y-x")
        for y in np.arange(rail_y0 + 4.0, H2 - 1.0, 8.0):
            dd = T_TOP - 1.5 * 0.45 / 1.8
            mb.box(sx * dd - 0.22, y - 0.22, -0.65, sx * dd + 0.22, y + 0.22, -0.25, M["dark"], sides="-y+x+y-x")
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    for p in ob.data.polygons:
        p.use_smooth = p.material_index == 0
    meta = {"tile_m": [RT2, RT2], "grid": "4 x 4 tile jalan 8 m; pivot tengah tile, z = 0 = permukaan tanah",
            "water_level_z_m": WZ_BIG if kind == "big" else {"upstream_-Y": WZ, "downstream_+Y": WZ_BIG},
            "water_width_m": 22.0 if kind == "big" else {"upstream_-Y": round(2 * _waterline(), 2), "downstream_+Y": 22.0},
            "width_class": "sungai besar bertalud (~22 m)" if kind == "big" else "transisi sungai (~10 m, tepi -Y) -> sungai besar (~22 m, tepi +Y)",
            "progression": "kota" if kind == "big" else "kecamatan -> kota",
            "section": "talud beton miring %.1f-%.1f m dari garis tengah, jalan inspeksi beton sampai %.1f m, pagar pipa di bibir talud" % (T_FOOT, T_TOP, T_PATH),
            "flow": "-Y -> +Y",
            "connects": "edge_s/edge_n -> sungai besar v07 atau tepi +Y transisi v06" if kind == "big" else
                        "edge_s -> sungai v01 (tile 16 m, origin di (0, -24) relatif tile ini); edge_n -> sungai besar v07",
            "seamless": "penampang identik di tepi tile; riak/buih diredam ke nol di tepi",
            "collider": "tidak ada: area air ditandai tidak bisa dilewati di grid game",
            "known_issues": ["Tekstur air di-bake per tile (1024 px): riak tidak bergerak; animasi aliran perlu shader/flow-map di engine.",
                             "Tile 32 m: grid game harus menyediakan slot 4 x 4 tile jalan."]}
    if kind == "big_transition":
        meta["weir"] = "bendung beton di y = %.1f m: muka air turun %.1f -> %.1f m, buih di hilir; tirai air terjun menghadap +Y" % (yw, WZ, WZ_BIG)
    return dict(visual=ob, collider=None, sockets={"edge_s": (0, -H2, 0), "edge_n": (0, H2, 0)}, preview=preview_ground(-2.8), meta=meta)


# ================================================================ JEMBATAN (ENV-010)
def _arch(x, rise=0.45, half=H):
    x = np.clip(np.abs(x) / half, 0, 1)
    return rise * 0.5 * (1 + np.cos(math.pi * x))


def bridge_road(coll, span=RT, rise=0.45, piers=(0.0,), abut=6.2, pier_z=-1.5, abut_z=-1.0):
    """Jembatan beton untuk jalan 8 m (aspal 5 m + trotoar 1.5 m), bentang `span` sepanjang X, dek sedikit melengkung."""
    M = mats()
    RW, SW, CH, AZ = K.RW, K.SW, K.CURB_H, K.AZ
    hs = span / 2
    mb = C.MB("bridge_road", tex_m=4.0)
    seg = [(-hs + i, -hs + i + 1) for i in range(int(span))]
    hw = RW + SW
    for (x0, x1) in seg:
        mb.face([(x0, -RW, AZ), (x1, -RW, AZ), (x1, RW, AZ), (x0, RW, AZ)], M["asphalt"])
        for s in (-1, 1):
            ya, yb = sorted((s * RW, s * hw))
            mb.box(x0, ya, 0, x1, yb, CH, M["walk"], sides="")
            mb.box(x0, ya, 0, x1, yb, CH, M["curb"], sides="+y" if s < 0 else "-y", top=False)
        # pelat dek: sisi luar (fascia) + bawah
        mb.box(x0, -hw - 0.15, -0.35, x1, hw + 0.15, 0.0, M["bridge"], sides="-y+y", top=False, bottom=True)
        # marka putus 2 m / jeda 2 m, selaras dengan tile jalan (dash pada -7..-5, -3..-1, 1..3, 5..7)
        c = (x0 + x1) / 2
        if ((c + hs) % 4.0) >= 1.0 and ((c + hs) % 4.0) <= 3.0:
            mb.face([(x0, -0.07, AZ + 0.003), (x1, -0.07, AZ + 0.003), (x1, 0.07, AZ + 0.003), (x0, 0.07, AZ + 0.003)], M["mark"])
    # nat paving trotoar tiap 1 m
    for xi in range(-int(hs) + 1, int(hs)):
        for s in (-1, 1):
            ya, yb = sorted((s * RW, s * hw))
            mb.face([(xi - 0.015, ya, CH + 0.002), (xi + 0.015, ya, CH + 0.002), (xi + 0.015, yb, CH + 0.002), (xi - 0.015, yb, CH + 0.002)], M["joint"])
    # pagar: tiang beton tiap 2 m + 2 pipa putih, pilar ujung lebih besar
    for s in (-1, 1):
        yr = s * (hw + 0.02)
        for xi in range(-int(hs), int(hs) + 1, 2):
            big = abs(xi) in (int(hs) - 2, int(hs))
            r = 0.2 if big else 0.09
            mb.box(xi - r, yr - r, CH, xi + r, yr + r, 1.05 if big else 0.95, M["bridge"] if big else M["rail_w"])
        for (x0, x1) in seg:
            for zz in (0.5, 0.9):
                mb.box(x0, yr - 0.04, zz, x1, yr + 0.04, zz + 0.07, M["rail_w"], sides="-y+y")
    # lengkung dek: geser semua verteks dek mengikuti _arch(x)
    for v in mb.bm.verts:
        v.co.z += float(_arch(v.co.x, rise, hs))
    # pilar (dinding pilar + kolom bulat di kedua ujung) + kepala jembatan (abutment) di tebing
    for xp in piers:
        zb0 = float(_arch(xp, rise, hs)) - 0.35
        mb.box(xp - 0.35, -hw + 0.3, pier_z, xp + 0.35, hw - 0.3, zb0, M["bridge"], sides="-y+x+y-x", top=False)
        for s in (-1, 1):
            mb.cyl(0.35, pier_z, zb0, M["bridge"], seg=10, M=Matrix.Translation((xp, s * (hw - 0.3), 0)), top=False, smooth=True)
    for s in (-1, 1):
        xa = s * abut
        zt = float(_arch(xa, rise, hs)) - 0.35
        mb.box(xa - 0.4, -hw - 0.15, abut_z, xa + 0.4, hw + 0.15, zt, M["bridge"], sides="-y+x+y-x", top=False)
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    col = C.make_collider(ob, "bridge_collider", coll, dims=(span, 2 * hw + 0.3, 1.5))
    big = span > RT
    return dict(visual=ob, collider=col, sockets={"edge_w": (-hs, 0, 0), "edge_e": (hs, 0, 0)}, preview=preview_ground(pier_z), meta={
        "span_m": span, "road_width_m": 2 * RW, "sidewalk_width_m": SW, "deck_rise_m": rise, "piers_x_m": list(piers),
        "place_on": ("dn_env_river_modular_l00_v07 (sungai besar bertalud)" if big else "dn_env_river_modular_l00_v01")
                    + " dengan origin sama (sungai sepanjang Y, jembatan sepanjang X)",
        "snap": "ujung dek z = 0 di x = +-%g m, menyambung dengan tile jalan lurus (marka putus selaras)" % hs})


def bridge_foot(coll):
    """Jembatan gantung pejalan kaki untuk gang 2 m: dek papan kayu, menara oker, kabel baja + penggantung."""
    M = mats()
    mb = C.MB("bridge_foot", tex_m=2.0)
    dw = 0.8                                            # setengah lebar dek
    def zdeck(x):
        return 0.10 + float(_arch(x, rise=0.30))
    for i in range(int(RT)):
        x0, x1 = -H + i, -H + i + 1
        z0, z1 = zdeck(x0), zdeck(x1)
        mb.face([(x0, -dw, z0), (x1, -dw, z1), (x1, dw, z1), (x0, dw, z0)], M["deck_wood"])
        for s in (-1, 1):                               # balok tepi dek
            y = s * (dw + 0.05)
            mb.face_dir([(x0, y - 0.05, z0 - 0.18), (x1, y - 0.05, z1 - 0.18), (x1, y - 0.05, z1 + 0.02), (x0, y - 0.05, z0 + 0.02)], M["ochre"], (0, -1, 0))
            mb.face_dir([(x0, y + 0.05, z0 - 0.18), (x1, y + 0.05, z1 - 0.18), (x1, y + 0.05, z1 + 0.02), (x0, y + 0.05, z0 + 0.02)], M["ochre"], (0, 1, 0))
        xm = (x0 + x1) / 2                              # gelagar melintang
        mb.box(xm - 0.05, -dw - 0.1, zdeck(xm) - 0.2, xm + 0.05, dw + 0.1, zdeck(xm) - 0.02, M["ochre"])
    # pelat pendekat beton
    for s in (-1, 1):
        mb.box(min(s * 6.6, s * H), -1.0, 0, max(s * 6.6, s * H), 1.0, 0.10, M["concrete"])
    # menara portal di x = +-6.6
    tz = 3.0
    for s in (-1, 1):
        xt = s * 6.6
        for y in (-1.05, 1.05):
            mb.box(xt - 0.12, y - 0.12, 0, xt + 0.12, y + 0.12, tz, M["ochre"])
        mb.box(xt - 0.14, -1.2, tz - 0.25, xt + 0.14, 1.2, tz, M["ochre"])
        mb.box(xt - 0.3, -1.35, 0, xt + 0.3, 1.35, 0.25, M["concrete"])
    # kabel utama (parabola antar menara) + kabel belakang ke angkur
    def zc(x):
        return 1.15 + (tz - 0.1 - 1.15) * (x / 6.6) ** 2
    for y in (-1.05, 1.05):
        xs = np.linspace(-6.6, 6.6, 14)
        for a, b in zip(xs, xs[1:]):
            limb(mb, (a, y, zdeck(a) + zc(a)), (b, y, zdeck(b) + zc(b)), 0.025, M["cable_s"])
        for s in (-1, 1):
            limb(mb, (s * 6.6, y, tz - 0.1), (s * 7.85, y * 1.15, 0.12), 0.025, M["cable_s"])
            mb.box(s * 7.85 - 0.2, y * 1.15 - 0.2, 0, s * 7.85 + 0.2, y * 1.15 + 0.2, 0.25, M["concrete"])
        # penggantung tiap 1 m + pegangan tangan
        for x in np.arange(-5.5, 5.6, 1.0):
            limb(mb, (x, y, zdeck(x)), (x, y, zdeck(x) + zc(x)), 0.012, M["cable_s"], seg=4)
        xs2 = np.linspace(-6.6, 6.6, 14)
        for a, b in zip(xs2, xs2[1:]):
            limb(mb, (a, y * 0.86, zdeck(a) + 0.95), (b, y * 0.86, zdeck(b) + 0.95), 0.018, M["cable_s"], seg=4)
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    col = C.make_collider(ob, "bridge_collider", coll, dims=(RT, 2.2, 1.4))
    return dict(visual=ob, collider=col, sockets={"edge_w": (-H, 0, 0), "edge_e": (H, 0, 0)}, meta={
        "span_m": RT, "deck_width_m": 2 * dw, "tower_height_m": tz,
        "place_on": "dn_env_river_modular_l00_v01 dengan origin sama (sungai sepanjang Y, jembatan sepanjang X)",
        "snap": "pelat pendekat z = 0.1 di x = +-8 m untuk gang 2 m (dn_env_sidewalk_alley_l00_v03)"})


# ================================================================ SAWAH / LAHAN KOSONG (ENV-016)
def field_sawah(coll):
    """Petak sawah 16 x 16 m: 4 petak (3 padi tua, 1 padi muda), pematang, saluran irigasi beton, orang-orangan sawah."""
    M = mats()
    m_old = TR.pbr("M_sawah", TR.paddy(512, seed=48), normal=0.5, relief=5)
    m_young = TR.pbr("M_sawah_muda", TR.paddy(512, seed=49, young=True), normal=0.5, relief=5)
    mb = C.MB("field_sawah", tex_m=4.0)
    ch0, ch1 = H - 1.0, H - 0.35                        # saluran irigasi di sisi +Y
    pd = 0.35                                           # lebar pematang
    xs = [(-H, 0.0), (0.0, H)]
    ys = [(-H, -0.2), (-0.2, ch0)]
    for ix, (xa, xb) in enumerate(xs):
        for iy, (ya, yb) in enumerate(ys):
            m = m_young if (ix, iy) == (1, 0) else m_old
            mb.face([(xa + pd / 2, ya + pd / 2, -0.04), (xb - pd / 2, ya + pd / 2, -0.04), (xb - pd / 2, yb - pd / 2, -0.04), (xa + pd / 2, yb - pd / 2, -0.04)], m)
    # pematang (tanah berumput) di semua batas petak
    for x in (-H, 0.0, H):
        mb.box(x - pd / 2, -H, -0.05, x + pd / 2, ch0, 0.16, M["dyke"], sides="-x+x")
    for y in (-H, -0.2, ch0):
        mb.box(-H, y - pd / 2, -0.05, H, y + pd / 2, 0.16, M["dyke"], sides="-y+y")
    # saluran irigasi beton
    mb.box(-H, ch0, -0.3, H, ch0 + 0.08, 0.18, M["chan"])
    mb.box(-H, ch1 - 0.08, -0.3, H, ch1, 0.18, M["chan"])
    mb.face([(-H, ch0 + 0.08, 0.02), (H, ch0 + 0.08, 0.02), (H, ch1 - 0.08, 0.02), (-H, ch1 - 0.08, 0.02)], M["chan_w"])
    mb.face([(-H, ch1, 0.0), (H, ch1, 0.0), (H, H, 0.0), (-H, H, 0.0)], M["dyke"])
    for x in (-4.0, 4.0):                               # pintu air kecil
        mb.box(x - 0.25, ch0 - 0.05, 0.0, x + 0.25, ch0 + 0.12, 0.45, M["chan"])
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    FS = __import__("build_fasilitas")
    FS.orang_sawah(coll, FS.mats(), (3.4, -3.6, 0))
    col = C.make_collider(ob, "field_collider", coll, dims=(RT, RT, 0.2))
    return dict(collider=col, sockets={"entry": (0, -H, 0), "edge_n": (0, H, 0)}, preview=preview_ground(-0.3), meta={
        "tile_m": [RT, RT], "plots": "4 petak +-7.6 m, pematang 0.35 m, saluran irigasi beton di sisi +Y",
        "walkable": "pematang saja; petak sawah tidak untuk bangunan"})


def field_empty(coll, seed=5):
    """Lahan kosong 16 x 16 m: rumput kering + tanah terbuka, tumpukan puing, patok batas, papan 'TANAH DIJUAL'."""
    M = mats()
    size = 512
    gr = TR.grass([0.56, 0.55, 0.26], size=size, seed=61, dry_amt=0.9, lush=0.7)
    so = TR.soil_bank(size=size, seed=62)
    n = TR.fbm(size, 63, base=3, octaves=5)
    tr = np.zeros((size, size), np.float32)             # jejak ban di tengah
    xx = np.arange(size)
    for c in (0.44, 0.56):
        tr[:, :] = np.maximum(tr, np.exp(-((xx[None, :] / size - c) / 0.012) ** 2))
    msoil = np.clip(smooth01(n, 0.55, 0.7) + 0.8 * tr * smooth01(np.arange(size)[:, None] / size, 0.35, 0.6), 0, 1)
    tex = {"col": gr["col"] * (1 - msoil[..., None]) + so["col"] * msoil[..., None],
           "rough": gr["rough"] * (1 - msoil) + so["rough"] * msoil,
           "height": gr["height"] * (1 - msoil) + so["height"] * msoil}
    mg = TR.pbr("M_lot_ground", tex, normal=0.5, relief=5)
    mb = C.MB("field_empty", tex_m=RT)
    mb.face_uv([(-H, -H, 0.01), (H, -H, 0.01), (H, H, 0.01), (-H, H, 0.01)], [(0, 0), (1, 0), (1, 1), (0, 1)], mg)
    rng = random.Random(seed)
    # tumpukan puing + bata pecah
    for k in range(9):
        mb.blob((3.5 + rng.uniform(-1.4, 1.4), 3.2 + rng.uniform(-1.0, 1.0), 0.05), rng.uniform(0.35, 0.8), M["rubble"], subdiv=1, jitter=0.3, squash=0.45, seed=200 + k)
    for k in range(14):
        x, y, a = 3.5 + rng.uniform(-2.2, 2.2), 3.2 + rng.uniform(-1.8, 1.8), rng.uniform(0, 3.14)
        Tm = Matrix.Translation((x, y, 0.02)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(rng.uniform(-0.4, 0.4), 4, "X")
        mb.box(-0.11, -0.05, 0, 0.11, 0.05, 0.06, M["brick_b"], Tm)
    # patok batas (beton, ujung merah) di keempat sudut
    for sx in (-1, 1):
        for sy in (-1, 1):
            Tm = Matrix.Translation((sx * (H - 0.3), sy * (H - 0.3), 0))
            mb.box(-0.07, -0.07, 0, 0.07, 0.07, 0.5, M["concrete"], Tm)
            mb.box(-0.072, -0.072, 0.4, 0.072, 0.072, 0.52, M["red"], Tm)
    # papan "TANAH DIJUAL" menghadap -Y
    sx0, sy0 = -3.0, -H + 1.2
    for px in (sx0 - 0.9, sx0 + 0.9):
        mb.box(px - 0.04, sy0 - 0.04, 0, px + 0.04, sy0 + 0.04, 1.95, M["galv"])
    mb.box(sx0 - 1.1, sy0 - 0.03, 1.15, sx0 + 1.1, sy0 + 0.03, 1.9, M["sign_w"], sides="-y+y+x-x")
    mb.box(sx0 - 1.1, sy0 - 0.035, 1.15, sx0 + 1.1, sy0 - 0.03, 1.27, M["red"], sides="-y")
    txt(mb, "TANAH DIJUAL", 0.26, M["red"], Matrix.Translation((sx0, sy0 - 0.04, 1.62)) @ RX90)
    txt(mb, "HUB. PEMILIK", 0.14, M["text_k"], Matrix.Translation((sx0, sy0 - 0.04, 1.36)) @ RX90)
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    for k, (x, y) in enumerate(((-5, 4), (-6, -2), (5.5, -5), (1, -6.5), (-1.5, 6), (6.5, 1), (-4, -5.5), (0.5, 2))):
        t = K.grass_tuft(coll, seed=11 + k)["visual"]
        for c in list(t.children):                       # collider rumput tidak dipakai (lahan tanpa collider)
            bpy.data.objects.remove(c)
        t.location = (x, y, 0)
        s = 0.8 + 0.5 * ((k * 37) % 10) / 10
        t.scale = (s, s, s)
        t.data.transform(Matrix.Diagonal((s, s, s, 1)))
        t.scale = (1, 1, 1)
    return dict(collider=None, sockets={"entry": (0, -H, 0)}, meta={
        "tile_m": [RT, RT], "walkable": "ya; lahan kosong siap dibangun (placeholder lot)",
        "collider": "tidak ada: lahan datar, tanda sebagai tile bisa dibangun di grid game"})


# ================================================================ BALAI RW (ENV-007)
def balai_rw(coll):
    """Balai warga RW: pendopo semi-terbuka 11 x 7.5 m, atap limas terakota, dinding belakang + kursi plastik,
    papan nama berkaki di halaman (papan di dinding tertutup teritis dari sudut kamera isometrik)."""
    M = mats()
    w, d, pl, hh = 11.0, 7.5, 0.45, 3.2
    zt = pl + hh
    mb = C.MB("balai_rw", tex_m=2.0)
    mb.box(-w / 2 - 0.3, -d / 2 - 1.8, 0, w / 2 + 0.3, d / 2 + 0.3, pl, M["r_plinth"])       # lantai + teras
    mb.face([(-w / 2 - 0.3, -d / 2 - 1.8, pl + 0.002), (w / 2 + 0.3, -d / 2 - 1.8, pl + 0.002), (w / 2 + 0.3, d / 2 + 0.3, pl + 0.002), (-w / 2 - 0.3, d / 2 + 0.3, pl + 0.002)], M["r_tile"])
    for k in range(3):                                                                        # anak tangga depan
        y1 = -d / 2 - 1.8 - 0.32 * k
        mb.box(-1.3, y1 - 0.32, 0, 1.3, y1, pl - 0.15 * (k + 1), M["r_plinth"])
    # dinding belakang penuh (2 jendela) + dinding samping setengah tinggi
    mb.box(-w / 2, d / 2 - 0.2, pl, w / 2, d / 2, zt, M["r_wall2"])
    Fb = BR.facade_M("back", w, d)
    for u in (-3.0, 3.0):
        BR.window(mb, Fb, u, pl + 1.0, 1.1, 1.25, {k[2:]: v for k, v in M.items() if k.startswith("r_")})
    for s in (-1, 1):
        mb.box(s * w / 2 - 0.1, -d / 2, pl, s * w / 2 + 0.1, d / 2 - 0.2, pl + 1.0, M["r_wall2"])
        mb.box(s * w / 2 - 0.14, -d / 2, pl + 1.0, s * w / 2 + 0.14, d / 2 - 0.2, pl + 1.08, M["r_fascia"])
    # tiang
    for x in (-w / 2, -w / 4, 0.0, w / 4, w / 2):
        for y in (-d / 2, d / 2 - 0.1):
            mb.box(x - 0.14, y - 0.14, pl, x + 0.14, y + 0.14, zt, M["r_post"])
    for y in (-d / 4 + 0.4, d / 4 - 0.4):
        for x in (-w / 2, w / 2):
            mb.box(x - 0.14, y - 0.14, pl, x + 0.14, y + 0.14, zt, M["r_post"])
    mb.box(-w / 2 - 0.15, -d / 2 - 0.15, zt - 0.3, w / 2 + 0.15, d / 2 + 0.15, zt, M["r_fascia"], sides="-y+x+y-x")   # ring balok
    BR.hip_roof(mb, w, d, zt, 0.9, (min(w, d) / 2 + 0.9) * 0.72, M["r_roof_t"], M["r_ridge_t"], M["r_fascia"])
    # isi: kursi plastik biru + meja + papan tulis
    for r in range(3):
        for c in range(6):
            x, y = -3.2 + c * 1.1, -1.4 + r * 1.0
            Tm = Matrix.Translation((x, y, pl))
            mb.box(-0.22, -0.22, 0.42, 0.22, 0.22, 0.47, M["chair"], Tm)
            mb.box(-0.22, 0.17, 0.47, 0.22, 0.22, 0.9, M["chair"], Tm)
            for lx in (-0.18, 0.18):
                for ly in (-0.18, 0.18):
                    mb.box(lx - 0.02, ly - 0.02, 0, lx + 0.02, ly + 0.02, 0.42, M["chair"], Tm)
    mb.box(-1.2, 1.9, pl, 1.2, 2.6, pl + 0.76, M["table"])
    mb.box(-1.4, d / 2 - 0.24, pl + 1.0, 1.4, d / 2 - 0.2, pl + 2.2, M["board_w"], sides="-y+x-x")
    # papan pengumuman di dinding samping kiri luar
    mb.box(-w / 2 - 0.16, -1.0, pl + 1.2, -w / 2 - 0.12, 1.0, pl + 2.2, M["notice"], sides="-x+y-y")
    # papan nama berkaki di halaman depan
    sx, sy = 3.0, -d / 2 - 3.6
    for px in (sx - 1.35, sx + 1.35):
        mb.box(px - 0.05, sy - 0.05, 0, px + 0.05, sy + 0.05, 2.05, M["galv"])
    mb.box(sx - 1.5, sy - 0.03, 1.2, sx + 1.5, sy + 0.03, 2.0, M["sign_g"], sides="-y+y+x-x")
    txt(mb, "BALAI WARGA", 0.3, M["text_w"], Matrix.Translation((sx, sy - 0.04, 1.68)) @ RX90)
    txt(mb, "RW 02", 0.22, M["text_w"], Matrix.Translation((sx, sy - 0.04, 1.36)) @ RX90)
    # tiang bendera merah putih
    fx, fy = -4.5, -d / 2 - 3.2
    mb.box(fx - 0.5, fy - 0.5, 0, fx + 0.5, fy + 0.5, 0.25, M["r_plinth"])
    limb(mb, (fx, fy, 0.25), (fx, fy, 6.5), 0.04, M["galv"])
    mb.box(fx + 0.04, fy - 0.01, 5.85, fx + 1.24, fy + 0.01, 6.15, M["flag_r"], sides="-y+y")
    mb.box(fx + 0.04, fy - 0.01, 5.55, fx + 1.24, fy + 0.01, 5.85, M["flag_w"], sides="-y+y")
    ob = mb.finish(coll)
    ob.location = (0, 0, 0)
    col = C.make_collider(ob, "balai_collider", coll)
    return dict(visual=ob, collider=col, sockets={"door": (0.0, -d / 2 - 2.9, 0.0), "fiber": (w / 2 + 0.2, d / 2 - 0.4, 3.2)},
                meta={"footprint_m": [w, d], "roof": "limas terakota", "open_sides": "depan terbuka, samping setengah tinggi"})


# ================================================================ RUMAH MODERN (ENV-003)
def _win_modern(mb, M, F, u, z0, ww, wh, mull=1):
    """Jendela modern: kusen aluminium gelap tipis, kaca besar, mullion vertikal."""
    s = "-y+x-x"
    mb.box(u - ww / 2 - 0.06, -0.05, z0 - 0.06, u + ww / 2 + 0.06, 0.0, z0 + wh + 0.06, M["alu"], F, sides=s)
    mb.box(u - ww / 2, -0.07, z0, u + ww / 2, -0.04, z0 + wh, M["glass_m"], F, sides=s, top=False)
    for k in range(1, mull + 1):
        x = u - ww / 2 + ww * k / (mull + 1)
        mb.box(x - 0.025, -0.08, z0, x + 0.025, -0.05, z0 + wh, M["alu"], F, sides=s)


def _door_modern(mb, M, F, u, z0, dw=1.0, dh=2.3):
    s = "-y+x-x"
    mb.box(u - dw / 2 - 0.06, -0.05, z0, u + dw / 2 + 0.06, 0.0, z0 + dh + 0.06, M["alu"], F, sides=s)
    mb.box(u - dw / 2, -0.08, z0, u + dw / 2, -0.04, z0 + dh, M["slat"], F, sides=s)
    mb.box(u + dw / 2 - 0.14, -0.12, z0 + 0.8, u + dw / 2 - 0.1, -0.08, z0 + 1.5, M["steel"], F, sides=s)


def _slats(mb, M, F, u0, u1, z0, z1, gap=0.12):
    """Panel kisi kayu vertikal (aksen fasad)."""
    u = u0
    while u + 0.06 <= u1:
        mb.box(u, -0.10, z0, u + 0.06, -0.02, z1, M["slat"], F, sides="-y+x-x")
        u += gap


def _gable_roof(mb, M, w, d, z, over, pitch_deg, mroof):
    """Atap pelana, bubungan sepanjang Y (segitiga gable menghadap depan)."""
    a, b = w / 2 + over, d / 2 + over
    h = (w / 2) * math.tan(math.radians(pitch_deg))
    zr = z + h
    dz = over * math.tan(math.radians(pitch_deg))
    mb.face([(-a, -b, z - dz), (0, -b, zr), (0, b, zr), (-a, b, z - dz)], mroof)
    mb.face([(0, -b, zr), (a, -b, z - dz), (a, b, z - dz), (0, b, zr)], mroof)
    mb.face([(-a, b, z - dz), (0, b, zr), (0, -b, zr), (-a, -b, z - dz)], M["r_fascia"])      # plafon bawah
    mb.face([(0, b, zr), (a, b, z - dz), (a, -b, z - dz), (0, -b, zr)], M["r_fascia"])
    for y in (-b, b):                                                                          # lisplang miring
        for sx in (-1, 1):
            p0, p1 = Vector((sx * a, y, z - dz)), Vector((0, y, zr))
            v = p1 - p0
            Mx = Matrix.Translation(p0) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
            mb.box(-0.05, -0.05, 0, 0.05, 0.05, v.length, M["alu"], Mx, sides="-y+x+y-x", top=False)
    mb.box(-0.08, -b - 0.02, zr - 0.04, 0.08, b + 0.02, zr + 0.08, M["alu"])
    return h


def _carport_fence(mb, M, x0, x1, y_front, y_house, gate=(None, None)):
    """Lantai carport + pagar kisi horizontal hitam di atas tembok rendah, dengan bukaan pintu pagar."""
    mb.box(x0, y_front, 0, x1, y_house, 0.08, M["floor_c"])
    g0, g1 = gate
    segs = [(x0, x1)] if g0 is None else [(x0, g0), (g1, x1)]
    for a, b in segs:
        if b - a < 0.3:
            continue
        mb.box(a, y_front - 0.1, 0, b, y_front + 0.1, 0.55, M["wall_g"])
        for k in range(6):
            z = 0.62 + k * 0.13
            mb.box(a, y_front - 0.03, z, b, y_front + 0.03, z + 0.06, M["fence_k"], sides="-y+y")
        for x in (a, b):
            mb.box(x - 0.12, y_front - 0.12, 0, x + 0.12, y_front + 0.12, 1.45, M["wall_g"])


def house_modern(coll, variant):
    M = mats()
    RM = {k[2:]: v for k, v in M.items() if k.startswith("r_")}
    mb = C.MB("house_modern_%d" % variant, tex_m=2.0)
    pl = 0.3
    if variant == 1:
        # --- Rumah minimalis 1 lantai: atap pelana abu, fasad putih + bingkai abu, kisi kayu, carport kanopi datar
        w, d, hh = 7.0, 9.0, 3.3
        zt = pl + hh
        mb.box(-w / 2 - 0.15, -d / 2 - 0.15, 0, w / 2 + 0.15, d / 2 + 0.15, pl, M["r_plinth"])
        mb.box(-w / 2, -d / 2, pl, w / 2, d / 2, zt, M["wall_w"], top=False)
        Ff = BR.facade_M("front", w, d)
        mb.box(-w / 2 - 0.05, -0.25, pl, -0.2, 0.0, zt, M["wall_g"], Ff, sides="-y+x-x", top=True)   # bingkai aksen abu
        _win_modern(mb, M, Ff, -1.85, pl + 0.6, 2.2, 1.8, mull=2)
        _door_modern(mb, M, Ff, 1.2, pl)
        _slats(mb, M, Ff, 2.0, 3.3, pl + 0.3, zt - 0.2)
        mb.box(0.3, -1.4, zt - 0.85, 3.5, 0.0, zt - 0.72, M["slab"], Ff)                            # kanopi datar pintu
        for side in ("right", "left"):
            F = BR.facade_M(side, w, d)
            for u in (-2.4, 2.4):
                _win_modern(mb, M, F, u, pl + 1.0, 1.0, 1.2, mull=0)
        _gable_roof(mb, M, w, d, zt, 0.6, 28, M["roof_grey"])
        hgab = (w / 2) * math.tan(math.radians(28))
        for y in (-d / 2, d / 2):                                                                  # dinding segitiga
            s = -1 if y < 0 else 1
            mb.face_dir([(-w / 2, y, zt), (w / 2, y, zt), (0, y, zt + hgab)], M["wall_g"], (0, s, 0))
        # carport kanopi datar di kanan
        cx0, cx1 = w / 2 + 0.1, w / 2 + 3.3
        _carport_fence(mb, M, -w / 2 - 0.4, cx1, -d / 2 - 4.0, -d / 2 + 0.5, gate=(cx0 - 0.2, cx1 - 0.2))
        mb.box(cx0, -d / 2 - 3.2, 2.7, cx1 + 0.2, d / 2 - 3.0, 2.85, M["slab"], bottom=True)
        for (x, y) in ((cx1, -d / 2 - 3.0), (cx1, d / 2 - 3.2)):
            mb.box(x - 0.06, y - 0.06, 0, x + 0.06, y + 0.06, 2.7, M["fence_k"])
        door = (1.2, -d / 2 - 1.8, 0)
        fiber = (w / 2 - 0.2, -d / 2 + 0.6, 3.0)
        desc = {"footprint_m": [w + 3.3, d], "roof": "pelana abu (genteng metal)", "floors": 1}
    elif variant == 2:
        # --- Rumah minimalis 2 lantai: lantai atas menjorok di atas carport, atap datar + parapet, balkon kaca, toren
        w, d, h1, h2 = 8.0, 10.0, 3.2, 3.0
        z1 = pl + h1
        z2 = z1 + 0.25 + h2
        gx = 1.2                                                                                   # batas ruang / carport
        mb.box(-w / 2 - 0.15, -d / 2 - 0.15, 0, w / 2 + 0.15, d / 2 + 0.15, pl, M["r_plinth"])
        mb.box(-w / 2, -d / 2 + 1.0, pl, gx, d / 2, z1, M["wall_w"], top=False)                    # lantai bawah (mundur 1 m)
        mb.box(gx, -d / 2 + 4.0, pl, w / 2, d / 2, z1, M["wall_w"], top=False)                     # ruang belakang carport
        mb.box(-w / 2 - 0.1, -d / 2 - 0.1, z1, w / 2 + 0.1, d / 2 + 0.1, z1 + 0.25, M["slab"], bottom=True)   # pelat lantai
        mb.box(-w / 2, -d / 2, z1 + 0.25, w / 2, d / 2, z2, M["wall_w"], top=False)                # lantai atas
        mb.box(-w / 2 - 0.15, -d / 2 - 0.15, z2, w / 2 + 0.15, d / 2 + 0.15, z2 + 0.15, M["slab"], bottom=True)
        for (x0, y0, x1, y1) in ((-w / 2 - 0.15, -d / 2 - 0.15, w / 2 + 0.15, -d / 2 + 0.05), (-w / 2 - 0.15, d / 2 - 0.05, w / 2 + 0.15, d / 2 + 0.15),
                                 (-w / 2 - 0.15, -d / 2 - 0.15, -w / 2 + 0.05, d / 2 + 0.15), (w / 2 - 0.05, -d / 2 - 0.15, w / 2 + 0.15, d / 2 + 0.15)):
            mb.box(x0, y0, z2 + 0.15, x1, y1, z2 + 0.75, M["wall_g"])                              # parapet
        Fd = Matrix.Translation((0, 1.0, 0)) @ BR.facade_M("front", w, d)                         # fasad bawah (mundur 1 m)
        _win_modern(mb, M, Fd, -2.4, pl + 0.6, 1.8, 1.9, mull=1)
        _door_modern(mb, M, Fd, -0.3, pl)
        Fu = BR.facade_M("front", w, d)
        mb.box(-w / 2 - 0.05, -0.2, z1 + 0.25, -0.6, 0.0, z2, M["wall_g"], Fu, sides="-y+x-x")    # blok aksen abu
        _win_modern(mb, M, Fu, -2.3, z1 + 0.85, 2.4, 1.6, mull=2)
        _slats(mb, M, Fu, 0.0, 3.9, z1 + 0.5, z2 - 0.2)
        _win_modern(mb, M, Fu, 1.95, z1 + 1.0, 1.4, 1.3, mull=0)
        for x in (gx + 0.1, w / 2 - 0.15):                                                         # kolom carport
            mb.box(x - 0.12, -d / 2 + 0.1, pl, x + 0.12, -d / 2 + 0.34, z1, M["wall_g"])
        for side in ("right", "left"):
            F = BR.facade_M(side, w, d)
            for z0 in (pl + 1.0, z1 + 1.0):
                _win_modern(mb, M, F, 1.5, z0, 1.0, 1.2, mull=0)
        mb.box(-w / 2 - 0.5, -1.0, z1 + 1.4, -w / 2 - 0.05, -0.2, z1 + 2.0, M["ac"], sides="-y+x+y-x")   # outdoor AC
        Tt = Matrix.Translation((2.4, 3.0, z2 + 0.15))                                             # toren + pemanas surya
        mb.box(-0.8, -0.8, 0, 0.8, 0.8, 0.5, M["fence_k"], Tt)
        mb.cyl(0.55, 0.5, 1.75, M["tank"], seg=14, M=Tt, top=True)
        Ts = Matrix.Translation((-1.5, 2.5, z2 + 0.15)) @ Matrix.Rotation(math.radians(-30), 4, "X")
        mb.box(-1.0, -0.6, 0, 1.0, 0.6, 0.06, M["solar"], Ts)
        _carport_fence(mb, M, -w / 2 - 0.4, w / 2 + 0.4, -d / 2 - 3.0, -d / 2 + 0.2, gate=(gx - 0.1, w / 2 + 0.1))
        door = (-0.3, -d / 2 - 0.8, 0)
        fiber = (-w / 2 + 0.2, -d / 2 + 1.2, 3.0)
        desc = {"footprint_m": [w, d], "roof": "atap datar beton + parapet", "floors": 2}
    else:
        # --- Rumah modern tropis: atap limas terakota lebar, aksen batu alam, pintu kaca geser, pergola kayu carport
        w, d, hh = 10.0, 8.0, 3.4
        zt = pl + hh
        mb.box(-w / 2 - 0.2, -d / 2 - 1.8, 0, w / 2 + 0.2, d / 2 + 0.2, pl, M["r_plinth"])      # lantai + teras
        mb.box(-w / 2, -d / 2, pl, w / 2, d / 2, zt, M["wall_c"], top=False)
        Ff = BR.facade_M("front", w, d)
        mb.box(-w / 2 - 0.02, -0.12, pl, -1.6, 0.0, zt, M["stone"], Ff, sides="-y+x-x")            # dinding batu alam
        _win_modern(mb, M, Ff, -3.3, pl + 0.9, 1.6, 1.6, mull=1)
        mb.box(-1.6, -0.06, pl, 2.8, 0.0, pl + 2.6, M["alu"], Ff, sides="-y+x-x")                  # pintu kaca geser
        mb.box(-1.5, -0.08, pl + 0.05, 2.7, -0.05, pl + 2.5, M["glass_m"], Ff, sides="-y")
        for x in (-0.45, 0.6, 1.65):
            mb.box(x - 0.03, -0.09, pl + 0.05, x + 0.03, -0.06, pl + 2.5, M["alu"], Ff, sides="-y")
        BR.roster(mb, Ff, 3.9, pl + 1.6, 1.3, RM, hh=1.0)                                          # roster aksen
        for side, us in (("right", (-2.0, 2.0)), ("left", (-2.0, 2.0)), ("back", (-2.5, 2.5))):
            F = BR.facade_M(side, w, d)
            for u in us:
                _win_modern(mb, M, F, u, pl + 1.0, 1.2, 1.3, mull=1)
        for x in (-w / 2 + 0.2, w / 2 - 0.2):                                                      # tiang teras kayu
            mb.box(x - 0.1, -d / 2 - 1.6, pl, x + 0.1, -d / 2 - 1.4, zt - 0.1, M["slat"])
        BR.hip_roof(mb, w, d, zt, 1.1, (min(w, d) / 2 + 1.1) * 0.62, M["r_roof_t"], M["r_ridge_t"], M["r_fascia"])
        # pergola kayu carport di kanan
        px0, px1, py0, py1 = w / 2 + 0.4, w / 2 + 3.6, -d / 2 - 3.2, d / 2 - 2.0
        mb.box(px0, py0, 0, px1, py1, 0.08, M["floor_c"])
        for (x, y) in ((px0 + 0.1, py0 + 0.1), (px1 - 0.1, py0 + 0.1), (px1 - 0.1, py1 - 0.1)):
            mb.box(x - 0.09, y - 0.09, 0, x + 0.09, y + 0.09, 2.6, M["slat"])
        for x in (px0 + 0.1, px1 - 0.1):
            mb.box(x - 0.06, py0, 2.6, x + 0.06, py1, 2.78, M["slat"])
        y = py0 + 0.2
        while y < py1:
            mb.box(px0 - 0.2, y - 0.04, 2.78, px1 + 0.2, y + 0.04, 2.9, M["slat"])
            y += 0.45
        _carport_fence(mb, M, -w / 2 - 0.5, px1, -d / 2 - 4.0, -d / 2 - 1.8, gate=(-0.9, 1.3))
        # semak di depan dinding pagar
        for x in np.arange(-w / 2, -1.2, 0.9):
            mb.blob((x, -d / 2 - 3.5, 0.35), 0.42, M["grass_dk"], subdiv=1, jitter=0.25, squash=0.8, seed=int(x * 10) + 300)
        door = (0.2, -d / 2 - 2.6, 0)
        fiber = (w / 2 - 0.2, -d / 2 + 0.4, 3.2)
        desc = {"footprint_m": [w + 3.6, d], "roof": "limas terakota (teritis 1.1 m)", "floors": 1}
    ob = mb.finish(coll)
    C.set_origin_bottom_center(ob)
    ob.location = (0, 0, 0)
    col = C.make_collider(ob, "house_collider", coll)
    return dict(visual=ob, collider=col, sockets={"door": door, "fiber": fiber}, meta=desc)
