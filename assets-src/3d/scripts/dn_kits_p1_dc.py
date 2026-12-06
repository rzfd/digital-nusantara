"""Batch 10: data center (diminta user 2026-12-06 "gas bikin semuanya").
Gedung DC L1-L5, gedung cloud partner L1-L5, perangkat (SERVER/STORAGE/UPS/COOLING L1-L5), ruang NOC L1-L5,
dan properti tunggal (rack, genset, tangki solar, trafo, workstation, monitor wall, workstation DevOps, panel surya).
Semua menghadap -Y, pivot tengah bawah. Ruang NOC berupa diorama terbuka: dinding hanya di sisi +Y dan -X
(kamera iso melihat sisi -Y dan +X) agar isi ruang terbaca. Merek fiktif (NUSANTARA NET)."""
import math, random
import numpy as np
import bpy
from mathutils import Matrix, Vector
import common as C
import dn_kits_env_p1 as E
import dn_kits_p1_biz as BZ

RX90 = Matrix.Rotation(math.radians(90), 4, "X")
RY90 = Matrix.Rotation(math.radians(90), 4, "Y")
_M = {}


# ------------------------------------------------------------------ tekstur (numpy, sRGB)
def _h(hx):
    return C.hex_srgb(hx)


def _tex_rack(name, kind, seed=1, H=512, W=256):
    """Muka depan rack setinggi penuh (v 0..1 = bawah..atas)."""
    rng = np.random.default_rng(seed)
    a = np.zeros((H, W, 3), np.float32)
    a[:] = _h("#16181b")
    if kind in ("srv", "mixed"):
        n = 42
        for k in range(n):
            y0, y1 = int(k * H / n), int((k + 1) * H / n)
            if rng.random() < (0.18 if kind == "srv" else 0.3):
                continue                                    # panel kosong
            a[y0 + 1:y1 - 1, 6:W - 6] = _h("#2c3035")
            for x in range(40, W - 20, 6):                  # lubang ventilasi
                a[y0 + 3:y1 - 3, x:x + 3] = _h("#3d434a")
            a[y0 + 3:y1 - 3, 12:18] = _h("#4fd27e") if rng.random() < 0.9 else _h("#e0a43a")
            a[y0 + 3:y1 - 3, 22:28] = _h("#4aa3ff")
            if kind == "mixed" and k % 7 == 0:
                a[y0 + 1:y1 - 1, 6:W - 6] = _h("#d9dde0")
                a[y0 + 3:y1 - 3, 30:W - 30] = _h("#3a8ee6")
    elif kind == "blade":
        for c in range(4):
            y0, y1 = int(H * (0.04 + c * 0.235)), int(H * (0.04 + c * 0.235 + 0.22))
            a[y0:y1, 6:W - 6] = _h("#30353b")
            nb = 14
            for b in range(nb):
                x0 = 12 + int(b * (W - 24) / nb)
                x1 = 12 + int((b + 1) * (W - 24) / nb) - 3
                a[y0 + 6:y1 - 6, x0:x1] = _h("#454b52")
                a[y1 - 16:y1 - 10, x0 + 2:x1 - 2] = _h("#4fd27e") if rng.random() < 0.92 else _h("#e0a43a")
                a[y0 + 10:y0 + 14, x0 + 2:x1 - 2] = _h("#6c737b")
    elif kind in ("san", "flash"):
        n = 16
        for k in range(n):
            y0, y1 = int(k * H / n), int((k + 1) * H / n)
            if kind == "san":
                a[y0 + 2:y1 - 2, 6:W - 6] = _h("#2e3237")
                for t in range(12):
                    x0 = 10 + int(t * (W - 20) / 12)
                    a[y0 + 5:y1 - 5, x0:x0 + int((W - 20) / 12) - 3] = _h("#41464d")
                    a[y0 + 6:y0 + 9, x0 + 2:x0 + 6] = _h("#e0a43a") if rng.random() < 0.3 else _h("#4fd27e")
            else:
                a[y0 + 2:y1 - 2, 6:W - 6] = _h("#e3e6e8")
                a[y0 + 8:y0 + 12, 20:W - 20] = _h("#3a8ee6")
                for t in range(24):
                    x0 = 12 + int(t * (W - 24) / 24)
                    a[y0 + 14:y1 - 5, x0:x0 + 2] = _h("#b9bec2")
    elif kind == "ups":
        a[:] = _h("#596068")
        a[int(H * 0.78):int(H * 0.9), 40:W - 40] = _h("#0f151a")
        a[int(H * 0.8):int(H * 0.88), 52:W - 120] = _h("#4fd27e")
        for k in range(6):
            y0, y1 = int(H * (0.04 + k * 0.12)), int(H * (0.04 + k * 0.12 + 0.105))
            a[y0:y1, 10:W - 10] = _h("#6b737b")
            a[(y0 + y1) // 2 - 3:(y0 + y1) // 2 + 3, W // 2 - 30:W // 2 + 30] = _h("#2b3035")
    a *= (0.96 + 0.08 * rng.random((H, 1, 1))).astype(np.float32)
    return C.image_from_array(name, np.clip(a, 0, 1))


def _tex_lines(name, a_hex, b_hex, n=40, H=256, W=256, vertical=False):
    a = np.zeros((H, W, 3), np.float32)
    idx = (np.arange(W if vertical else H) * n // (W if vertical else H)) % 2
    col = np.where(idx[:, None] == 0, _h(a_hex)[None, :], _h(b_hex)[None, :])
    a[:] = col[None, :, :] if vertical else col[:, None, :]
    return C.image_from_array(name, a)


def _tex_floor(name, H=256, W=256):
    """4x4 ubin lantai panggung 0.6 m (1 ulangan = 2.4 m), satu ubin berlubang."""
    a = np.zeros((H, W, 3), np.float32)
    a[:] = _h("#c9ccca")
    s = H // 4
    for k in range(5):
        a[min(k * s, H - 2):min(k * s, H - 2) + 2, :] = _h("#8f9492")
        a[:, min(k * s, W - 2):min(k * s, W - 2) + 2] = _h("#8f9492")
    for (i, j) in ((1, 2), (3, 0)):
        for y in range(i * s + 8, (i + 1) * s - 6, 7):
            for x in range(j * s + 8, (j + 1) * s - 6, 7):
                a[y:y + 3, x:x + 3] = _h("#7d8280")
    return C.image_from_array(name, a)


def _tex_solar(name, H=512, W=256):
    a = np.zeros((H, W, 3), np.float32)
    a[:] = _h("#1d2a44")
    for k in range(11):
        a[min(int(k * H / 10), H - 3):min(int(k * H / 10), H - 3) + 3, :] = _h("#a9b2bb")
    for k in range(7):
        a[:, min(int(k * W / 6), W - 3):min(int(k * W / 6), W - 3) + 3] = _h("#a9b2bb")
    for y in range(0, H, 9):
        a[y, :] *= 0.8
    return C.image_from_array(name, a)


def _tex_dash(name, mode="noc", seed=3, H=256, W=512):
    """Layar dashboard fiktif: panel grafik garis, bar, peta pulau abstrak."""
    rng = np.random.default_rng(seed)
    bg = {"noc": "#0e1824", "soc": "#1a1014", "map": "#0c1a26"}[mode]
    acc = {"noc": ["#47c27a", "#e0a43a", "#4aa3ff"], "soc": ["#e05a4a", "#e0a43a", "#d9d9d9"],
           "map": ["#47c27a", "#4aa3ff", "#e0a43a"]}[mode]
    a = np.zeros((H, W, 3), np.float32)
    a[:] = _h(bg)
    if mode == "map":                                       # pulau-pulau abstrak (bukan peta nyata)
        yy, xx = np.mgrid[0:H, 0:W]
        land = np.zeros((H, W), bool)
        for _ in range(16):
            cx, cy = rng.uniform(40, W - 40), rng.uniform(60, H - 50)
            rx, ry = rng.uniform(12, 55), rng.uniform(8, 22)
            land |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
        a[land] = _h("#2c4a3c")
        for _ in range(22):
            x, y = int(rng.uniform(30, W - 30)), int(rng.uniform(50, H - 40))
            a[y - 3:y + 3, x - 3:x + 3] = _h(acc[int(rng.integers(0, 3))])
        a[H - 26:H - 8, 10:W - 10] = _h("#1b2c3c")
        return C.image_from_array(name, a)
    cols, rows = 3, 2
    for r in range(rows):
        for c in range(cols):
            x0, x1 = int(c * W / cols) + 6, int((c + 1) * W / cols) - 6
            y0, y1 = int(r * H / rows) + 6, int((r + 1) * H / rows) - 6
            a[y0:y1, x0:x1] = _h("#14222f" if mode == "noc" else "#24151a")
            a[y1 - 10:y1 - 6, x0 + 6:x0 + 60] = _h("#8a96a3")
            col = _h(acc[(r * cols + c) % 3])
            if (r + c) % 2 == 0:                            # grafik garis
                xs = np.arange(x0 + 6, x1 - 6)
                ph = rng.uniform(0, 6)
                ys = (y0 + 12 + (y1 - y0 - 34) * (0.5 + 0.35 * np.sin(xs / rng.uniform(9, 20) + ph)
                                                     + 0.1 * rng.standard_normal(len(xs)).cumsum() / 8)).astype(int)
                ys = np.clip(ys, y0 + 8, y1 - 16)
                for x, y in zip(xs, ys):
                    a[y:y + 3, x] = col
            else:                                           # grafik batang
                nb = 9
                for b in range(nb):
                    bx = x0 + 8 + int(b * (x1 - x0 - 16) / nb)
                    hgt = int((y1 - y0 - 30) * rng.uniform(0.2, 0.95))
                    a[y0 + 8:y0 + 8 + hgt, bx:bx + int((x1 - x0 - 16) / nb) - 4] = col
    return C.image_from_array(name, a)


def _emissive(name, img, strength=1.2):
    m = C.material(name, "#ffffff", 0.35, image=img)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    return m


def mats():
    if _M:
        return _M
    M = _M
    M.update(BZ.mats())
    g = C.material
    M["rack"] = g("M_rack_black", "#202326", 0.5)
    M["rack_srv"] = g("M_rack_face_1u", "#2c3035", 0.45, image=_tex_rack("T_rack_face_1u", "srv", 1))
    M["rack_mix"] = g("M_rack_face_mixed", "#2c3035", 0.45, image=_tex_rack("T_rack_face_mixed", "mixed", 2))
    M["rack_blade"] = g("M_rack_face_blade", "#30353b", 0.45, image=_tex_rack("T_rack_face_blade", "blade", 3))
    M["rack_san"] = g("M_rack_face_san", "#2e3237", 0.45, image=_tex_rack("T_rack_face_san", "san", 4))
    M["rack_flash"] = g("M_rack_face_flash", "#e3e6e8", 0.4, image=_tex_rack("T_rack_face_flash", "flash", 5))
    M["rack_ups"] = g("M_rack_face_ups", "#596068", 0.5, image=_tex_rack("T_rack_face_ups", "ups", 6))
    M["led_g"] = g("M_led_status_green", "#4fd27e", 0.3, emission=("#4fd27e", 2.5))
    M["led_b"] = g("M_led_status_blue", "#4aa3ff", 0.3, emission=("#4aa3ff", 2.5))
    M["grille"] = g("M_grille_light", "#d9dbd8", 0.6, image=_tex_lines("T_grille_light", "#dcdedb", "#a9adaa", n=36))
    M["grille_d"] = g("M_grille_dark", "#4b5a52", 0.6, image=_tex_lines("T_grille_genset", "#56665d", "#3a4740", n=30))
    M["cool_w"] = g("M_cooling_white", "#e1e3e0", 0.5)
    M["genset"] = g("M_genset_enclosure", "#4b5a52", 0.55)
    M["trafo"] = g("M_transformer_grey", "#7d8a80", 0.55)
    M["tank_w"] = g("M_fuel_tank_white", "#dcd9cf", 0.5)
    M["pipe_b"] = g("M_pipe_cold_blue", "#2f6fb0", 0.45)
    M["pipe_r"] = g("M_pipe_hot_red", "#b8402f", 0.45)
    M["batt"] = g("M_battery_cabinet", "#5d646b", 0.55)
    M["floor_r"] = g("M_raised_floor", "#c9ccca", 0.6, image=_tex_floor("T_raised_floor"))
    M["floor_c"] = g("M_floor_carpet_grey", "#5b6067", 0.9, image=C.tex_noise("T_carpet", "#5b6067", amount=0.05, seed=77, blur=1))
    M["wall_p"] = g("M_wall_panel_light", "#d6d8d4", 0.7)
    M["desk"] = g("M_desk_top_light", "#c8b79a", 0.6)
    M["desk_k"] = g("M_desk_frame_dark", "#2a2c30", 0.5)
    M["chair_k"] = g("M_office_chair", "#25272b", 0.7)
    M["mon"] = g("M_monitor_bezel", "#141619", 0.4)
    M["scr_noc"] = _emissive("M_screen_dash_noc", _tex_dash("T_screen_noc", "noc", 3))
    M["scr_noc2"] = _emissive("M_screen_dash_noc2", _tex_dash("T_screen_noc2", "noc", 9))
    M["scr_soc"] = _emissive("M_screen_dash_soc", _tex_dash("T_screen_soc", "soc", 5))
    M["scr_map"] = _emissive("M_screen_map", _tex_dash("T_screen_map", "map", 7))
    M["solar_p"] = g("M_solar_panel_cells", "#1d2a44", 0.25, image=_tex_solar("T_solar_cells"))
    M["glass_p"] = g("M_glass_partition", "#7f9aa8", 0.12)
    M["green_dc"] = g("M_paint_dc_green", "#3f6f5a", 0.5)
    M["plant_g"] = M["grass_dk"]
    return M


# ------------------------------------------------------------------ helper
def quad(mb, pts, m, rep=(1.0, 1.0)):
    ru, rv = rep
    mb.face_uv(pts, [(0, 0), (ru, 0), (ru, rv), (0, rv)], m)


def front_quad(mb, m, x0, x1, z0, z1, y, rep=(1.0, 1.0)):
    """Quad menghadap -Y dengan UV 0..1 (untuk muka rack / layar)."""
    quad(mb, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m, rep)


def txt(mb, text, size, m, T):
    E.txt(mb, text, size, m, T)


def finish(mb, coll, name, dims=None, pad=0.0):
    return BZ.finish(mb, coll, name, dims=dims, pad=pad)


def rack(mb, M, x, y, face="rack_srv", h=2.0, w=0.6, d=1.1, z=0.0, top_led=True):
    """Kabinet rack 42U menghadap -Y; muka depan bertekstur."""
    mb.box(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h, M["rack"], bottom=False)
    yf = y - d / 2 - 0.006
    front_quad(mb, M[face], x - w / 2 + 0.035, x + w / 2 - 0.035, z + 0.07, z + h - 0.07, yf)
    if top_led:
        mb.box(x - w / 2 + 0.06, yf - 0.012, z + h - 0.055, x + w / 2 - 0.06, yf, z + h - 0.035, M["led_b"], sides="-y", top=False)


def rack_row(mb, M, x0, y, n, faces, w=0.6, d=1.1, z=0.0, tray=True):
    xs = [x0 + w / 2 + k * w for k in range(n)]
    for k, x in enumerate(xs):
        rack(mb, M, x, y, faces[k % len(faces)], w=w, d=d, z=z)
    if tray:                                                # tray kabel kuning di atas
        mb.box(x0, y - 0.15, z + 2.25, x0 + n * w, y + 0.15, z + 2.3, M["warn"], bottom=True)
        for x in (x0 + 0.1, x0 + n * w - 0.1):
            mb.box(x - 0.015, y - 0.015, z + 2.0, x + 0.015, y + 0.015, z + 2.25, M["steel"])
    return xs


def floor_plate(mb, M, x0, y0, x1, y1, m="floor_r", t=0.03, rep_m=2.4):
    mb.box(x0, y0, 0, x1, y1, t, M["slab"], top=False, bottom=True)
    quad(mb, [(x0, y0, t), (x1, y0, t), (x1, y1, t), (x0, y1, t)], M[m], ((x1 - x0) / rep_m, (y1 - y0) / rep_m))


def room_shell(mb, M, x0, y0, x1, y1, h=3.0, m="floor_c"):
    """Diorama ruang: lantai + dinding belakang (+Y) dan kiri (-X), tebal 0.15."""
    floor_plate(mb, M, x0, y0, x1, y1, m=m, t=0.05, rep_m=2.4 if m == "floor_r" else 1.6)
    mb.box(x0 - 0.15, y1, 0, x1, y1 + 0.15, h, M["wall_p"], sides="-y+x+y-x")
    mb.box(x0 - 0.15, y0, 0, x0, y1, h, M["wall_p"], sides="-y+x-x")
    mb.box(x0 - 0.15, y1 - 0.02, 0.05, x1, y1, 0.15, M["desk_k"], sides="-y", top=True)        # plint
    mb.box(x0, y0, 0.05, x0 + 0.02, y1 - 0.02, 0.15, M["desk_k"], sides="+x", top=True)


def monitor(mb, M, x, y, z, w=0.55, h=0.33, scr="scr_noc", tilt_y=0.0, stand=True):
    """Monitor menghadap -Y, bawah layar di z."""
    mb.box(x - w / 2, y, z, x + w / 2, y + 0.03, z + h, M["mon"])
    front_quad(mb, M[scr], x - w / 2 + 0.015, x + w / 2 - 0.015, z + 0.015, z + h - 0.015, y - 0.004)
    if stand:
        mb.box(x - 0.02, y + 0.03, z - 0.12, x + 0.02, y + 0.06, z + h * 0.5, M["mon"])
        mb.box(x - 0.11, y - 0.04, z - 0.13, x + 0.11, y + 0.12, z - 0.115, M["mon"])


def desk(mb, M, x, y, w=1.6, d=0.8, h=0.74, mons=2, scr="scr_noc", chair=True, pc=True, l_shape=False):
    """Meja kerja menghadap -Y (pengguna duduk di sisi -Y)."""
    mb.box(x - w / 2, y - d / 2, h - 0.03, x + w / 2, y + d / 2, h, M["desk"], bottom=True)
    for sx in (-1, 1):
        mb.box(x + sx * (w / 2 - 0.05) - 0.03, y - d / 2 + 0.05, 0, x + sx * (w / 2 - 0.05) + 0.03, y + d / 2 - 0.05, h - 0.03, M["desk_k"])
    if l_shape:
        mb.box(x + w / 2, y - d / 2 - 0.8, h - 0.03, x + w / 2 + 0.7, y + d / 2, h, M["desk"], bottom=True)
        mb.box(x + w / 2 + 0.6, y - d / 2 - 0.75, 0, x + w / 2 + 0.66, y - d / 2 - 0.69, h - 0.03, M["desk_k"])
    mw = 0.55
    xs = [x + (k - (mons - 1) / 2) * (mw + 0.04) for k in range(mons)]
    for k, mx in enumerate(xs):
        monitor(mb, M, mx, y + 0.12, h + 0.15, w=mw, scr=scr if k % 2 == 0 else ("scr_noc2" if scr == "scr_noc" else scr))
    mb.box(x - 0.22, y - 0.22, h, x + 0.22, y - 0.08, h + 0.02, M["mon"])                    # keyboard
    if pc:
        mb.box(x + w / 2 - 0.3, y - 0.1, 0, x + w / 2 - 0.1, y + 0.32, 0.45, M["mon"])
    if chair:
        office_chair(mb, M, x, y - d / 2 - 0.35)
    return xs


def office_chair(mb, M, x, y):
    T = Matrix.Translation((x, y, 0))
    mb.cyl(0.28, 0.0, 0.05, M["chair_k"], seg=5, M=T, r_top=0.05, top=False)
    mb.cyl(0.03, 0.05, 0.42, M["steel"], seg=6, M=T, top=False)
    mb.box(x - 0.24, y - 0.24, 0.42, x + 0.24, y + 0.22, 0.5, M["chair_k"], bottom=True)
    mb.box(x - 0.22, y + 0.2, 0.5, x + 0.22, y + 0.27, 1.05, M["chair_k"])


def video_wall(mb, M, x, y, z, cols, rows, sw=1.2, sh=0.68, scr=("scr_noc", "scr_noc2", "scr_map"), gap=0.02):
    """Dinding layar menghadap -Y, kiri-bawah di (x - lebar/2, z)."""
    W = cols * sw + (cols - 1) * gap
    Hh = rows * sh + (rows - 1) * gap
    mb.box(x - W / 2 - 0.05, y, z - 0.05, x + W / 2 + 0.05, y + 0.08, z + Hh + 0.05, M["mon"])
    k = 0
    for r in range(rows):
        for c in range(cols):
            x0 = x - W / 2 + c * (sw + gap)
            z0 = z + r * (sh + gap)
            front_quad(mb, M[scr[k % len(scr)]], x0, x0 + sw, z0, z0 + sh, y - 0.004)
            k += 1
    return W, Hh


def chiller(mb, M, x, y, w=2.2, d=1.1, h=1.3, z=0.0, fans=2):
    mb.box(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h, M["grille"], bottom=False, top=False)
    mb.box(x - w / 2, y - d / 2, z + h - 0.02, x + w / 2, y + d / 2, z + h, M["cool_w"], sides="")
    for k in range(fans):
        fx = x - w / 2 + w * (k + 0.5) / fans
        T = Matrix.Translation((fx, y, z + h))
        mb.cyl(min(d, w / fans) * 0.42, 0.0, 0.08, M["dark"], seg=10, M=T, top=True)


def genset(mb, M, x, y, L=4.0, W=1.5, H=2.1, rot=False):
    """Genset kontainer (sumbu panjang X, atau Y jika rot)."""
    hx, hy = (L / 2, W / 2) if not rot else (W / 2, L / 2)
    mb.box(x - hx - 0.1, y - hy - 0.1, 0, x + hx + 0.1, y + hy + 0.1, 0.25, M["concrete"])
    mb.box(x - hx, y - hy, 0.25, x + hx, y + hy, 0.25 + H, M["grille_d"], top=False)
    mb.box(x - hx - 0.03, y - hy - 0.03, 0.25 + H, x + hx + 0.03, y + hy + 0.03, 0.35 + H, M["genset"], bottom=True)
    ex, ey = (x + hx * 0.55, y) if not rot else (x, y + hy * 0.55)
    mb.cyl(0.11, 0.35 + H, 0.95 + H, M["steel"], seg=8, M=Matrix.Translation((ex, ey, 0)), top=True)


def transformer(mb, M, x, y, s=1.0):
    mb.box(x - 1.4 * s, y - 1.2 * s, 0, x + 1.4 * s, y + 1.2 * s, 0.2, M["concrete"])
    mb.box(x - 0.8 * s, y - 0.6 * s, 0.2, x + 0.8 * s, y + 0.6 * s, 0.2 + 1.5 * s, M["trafo"])
    for sx in (-1, 1):
        for k in range(5):
            yy = y + (k - 2) * 0.22 * s
            mb.box(x + sx * 0.8 * s - (0.25 * s if sx < 0 else 0), yy - 0.03, 0.35, x + sx * 0.8 * s + (0.25 * s if sx > 0 else 0), yy + 0.03,
                   0.2 + 1.3 * s, M["trafo"])
    for k in range(3):
        T = Matrix.Translation((x + (k - 1) * 0.4 * s, y, 0))
        mb.cyl(0.07 * s, 0.2 + 1.5 * s, 0.2 + 1.95 * s, M["white"] if "white" in M else M["cool_w"], seg=8, M=T, top=True)


def fuel_tank(mb, M, x, y, L=4.0, r=0.8, bund=True):
    if bund:
        mb.box(x - L / 2 - 0.6, y - r - 0.6, 0, x + L / 2 + 0.6, y + r + 0.6, 0.12, M["concrete"])
        for (a, b, c, d) in ((x - L / 2 - 0.6, y - r - 0.6, x + L / 2 + 0.6, y - r - 0.45), (x - L / 2 - 0.6, y + r + 0.45, x + L / 2 + 0.6, y + r + 0.6),
                             (x - L / 2 - 0.6, y - r - 0.45, x - L / 2 - 0.45, y + r + 0.45), (x + L / 2 + 0.45, y - r - 0.45, x + L / 2 + 0.6, y + r + 0.45)):
            mb.box(a, b, 0.12, c, d, 0.6, M["concrete"])
    for sx in (-1, 1):
        mb.box(x + sx * L * 0.3 - 0.12, y - r * 0.8, 0.12, x + sx * L * 0.3 + 0.12, y + r * 0.8, 0.12 + r * 0.55, M["steel"])
    T = Matrix.Translation((x - L / 2, y, 0.12 + r * 0.45 + r)) @ RY90
    mb.cyl(r, 0, L, M["tank_w"], seg=16, M=T, top=True, bottom=True)
    mb.cyl(0.12, 0.12 + r * 0.45 + 2 * r, 0.12 + r * 0.45 + 2 * r + 0.18, M["steel"], seg=8, M=Matrix.Translation((x + L * 0.25, y, 0)), top=True)
    T = Matrix.Translation((x, y - r - 0.004, 0.12 + r * 0.45 + r - 0.15)) @ RX90
    txt(mb, "SOLAR", 0.32, M["text_k"], T)


def fence(mb, M, x0, y0, x1, y1, h=2.2, step=2.5, gate=None):
    """Pagar tiang + 3 rel (tanpa sisi gerbang pada rentang gate=(u0,u1) di sisi -Y)."""
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 4]
        L = math.hypot(bx - ax, by - ay)
        n = max(1, int(round(L / step)))
        segs = [(0.0, 1.0)]
        if gate and i == 0:
            g0, g1 = (gate[0] - ax) / L, (gate[1] - ax) / L
            segs = [(0.0, g0), (g1, 1.0)]
        for s0, s1 in segs:
            pa = (ax + (bx - ax) * s0, ay + (by - ay) * s0)
            pb = (ax + (bx - ax) * s1, ay + (by - ay) * s1)
            for z in (0.15, h * 0.55, h):
                if abs(bx - ax) > 0:
                    mb.box(min(pa[0], pb[0]), pa[1] - 0.02, z - 0.03, max(pa[0], pb[0]), pa[1] + 0.02, z, M["galv"], bottom=True)
                else:
                    mb.box(pa[0] - 0.02, min(pa[1], pb[1]), z - 0.03, pa[0] + 0.02, max(pa[1], pb[1]), z, M["galv"], bottom=True)
        for k in range(n + 1):
            u = k / n
            if gate and i == 0 and gate[0] < ax + (bx - ax) * u < gate[1]:
                continue
            px, py = ax + (bx - ax) * u, ay + (by - ay) * u
            mb.cyl(0.04, 0, h + 0.05, M["galv"], seg=6, M=Matrix.Translation((px, py, 0)), top=True)


def hall(mb, M, x0, y0, x1, y1, h, band=True, fins=2.4, m_wall=None, label=None, label_size=0.9):
    """Gedung DC tanpa jendela: dinding panel, sirip vertikal, pita hijau, atap dak."""
    mw = m_wall or M["wall_w"]
    mb.box(x0, y0, 0, x1, y1, h, mw, top=False)
    BZ.flat_roof(mb, M, x0, y0, x1, y1, h, par=0.8)
    if band:
        mb.box(x0 - 0.04, y0 - 0.04, h - 1.0, x1 + 0.04, y1 + 0.04, h - 0.6, M["green_dc"], top=False)
    if fins:
        n = int((x1 - x0) / fins)
        for k in range(1, n):
            x = x0 + k * (x1 - x0) / n
            mb.box(x - 0.08, y0 - 0.35, 0.3, x + 0.08, y0, h - 1.05, M["wall_g"], sides="-y+x-x", top=True)
        n = int((y1 - y0) / fins)
        for k in range(1, n):
            y = y0 + k * (y1 - y0) / n
            mb.box(x1, y - 0.08, 0.3, x1 + 0.35, y + 0.08, h - 1.05, M["wall_g"], sides="-y+x+y", top=True)
    if label:
        T = Matrix.Translation(((x0 + x1) / 2, y0 - 0.05, h - 0.8 - label_size * 0.35)) @ RX90
        txt(mb, label, label_size * 0.42, M["text_w"], T)


def door_steel(mb, M, x, y, w=1.8, h=2.4):
    mb.box(x - w / 2 - 0.08, y - 0.06, 0, x + w / 2 + 0.08, y, h + 0.08, M["dark"], sides="-y+x-x")
    mb.box(x - w / 2, y - 0.09, 0, x + w / 2, y - 0.06, h, M["steel"], sides="-y+x-x")
    mb.box(x - 0.01, y - 0.1, 0, x + 0.01, y - 0.09, h, M["dark"], sides="-y")
    mb.box(x - w / 2 - 0.4, y - 1.2, h + 0.2, x + w / 2 + 0.4, y, h + 0.32, M["slab"], bottom=True)


# ================================================================== GEDUNG DC L1-L5 (DC-001)
DC_SPEC = {
    1: dict(w=8.0, d=6.0, h=3.8, label="SERVER ROOM", ac=3, gens=0, chill=0, trafo=0, tank=0, fence=False, office=False),
    2: dict(w=14.0, d=10.0, h=5.5, label="NUSANTARA NET DC", ac=0, gens=1, chill=4, trafo=0, tank=0, fence=True, office=False),
    3: dict(w=26.0, d=18.0, h=8.0, label="NUSANTARA NET  REGIONAL DC", ac=0, gens=2, chill=6, trafo=1, tank=1, fence=True, office=False),
    4: dict(w=38.0, d=24.0, h=10.0, label="NUSANTARA NET  ENTERPRISE DC", ac=0, gens=4, chill=10, trafo=2, tank=2, fence=True, office=True),
    5: dict(w=60.0, d=34.0, h=12.0, label="NUSANTARA NET  HYPERSCALE", ac=0, gens=8, chill=18, trafo=3, tank=3, fence=True, office=True),
}


def datacenter(coll, level):
    M = mats()
    S = DC_SPEC[level]
    w, d, h = S["w"], S["d"], S["h"]
    mb = C.MB("datacenter_l%d" % level, tex_m=3.0)
    x0, x1, y0, y1 = -w / 2, w / 2, -d / 2, d / 2
    mb.box(x0 - 0.4, y0 - 0.4, 0, x1 + 0.4, y1 + 0.4, 0.15, M["concrete"])
    if level == 5:                                          # dua hall + koridor
        hall(mb, M, x0, y0, -2.0, y1, h, label="HALL A", label_size=1.6)
        hall(mb, M, 2.0, y0, x1, y1, h, label="HALL B", label_size=1.6)
        mb.box(-2.0, y0 + 6, 0, 2.0, y1 - 6, h * 0.55, M["wall_g"], sides="-y+x-x+y")
        mb.box(-2.1, y0 + 5.9, h * 0.55, 2.1, y1 - 5.9, h * 0.55 + 0.15, M["slab"])
    else:
        hall(mb, M, x0, y0, x1, y1, h, band=level > 1, fins=2.4 if level > 1 else 0,
             label=None if level == 1 else S["label"], label_size=min(1.4, 0.55 + level * 0.2))
    # pintu
    door_steel(mb, M, x0 + min(3.0, w * 0.3), y0, w=1.2 if level == 1 else 1.8, h=2.2 if level == 1 else 2.6)
    if level >= 3:
        mb.box(x0 + w * 0.55 - 1.8, y0 - 0.05, 0.15, x0 + w * 0.55 + 1.8, y0, 4.2, M["roller"], sides="-y+x-x")      # pintu bongkar
        mb.box(x0 + w * 0.55 - 2.0, y0 - 1.5, 4.4, x0 + w * 0.55 + 2.0, y0, 4.55, M["slab"], bottom=True)
    if level == 1:
        BZ.signboard(mb, M, Matrix.Identity(4) @ Matrix.Translation((0, y0, 0)), 1.0, 2.6, 3.2, 0.6, "SERVER ROOM", 0.32,
                     M["green_dc"], M["text_w"], depth=0.08)
        for k in range(S["ac"]):                            # unit AC luar di sisi kanan
            T = Matrix.Translation((x1 + 0.2, y0 + 1.2 + k * 1.4, 0.15)) @ Matrix.Rotation(math.radians(90), 4, "Z")
            BZ.ac_outdoor(mb, M, T)
        mb.box(x1 - 0.5, y0 + 0.3, h + 0.15, x1 - 0.1, y0 + 0.7, h + 0.75, M["galv"])          # pipa kabel ke atap
    # atap: chiller
    nc = S["chill"]
    if nc:
        cols = max(1, min(nc, int((w - 4) / 2.8)))
        rows = int(math.ceil(nc / cols))
        k = 0
        for r in range(rows):
            for c in range(cols):
                if k >= nc:
                    break
                cx = x0 + 2.4 + c * ((w - 4.8) / max(1, cols - 1) if cols > 1 else 0)
                cy = y1 - 2.0 - r * 2.0
                if level == 5 and abs(cx) < 2.6:
                    cx += 3.0 if cx >= 0 else -3.0
                chiller(mb, M, cx, cy, z=h + 0.15)
                k += 1
    # halaman utilitas di sisi kanan (+X)
    yard_x = x1 + 2.5
    for k in range(S["gens"]):
        gx = yard_x + 1.0 + (k // 4) * 2.4
        gy = y0 + 2.5 + (k % 4) * 2.6
        genset(mb, M, gx + 1.2, gy, L=3.6, W=1.5)
    tx = yard_x + (2 + (S["gens"] - 1) // 4 * 2.4 if S["gens"] else 0) + 4.5
    for k in range(S["trafo"]):
        transformer(mb, M, tx, y0 + 2.5 + k * 3.2)
    for k in range(S["tank"]):
        fuel_tank(mb, M, yard_x + 2.4 + k * 0.0, y1 - 2.0 - k * 2.9, L=3.6, r=0.7)
    yard_w = 0.0
    if S["gens"] or S["trafo"] or S["tank"]:
        yard_w = (tx - x1) + (2.0 if S["trafo"] else -1.5)
        mb.box(x1 + 0.4, y0 - 0.4, 0, x1 + yard_w, y1 + 0.4, 0.1, M["concrete"])
    # kantor kaca di depan (L4-L5)
    if S["office"]:
        ow, od, oh = (12.0, 6.0, 7.0) if level == 4 else (18.0, 7.0, 10.5)
        ox0 = x0 + 2.0
        mb.box(ox0, y0 - od, 0.15, ox0 + ow, y0 + 0.08, oh, M["glass_m"], sides="-y+x-x")
        for z in np.arange(3.5, oh, 3.5):
            mb.box(ox0 - 0.05, y0 - od - 0.06, z - 0.15, ox0 + ow + 0.05, y0 + 0.02, z + 0.15, M["wall_w"], sides="-y+x-x")
        for u in np.arange(ox0, ox0 + ow + 0.01, 1.5):
            mb.box(u - 0.04, y0 - od - 0.08, 0.15, u + 0.04, y0 - od, oh, M["alu"], sides="-y+x-x")
        BZ.flat_roof(mb, M, ox0, y0 - od, ox0 + ow, y0 + 0.08, oh, par=0.6)
        T = Matrix.Translation((ox0 + ow / 2, y0 - od - 0.12, oh + 0.25)) @ RX90
        mb.box(ox0 + 1.0, y0 - od - 0.1, oh + 0.15, ox0 + ow - 1.0, y0 - od + 0.05, oh + 1.0, M["green_dc"], sides="-y+x-x")
        txt(mb, "NUSANTARA NET", 0.42 if level == 4 else 0.55, M["text_w"], T)
        if level == 5:                                      # panel surya di atap hall A (bagian depan)
            for r in range(3):
                for c in range(9):
                    px = x0 + 2.0 + c * 2.6
                    py = y0 + 2.0 + r * 2.2
                    solar_module(mb, M, px, py, h + 0.15)
    # pagar keliling
    fy0 = y0 - (S["office"] and (6.0 if level == 4 else 7.0) or 0) - 3.0
    if S["fence"]:
        fx0, fx1, fy1 = x0 - 2.5, x1 + max(yard_w, 0) + 1.0, y1 + 2.5
        fence(mb, M, fx0, fy0, fx1, fy1, gate=(x0 + 1.0, x0 + 8.0 if level > 2 else x0 + 5.5))
        if level >= 3:                                      # pos satpam
            gx = x0 + 9.5 if level > 2 else x0 + 6.5
            mb.box(gx, fy0 + 0.3, 0, gx + 2.2, fy0 + 2.3, 2.6, M["wall_w"])
            mb.box(gx - 0.2, fy0 + 0.1, 2.6, gx + 2.4, fy0 + 2.5, 2.75, M["slab"], bottom=True)
            mb.box(gx + 0.3, fy0 + 0.29, 1.0, gx + 1.9, fy0 + 0.3, 2.0, M["glass_m"], sides="-y", top=False)
        mb.box(x0 - 2.5, fy0 - 0.01, 0, x1 + max(yard_w, 0) + 1.0, y0 - 0.4, 0.02, M["asph_lot"])
    ob, col = finish(mb, coll, "datacenter_l%d" % level, dims=None)
    racks = {1: 4, 2: 24, 3: 120, 4: 400, 5: 2000}[level]
    return dict(visual=ob, collider=col,
                sockets={"door": (x0 + min(3.0, w * 0.3), y0 - 1.0, 0.0), "fiber": (x1 - 0.3, y0 + 0.3, h),
                         "power_in": (x1 + 1.0, y0 + 1.0, 0.0)},
                meta={"footprint_m": [round(w, 1), round(d, 1)], "height_m": h, "rack_capacity_hint": racks,
                      "note": "kapasitas rack hanya petunjuk visual, angka gameplay ditentukan DN-016"})


def solar_module(mb, M, x, y, z, w=1.0, L=1.7, tilt=15):
    """Panel surya miring menghadap -Y (selatan diasumsikan -Y)."""
    t = math.radians(tilt)
    dz = L * math.sin(t)
    dy = L * math.cos(t)
    mb.box(x - 0.03, y - dy / 2 + 0.05, z, x + 0.03, y - dy / 2 + 0.11, z + 0.25, M["steel"])
    mb.box(x - 0.03, y + dy / 2 - 0.11, z, x + 0.03, y + dy / 2 - 0.05, z + 0.25 + dz, M["steel"])
    p = [(x - w / 2, y - dy / 2, z + 0.25), (x + w / 2, y - dy / 2, z + 0.25), (x + w / 2, y + dy / 2, z + 0.25 + dz), (x - w / 2, y + dy / 2, z + 0.25 + dz)]
    quad(mb, p, M["solar_p"])
    mb.face([p[3], p[2], p[1], p[0]], M["alu"])


# ================================================================== CLOUD partner L1-L5 (DC-002)
def cloud_partner(coll, level):
    """Gedung partner cloud: kantor + modul (annex server, dish, lantai tambahan, kampus)."""
    M = mats()
    mb = C.MB("cloud_partner_l%d" % level, tex_m=3.0)
    floors = {1: 2, 2: 2, 3: 3, 4: 4, 5: 7}[level]
    ow, od = {1: (8.0, 8.0), 2: (10.0, 9.0), 3: (14.0, 10.0), 4: (18.0, 12.0), 5: (22.0, 16.0)}[level]
    fh = 3.5
    oh = floors * fh
    x0, y0 = -ow / 2, -od / 2
    mb.box(x0 - 3.0, y0 - 4.0, 0, ow / 2 + (12.0 if level >= 2 else 3.0), od / 2 + 3.0, 0.12, M["concrete"])
    # kantor: lantai dasar dinding putih + kaca, lantai atas tirai kaca
    mb.box(x0, y0, 0.12, ow / 2, od / 2, oh, M["glass_m"], top=False)
    for f in range(1, floors + 1):
        z = f * fh
        mb.box(x0 - 0.08, y0 - 0.08, z - 0.35, ow / 2 + 0.08, od / 2 + 0.08, z, M["wall_w"], top=f == floors)
    for u in np.arange(x0, ow / 2 + 0.01, 1.6):
        mb.box(u - 0.05, y0 - 0.12, 0.12, u + 0.05, y0 - 0.06, oh, M["alu"], sides="-y+x-x")
    for v in np.arange(y0, od / 2 + 0.01, 1.6):
        mb.box(ow / 2 + 0.06, v - 0.05, 0.12, ow / 2 + 0.12, v + 0.05, oh, M["alu"], sides="-y+x+y")
    BZ.flat_roof(mb, M, x0, y0, ow / 2, od / 2, oh, par=0.7)
    mb.box(-1.2, y0 - 0.15, 0.12, 1.2, y0 - 0.1, 2.6, M["alu"], sides="-y+x-x")               # pintu masuk
    mb.box(-2.0, y0 - 2.2, 3.0, 2.0, y0, 3.15, M["slab"], bottom=True)
    names = {1: "PRIVATE SERVER", 2: "PRIVATE CLOUD", 3: "HYBRID CLOUD", 4: "MULTI-CLOUD HUB", 5: "NUSANTARA CLOUD"}
    mb.box(x0 + 0.6, y0 - 0.3, oh + 0.15, ow / 2 - 0.6, y0 - 0.12, oh + 1.1, M["green_dc"] if level != 4 else M["navy"], sides="-y+x-x")
    txt(mb, names[level], min(0.5, 0.42 + level * 0.02), M["text_w"], Matrix.Translation((0, y0 - 0.32, oh + 0.42)) @ RX90)
    # L1: rack terlihat lewat kaca + AC luar
    if level == 1:
        for k in range(2):
            rack(mb, M, x0 + 1.2 + k * 0.7, y0 + 1.2, "rack_srv", top_led=False, z=0.12)
        for k in range(2):
            BZ.ac_outdoor(mb, M, Matrix.Translation((ow / 2 + 0.3, -1.0 + k * 1.3, 0.12)) @ Matrix.Rotation(math.radians(90), 4, "Z"))
    # L2+: annex server di kanan
    if level >= 2:
        aw = {2: 7.0, 3: 9.0, 4: 10.0, 5: 11.0}[level]
        ax0 = ow / 2 + 0.8
        hall(mb, M, ax0, y0 + 0.5, ax0 + aw, od / 2 - 0.5, 5.0 if level < 5 else 7.0, fins=2.2, label="DC" if level < 5 else "NC-1", label_size=1.2)
        for k in range(min(4, level)):
            chiller(mb, M, ax0 + 1.6 + k * 2.4 if k < 3 else ax0 + aw - 1.6, od / 2 - 2.0, w=2.0, z=(5.0 if level < 5 else 7.0) + 0.15)
        mb.box(ow / 2, -0.6, oh * 0.3, ax0, 0.6, oh * 0.3 + 2.8, M["glass_m"], sides="-y+y")    # jembatan penghubung
    # L3+: piringan parabola / hub fiber di atap kantor
    if level >= 3:
        for k in range(level - 1):
            px = x0 + 1.5 + k * 2.2
            T = Matrix.Translation((px, od / 2 - 1.8, oh + 0.15))
            mb.cyl(0.08, 0, 1.0, M["galv"], seg=6, M=T, top=True)
            mb.cyl(0.65, 0.9, 1.15, M["cool_w"], seg=12, M=T @ Matrix.Translation((0, -0.1, 0)) @ Matrix.Rotation(math.radians(-35), 4, "X"),
                   r_top=0.2, top=True, bottom=True)
    # L4: warna provider berbeda (fiktif) pada pita annex
    if level >= 4:
        for k, col in enumerate(("blue_b", "yellow_b", "red_b")):
            mb.box(x0 - 0.05, y0 + 1.0 + k * 0.5, oh - 0.9, x0, y0 + 1.4 + k * 0.5, oh - 0.4, M[col], sides="-x")
    # L5: kampus: hall kedua + gardu + genset + panel surya
    if level == 5:
        hall(mb, M, ow / 2 + 0.8, od / 2 + 1.5, ow / 2 + 11.8, od / 2 + 2.9, 3.0, band=False, fins=0)
        for k in range(3):
            genset(mb, M, x0 - 2.0 + k * 0.0, y0 + 2.0 + k * 2.6, L=3.2, W=1.4)
        transformer(mb, M, ow / 2 + 10.5, y0 - 1.8, s=0.9)
        for r in range(2):
            for c in range(6):
                solar_module(mb, M, x0 + 2.0 + c * 1.6, y0 + 2.2 + r * 2.2, oh + 0.15)
        mb.cyl(2.0, oh + 0.15, oh + 0.2, M["dark"], seg=16, M=Matrix.Translation((ow / 2 - 3.5, 0.5, 0)), top=True)   # helipad
        mb.box(ow / 2 - 3.6, -0.6, oh + 0.2, ow / 2 - 3.4, 1.6, oh + 0.21, M["text_w"], sides="")
    ob, col = finish(mb, coll, "cloud_partner_l%d" % level)
    return dict(visual=ob, collider=col, sockets={"door": (0.0, y0 - 1.0, 0.0), "fiber": (ow / 2 - 0.3, y0 + 0.3, oh)},
                meta={"floors": floors, "note": "CLOUD = tier layanan; model memperlihatkan modul tambahan per tier (annex, dish, kampus)"})


# ================================================================== perangkat (SERVER / STORAGE / UPS / COOLING)
def _table(mb, M, x, y, w=1.0, d=0.6, h=0.75):
    mb.box(x - w / 2, y - d / 2, h - 0.03, x + w / 2, y + d / 2, h, M["desk"], bottom=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            mb.box(x + sx * (w / 2 - 0.05) - 0.025, y + sy * (d / 2 - 0.05) - 0.025, 0, x + sx * (w / 2 - 0.05) + 0.025,
                   y + sy * (d / 2 - 0.05) + 0.025, h - 0.03, M["desk_k"])


def _led_strip(mb, M, x0, x1, y, z, m="led_g"):
    mb.box(x0, y - 0.006, z, x1, y, z + 0.012, M[m], sides="-y", top=False)


def server(coll, level):
    M = mats()
    mb = C.MB("server_l%d" % level, tex_m=1.0)
    if level == 1:                                          # mini PC di meja kecil
        _table(mb, M, 0, 0, 0.9, 0.55)
        mb.box(-0.3, -0.05, 0.75, -0.1, 0.15, 0.8, M["mon"])
        _led_strip(mb, M, -0.28, -0.25, -0.05, 0.77, "led_b")
        mb.box(0.05, 0.0, 0.75, 0.32, 0.12, 0.79, M["mon"])                                   # switch
        for k in range(5):
            _led_strip(mb, M, 0.08 + k * 0.045, 0.1 + k * 0.045, 0.0, 0.765)
        monitor(mb, M, 0.0, 0.16, 0.92, w=0.45, h=0.28)
        info = "Mini PC + switch 8 port di meja"
    elif level == 2:                                        # 2 server tower + UPS kecil
        for k, x in enumerate((-0.3, 0.05)):
            mb.box(x - 0.11, -0.32, 0, x + 0.11, 0.32, 0.5, M["mon"])
            front_quad(mb, M["rack_srv"], x - 0.09, x + 0.09, 0.05, 0.45, -0.326)
            _led_strip(mb, M, x - 0.06, x + 0.06, -0.326, 0.46, "led_b")
        mb.box(0.3, -0.2, 0, 0.45, 0.15, 0.25, M["batt"])
        info = "2 server tower di lantai + UPS mini"
    elif level == 3:
        rack(mb, M, 0, 0, "rack_srv")
        info = "1 rack 42U berisi server 1U/2U"
    elif level == 4:
        rack(mb, M, -0.3, 0, "rack_blade")
        rack(mb, M, 0.3, 0, "rack_blade")
        info = "2 rack chassis blade (4 chassis x 14 blade per rack)"
    else:
        rack_row(mb, M, -1.8, 0, 6, ["rack_srv", "rack_blade", "rack_srv"])
        mb.box(-1.85, -0.6, 2.0, 1.85, -0.56, 2.25, M["glass_p"], sides="-y+x-x")            # tirai cold aisle
        info = "cluster high-density: 6 rack + tray kabel + tirai cold aisle"
    ob, col = finish(mb, coll, "server_l%d" % level)
    return dict(visual=ob, collider=col, sockets={"power": (0.0, 0.5, 0.0), "network": (0.0, 0.0, 2.3 if level >= 3 else 0.8)},
                meta={"contents": info})


def storage(coll, level):
    M = mats()
    mb = C.MB("storage_l%d" % level, tex_m=1.0)
    if level == 1:
        _table(mb, M, 0, 0, 0.8, 0.5)
        for k in range(3):
            mb.box(-0.25 + k * 0.17, -0.08, 0.75, -0.13 + k * 0.17, 0.1, 0.78 + 0.02, M["mon"])
            mb.box(-0.25 + k * 0.17, -0.08, 0.8, -0.13 + k * 0.17, 0.1, 0.83, M["batt"])
        info = "HDD eksternal ditumpuk di meja"
    elif level == 2:
        _table(mb, M, 0, 0, 0.8, 0.5)
        for k, x in enumerate((-0.18, 0.18)):
            mb.box(x - 0.11, -0.12, 0.75, x + 0.11, 0.14, 0.99, M["mon"])
            front_quad(mb, M["rack_san"], x - 0.09, x + 0.09, 0.77, 0.97, -0.126, rep=(0.25, 0.12))
        info = "2 unit NAS 4-bay"
    elif level == 3:
        rack(mb, M, 0, 0, "rack_san")
        info = "rack SAN: controller + shelf disk"
    elif level == 4:
        rack(mb, M, -0.3, 0, "rack_flash")
        rack(mb, M, 0.3, 0, "rack_flash")
        info = "2 rack all-flash"
    else:
        rack_row(mb, M, -1.5, 0, 5, ["rack_san", "rack_flash", "rack_mix"])
        info = "storage terdistribusi: 5 rack campuran + tray kabel"
    ob, col = finish(mb, coll, "storage_l%d" % level)
    return dict(visual=ob, collider=col, sockets={"power": (0.0, 0.5, 0.0), "network": (0.0, 0.0, 2.3 if level >= 3 else 0.8)},
                meta={"contents": info})


def _ups_cab(mb, M, x, y, w=0.8, d=0.9, h=2.0):
    mb.box(x - w / 2, y - d / 2, 0, x + w / 2, y + d / 2, h, M["batt"])
    front_quad(mb, M["rack_ups"], x - w / 2 + 0.04, x + w / 2 - 0.04, 0.06, h - 0.06, y - d / 2 - 0.006)


def ups(coll, level):
    M = mats()
    mb = C.MB("ups_l%d" % level, tex_m=1.0)
    if level == 1:
        mb.box(-0.08, -0.18, 0, 0.08, 0.18, 0.24, M["mon"])
        _led_strip(mb, M, -0.03, 0.03, -0.18, 0.2)
        mb.box(0.15, -0.25, 0, 0.21, 0.25, 0.04, M["cool_w"])                                 # stop kontak
        info = "UPS mini 650 VA + stop kontak"
    elif level == 2:
        mb.box(-0.13, -0.3, 0, 0.13, 0.3, 0.55, M["mon"])
        mb.box(-0.08, -0.306, 0.4, 0.08, -0.3, 0.48, M["scr_noc"], sides="-y", top=False)
        info = "UPS tower 3 kVA"
    elif level == 3:
        rack(mb, M, 0, 0, "rack_ups")
        info = "rack UPS: modul daya + baterai"
    elif level == 4:
        for k in range(3):
            _ups_cab(mb, M, -0.8 + k * 0.8, 0)
        info = "UPS industri 3 kabinet"
    else:
        for r, y in enumerate((-0.9, 0.9)):
            for k in range(3):
                _ups_cab(mb, M, -0.8 + k * 0.8, y)
            T = Matrix.Translation((-1.35, y - 0.46, 1.6)) @ RX90
            mb.box(-1.5, y - 0.47, 1.45, -1.22, y - 0.45, 1.8, M["green_dc"] if r == 0 else M["navy"], sides="-y")
            txt(mb, "A" if r == 0 else "B", 0.2, M["text_w"], Matrix.Translation((-1.36, y - 0.476, 1.55)) @ RX90)
        info = "UPS redundan 2N: jalur A dan B (masing-masing 3 kabinet)"
    ob, col = finish(mb, coll, "ups_l%d" % level)
    return dict(visual=ob, collider=col, sockets={"power_out": (0.0, 0.5, 0.0)}, meta={"contents": info})


def _fan(mb, M):
    mb.cyl(0.18, 0, 0.04, M["dark"], seg=10, top=True)
    mb.cyl(0.02, 0.04, 1.1, M["steel"], seg=6, top=False)
    T = Matrix.Translation((0, -0.02, 1.25)) @ RX90
    mb.cyl(0.24, -0.06, 0.06, M["cool_w"], seg=14, M=T, top=True, bottom=True)
    mb.box(-0.06, 0.04, 1.18, 0.06, 0.16, 1.3, M["cool_w"])


def cooling(coll, level):
    M = mats()
    mb = C.MB("cooling_l%d" % level, tex_m=1.0)
    if level == 1:
        _fan(mb, M)
        info = "kipas berdiri"
    elif level == 2:                                        # potongan dinding + AC split dalam + unit luar di belakang
        mb.box(-1.2, 0.0, 0, 1.2, 0.15, 2.8, M["wall_p"])
        mb.box(-0.45, -0.22, 2.2, 0.45, 0.0, 2.5, M["cool_w"])
        mb.box(-0.4, -0.225, 2.22, 0.4, -0.22, 2.27, M["grille"], sides="-y", top=False)
        T = Matrix.Translation((0.5, 0.5, 0)) @ Matrix.Rotation(math.radians(180), 4, "Z")
        BZ.ac_outdoor(mb, M, T)
        info = "AC split: unit dalam di dinding, unit luar di belakang (+Y)"
    elif level == 3:
        floor_plate(mb, M, -1.5, -1.5, 1.5, 1.5)
        mb.box(-0.9, -0.45, 0.03, 0.9, 0.45, 2.0, M["cool_w"])
        front_quad(mb, M["grille"], -0.85, 0.85, 0.15, 1.35, -0.456, rep=(1, 1))
        mb.box(-0.3, -0.46, 1.55, 0.0, -0.45, 1.75, M["scr_noc"], sides="-y", top=False)
        info = "precision cooling (CRAC) di lantai panggung"
    elif level == 4:
        floor_plate(mb, M, -3.0, -2.6, 3.0, 2.6)
        rack_row(mb, M, -1.8, -1.2, 6, ["rack_srv", "rack_mix"], z=0.03, tray=False)
        for x in np.arange(-1.5, 1.6, 0.6):                 # rak baris belakang membelakangi: muka ke +Y (cold aisle di tengah)
            mb.box(x - 0.3, 0.65, 0.03, x + 0.3, 1.75, 2.03, M["rack"])
            quad(mb, [(x + 0.265, 0.644, 0.1), (x - 0.265, 0.644, 0.1), (x - 0.265, 0.644, 1.96), (x + 0.265, 0.644, 1.96)], M["rack_srv"])
        mb.box(-1.8, -0.65, 2.03, 1.8, 0.65, 2.06, M["glass_p"], bottom=True)                 # atap containment
        mb.box(1.8, -0.65, 0.03, 1.83, 0.65, 2.03, M["glass_p"], sides="+x-x")                 # pintu ujung
        mb.box(2.0, -0.45, 0.03, 2.9, 0.45, 2.0, M["cool_w"])                                   # in-row cooler
        front_quad(mb, M["grille"], 2.05, 2.85, 0.15, 1.85, -0.456)
        info = "hot/cold aisle containment: 2 baris rack berhadapan, atap & pintu kaca, in-row cooler"
    else:
        floor_plate(mb, M, -2.4, -1.8, 2.4, 1.8)
        rack_row(mb, M, -1.5, 0, 5, ["rack_blade", "rack_srv"], z=0.03, tray=False)
        for k, (m, dy) in enumerate((("pipe_b", -0.12), ("pipe_r", 0.12))):
            T = Matrix.Translation((-1.6, dy, 2.35 + k * 0.12)) @ RY90
            mb.cyl(0.05, 0, 3.2, M[m], seg=8, M=T, top=True, bottom=True)
            for x in np.arange(-1.2, 1.6, 0.6):
                mb.cyl(0.025, 2.03, 2.35 + k * 0.12, M[m], seg=6, M=Matrix.Translation((x, dy, 0)), top=False)
        mb.box(1.8, -0.5, 0.03, 2.3, 0.5, 1.9, M["cool_w"])                                     # CDU
        front_quad(mb, M["grille"], 1.84, 2.26, 0.1, 1.2, -0.506)
        mb.box(1.9, -0.506, 1.4, 2.2, -0.5, 1.6, M["scr_noc"], sides="-y", top=False)
        info = "liquid cooling: pipa suplai biru / balik merah ke tiap rack + CDU"
    ob, col = finish(mb, coll, "cooling_l%d" % level)
    return dict(visual=ob, collider=col, sockets={"power": (0.0, 0.5, 0.0)}, meta={"contents": info})


# ================================================================== NOC L1-L5 (DC-011)
def noc(coll, level):
    M = mats()
    mb = C.MB("noc_l%d" % level, tex_m=1.0)
    if level == 1:
        desk(mb, M, 0, 0, w=1.4, mons=2)
        info = "meja monitoring 2 layar"
    elif level == 2:
        room_shell(mb, M, -2.5, -2.0, 2.5, 2.0)
        video_wall(mb, M, 0.0, 1.9, 1.2, 2, 1, sw=1.3, sh=0.74)
        for k, x in enumerate((-1.6, 0.0, 1.6)):
            desk(mb, M, x, 0.3, w=1.4, mons=2, pc=False)
        info = "ruang kecil 5x4 m: 3 meja + 2 layar dinding"
    elif level == 3:
        room_shell(mb, M, -4.5, -3.5, 4.5, 3.5, h=3.4, m="floor_r")
        video_wall(mb, M, 0.0, 3.4, 0.9, 4, 2, sw=1.3, sh=0.74)
        mb.box(-4.0, -3.4, 0.05, 4.0, -1.2, 0.3, M["desk_k"], sides="-y+x-x+y")             # panggung baris belakang
        for k in range(4):
            desk(mb, M, -3.0 + k * 2.0, 1.2, w=1.6, mons=2, pc=False)
        for k in range(4):
            x = -3.0 + k * 2.0
            mb.box(x - 0.8, -1.95 - 0.4, 0.25 + 0.71, x + 0.8, -1.95 + 0.4, 0.25 + 0.74, M["desk"], bottom=True)
            for sx in (-1, 1):
                mb.box(x + sx * 0.75 - 0.03, -2.3, 0.25, x + sx * 0.75 + 0.03, -1.6, 0.25 + 0.71, M["desk_k"])
            for j in range(2):
                monitor(mb, M, x - 0.3 + j * 0.6, -1.83, 0.25 + 0.89, w=0.55)
        info = "operations center 9x7 m: video wall 4x2, 8 meja di 2 baris (baris belakang di panggung)"
    elif level == 4:
        room_shell(mb, M, -6.0, -4.0, 6.0, 4.0, h=3.6, m="floor_r")
        video_wall(mb, M, -3.0, 3.9, 1.0, 3, 2, sw=1.3, sh=0.74)
        video_wall(mb, M, 3.0, 3.9, 1.0, 3, 2, sw=1.3, sh=0.74, scr=("scr_soc", "scr_soc", "scr_map"))
        mb.box(-0.04, -4.0, 0.05, 0.04, 3.9, 2.6, M["glass_p"], sides="-x+x-y")                  # partisi kaca NOC | SOC
        for k in range(2):
            for j in range(2):
                desk(mb, M, -4.4 + k * 2.6, 1.0 - j * 2.6, w=1.8, mons=3, pc=False)
                desk(mb, M, 1.6 + k * 2.6, 1.0 - j * 2.6, w=1.8, mons=3, scr="scr_soc", pc=False)
        txt(mb, "NOC", 0.4, M["green_dc"], Matrix.Translation((-3.0, 3.86, 3.0)) @ RX90)
        txt(mb, "SOC", 0.4, M["red_b"], Matrix.Translation((3.0, 3.86, 3.0)) @ RX90)
        info = "NOC + SOC 12x8 m dipisah partisi kaca; SOC layar aksen merah (defensif, fiktif)"
    else:
        room_shell(mb, M, -8.0, -5.5, 8.0, 5.5, h=4.2, m="floor_r")
        # dinding layar melengkung 5 segmen
        R, n = 9.0, 5
        for k in range(n):
            a = math.radians(-36 + k * 18)
            cx, cy = R * math.sin(a), 5.2 - R * (1 - math.cos(a)) * 0.35
            T = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(-a * 0.6, 4, "Z")
            mb_scr = ("scr_map",) if k == 2 else ("scr_noc", "scr_noc2", "scr_soc" if k == 4 else "scr_noc")
            W = 2 * 1.3 + 0.02
            mb.box(-W / 2 - 0.05, 0, 0.9, W / 2 + 0.05, 0.1, 0.9 + 3 * 0.74 + 0.1, M["mon"], T)
            for r in range(3):
                for c in range(2):
                    x0 = -W / 2 + c * 1.32
                    z0 = 0.95 + r * 0.74
                    p = [(x0, -0.004, z0), (x0 + 1.3, -0.004, z0), (x0 + 1.3, -0.004, z0 + 0.72), (x0, -0.004, z0 + 0.72)]
                    mb.face_uv([T @ Vector(q) for q in p], [(0, 0), (1, 0), (1, 1), (0, 1)],
                               M[mb_scr[(r + c) % len(mb_scr)]])
        # 3 baris meja melengkung menghadap dinding layar (baris belakang di panggung bertingkat)
        for row, (ry, n) in enumerate(((1.6, 5), (-0.9, 6), (-3.4, 7))):
            zr = row * 0.25
            if zr:
                mb.box(-7.6, ry - 1.15, 0.05, 7.6, ry + 1.15, 0.05 + zr, M["desk_k"], sides="-y+x-x+y")
            for k in range(n):
                x = (k - (n - 1) / 2) * 2.05
                y = ry - 0.045 * x * x
                T = Matrix.Translation((x, y, 0.05 + zr)) @ Matrix.Rotation(math.atan(0.09 * x), 4, "Z")
                mb.box(-0.8, -0.4, 0.71, 0.8, 0.4, 0.74, M["desk"], T, bottom=True)
                for sx in (-1, 1):
                    mb.box(sx * 0.75 - 0.03, -0.35, 0, sx * 0.75 + 0.03, 0.35, 0.71, M["desk_k"], T)
                for j in range(2):
                    xc = -0.3 + j * 0.6
                    mb.box(xc - 0.27, 0.12, 0.86, xc + 0.27, 0.15, 1.18, M["mon"], T)
                    mb.face_uv([T @ Vector(q) for q in [(xc - 0.26, 0.116, 0.875), (xc + 0.26, 0.116, 0.875),
                                                        (xc + 0.26, 0.116, 1.165), (xc - 0.26, 0.116, 1.165)]],
                               [(0, 0), (1, 0), (1, 1), (0, 1)], M["scr_noc" if (k + j) % 2 else "scr_noc2"])
        txt(mb, "NUSANTARA NET  COMMAND CENTER", 0.32, M["green_dc"], Matrix.Translation((-4.5, 5.48, 3.75)) @ RX90)
        info = "national command center 16x11 m: dinding layar melengkung 5 segmen (30 layar), 18 meja di 3 baris bertingkat"
    ob, col = finish(mb, coll, "noc_l%d" % level)
    return dict(visual=ob, collider=col, sockets={"door": (0.0, -2.0 if level > 1 else -0.9, 0.0), "network": (0.0, 0.0, 0.0)},
                meta={"contents": info, "cutaway": "lantai + dinding +Y dan -X saja (diorama), atap tidak dimodelkan"})


# ================================================================== properti tunggal
def server_rack(coll):
    M = mats()
    mb = C.MB("server_rack", tex_m=1.0)
    rack(mb, M, 0, 0, "rack_mix")
    for k in range(2):                                      # PDU di belakang
        mb.box(-0.27 + k * 0.48, 0.55, 0.2, -0.21 + k * 0.48, 0.58, 1.9, M["red_b"] if k else M["navy"], sides="+y+x-x")
    ob, col = finish(mb, coll, "server_rack")
    return dict(visual=ob, collider=col, sockets={"power_a": (-0.24, 0.6, 0.1), "power_b": (0.24, 0.6, 0.1), "network": (0.0, 0.0, 2.0)},
                meta={"rack_u": 42, "size_m": [0.6, 1.1, 2.0]})


def generator(coll):
    M = mats()
    mb = C.MB("generator", tex_m=1.0)
    genset(mb, M, 0, 0, L=4.5, W=1.6, H=2.1)
    mb.box(-1.6, -0.81, 0.6, -0.6, -0.8, 2.1, M["genset"], sides="-y", top=False)              # pintu servis
    mb.box(0.2, -0.81, 0.6, 1.2, -0.8, 2.1, M["genset"], sides="-y", top=False)
    mb.box(-0.3, -0.83, 1.6, 0.1, -0.81, 1.9, M["warn"], sides="-y", top=False)
    ob, col = finish(mb, coll, "generator")
    return dict(visual=ob, collider=col, sockets={"power_out": (2.4, 0.0, 0.3), "fuel_in": (-2.4, 0.0, 0.3)},
                meta={"note": "genset kontainer silent ~500 kVA (petunjuk visual)"})


def fuel_tank_prop(coll):
    M = mats()
    mb = C.MB("fuel_tank", tex_m=1.0)
    fuel_tank(mb, M, 0, 0, L=4.0, r=0.8)
    for k in range(4):                                      # tangga
        mb.box(1.9, -0.95, 0.3 + k * 0.35, 2.3, -0.75, 0.33 + k * 0.35, M["galv"])
    ob, col = finish(mb, coll, "fuel_tank")
    return dict(visual=ob, collider=col, sockets={"fuel_out": (2.6, 0.0, 0.3)}, meta={"capacity_hint_l": 8000})


def transformer_prop(coll):
    M = mats()
    mb = C.MB("transformer", tex_m=1.0)
    transformer(mb, M, 0, 0, s=1.0)
    fence(mb, M, -2.0, -1.8, 2.0, 1.8, h=2.0, step=2.0, gate=(-0.6, 0.6))
    T = Matrix.Translation((0.9, -1.83, 1.1))
    mb.box(0.65, -1.84, 0.85, 1.15, -1.82, 1.35, M["warn"], sides="-y")
    txt(mb, "!", 0.22, M["text_k"], T @ Matrix.Translation((0, -0.005, -0.08)) @ RX90)
    ob, col = finish(mb, coll, "transformer")
    return dict(visual=ob, collider=col, sockets={"power_in": (0.0, 1.8, 0.0), "power_out": (0.0, -1.8, 0.0)}, meta={})


def workstation(coll):
    M = mats()
    mb = C.MB("workstation", tex_m=1.0)
    desk(mb, M, 0, 0, w=1.6, mons=2)
    mb.box(-0.7, 0.0, 0.74, -0.45, 0.3, 0.76, M["dark"])                                      # buku catatan
    ob, col = finish(mb, coll, "workstation")
    return dict(visual=ob, collider=col, sockets={"seat": (0.0, -0.75, 0.0)}, meta={"note": "pasangan klip NPC sit/type"})


def monitor_wall(coll):
    M = mats()
    mb = C.MB("monitor_wall", tex_m=1.0)
    W, Hh = video_wall(mb, M, 0, 0, 0.8, 3, 3, sw=1.2, sh=0.68)
    for sx in (-1, 1):
        mb.box(sx * (W / 2 - 0.3) - 0.06, 0.08, 0, sx * (W / 2 - 0.3) + 0.06, 0.2, 0.8 + Hh, M["desk_k"])
        mb.box(sx * (W / 2 - 0.3) - 0.3, -0.25, 0, sx * (W / 2 - 0.3) + 0.3, 0.45, 0.05, M["desk_k"])
    ob, col = finish(mb, coll, "monitor_wall")
    return dict(visual=ob, collider=col, sockets={"power": (0.0, 0.2, 0.0)}, meta={"screens": "3x3 @ 1.2x0.68 m"})


def devops_workstation(coll):
    M = mats()
    mb = C.MB("devops_workstation", tex_m=1.0)
    desk(mb, M, 0, 0, w=1.8, d=0.8, mons=2, l_shape=True, pc=False)
    # monitor ketiga vertikal + laptop di sayap L
    mb.box(1.25, 0.05, 0.86, 1.45, 0.08, 1.4, M["mon"])
    front_quad(mb, M["scr_noc2"], 1.26, 1.44, 0.875, 1.385, 0.046, rep=(0.4, 1))
    mb.box(1.1, -0.95, 0.74, 1.45, -0.7, 0.755, M["mon"])
    mb.box(1.1, -0.7, 0.755, 1.45, -0.69, 0.98, M["mon"])
    front_quad(mb, M["scr_soc"], 1.115, 1.435, 0.77, 0.965, -0.704, rep=(0.5, 0.5))
    BZ.plant(mb, M, -1.1, 0.3, s=0.6, seed=8)
    mb.box(-0.8, -0.1, 0.74, -0.6, 0.12, 0.98, M["mon"])                                      # mini server di meja
    _led_strip(mb, M, -0.78, -0.62, -0.1, 0.94, "led_b")
    ob, col = finish(mb, coll, "devops_workstation")
    return dict(visual=ob, collider=col, sockets={"seat": (0.0, -0.75, 0.0)}, meta={"note": "meja L, 3 monitor (1 vertikal), laptop, mini server"})


def solar_array(coll):
    M = mats()
    mb = C.MB("solar_panel", tex_m=1.0)
    for r in range(2):
        for c in range(5):
            solar_module(mb, M, -2.2 + c * 1.1, -0.95 + r * 1.9, 0.0)
    mb.box(-2.85, -2.0, 0, 2.85, -1.92, 0.08, M["galv"])
    mb.box(-2.85, 1.92, 0, 2.85, 2.0, 0.08, M["galv"])
    ob, col = finish(mb, coll, "solar_panel")
    return dict(visual=ob, collider=col, sockets={"power_out": (2.9, 0.0, 0.1)},
                meta={"modules": 10, "module_m": [1.0, 1.7], "tilt_deg": 15, "note": "aksesori atap modular untuk upgrade gedung"})
