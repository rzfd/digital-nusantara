"""Material air sungai kampung yang lebih real (dipakai build_kampung.water()).

Semua tekstur dibuat numpy dari data layout (mask_air -> jarak bertanda L.sdf), lalu di-bake ke
gambar 1024 yang dipetakan ke seluruh bidang air (UV = kotak sungai). Material hanya Principled BSDF:
    Base Color  <- T_water_col   (warna dari kedalaman sungguhan + guratan arus + buih tepi)
    Roughness   <- T_water_rough (licin di tengah, kasar di buih)
    Normal      <- T_water_nrm   (riak memanjang searah arus + riak angin halus)
Tidak ada transmission: dasar sungai yang gelap tidak lagi terlihat sebagai bercak.
"""
import math
import numpy as np
import bpy
import common as C
import texreal as TR

# Profil dasar sungai harus sama dengan build_kampung.terrain().h()
BED_IN = (-0.30, 1.4, 7.0)        # z = -0.30 - 1.4 * min(1, -sd/7) ** 0.8   (sd < 0)
BED_OUT = 4.0                      # z = -0.30 * (1 - sd/4) ** 1.5             (0 <= sd < 4)

SHALLOW_BED = "#75684a"           # pasir/lumpur tepi yang masih terlihat lewat air dangkal
WATER_MID = "#316f74"             # teal
WATER_DEEP = "#1f4d56"            # tengah sungai (dalam)
FOAM = "#e6ece6"
ABSORB = 4.5                       # koefisien serapan per meter (Beer-Lambert, sederhana)


def bed_z(sd):
    sd = np.asarray(sd, np.float32)
    zin = BED_IN[0] - BED_IN[1] * np.minimum(1.0, np.maximum(-sd, 0) / BED_IN[2]) ** 0.8
    zout = -0.30 * np.clip(1 - sd / BED_OUT, 0, 1) ** 1.5
    return np.where(sd < 0, zin, zout)


def waterline_sd(water_z):
    """Jarak bertanda tempat dasar memotong permukaan air (garis air yang terlihat)."""
    s = np.linspace(0, BED_OUT, 4001)
    return float(s[np.argmin(np.abs(bed_z(s) - water_z))])


def _bilinear(a, fx, fy):
    """Sampel bilinear a[H,W] pada koordinat piksel (fx = kolom, fy = baris)."""
    H, W = a.shape
    fx = np.clip(fx, 0, W - 1.001)
    fy = np.clip(fy, 0, H - 1.001)
    i0 = fx.astype(np.int32)
    j0 = fy.astype(np.int32)
    tx = fx - i0
    ty = fy - j0
    return ((a[j0, i0] * (1 - tx) + a[j0, i0 + 1] * tx) * (1 - ty)
            + (a[j0 + 1, i0] * (1 - tx) + a[j0 + 1, i0 + 1] * tx) * ty)


def _lic(noise, ux, uy, length_px, step=1.0):
    """Line integral convolution: rata-rata noise sepanjang garis arus (ux,uy dalam piksel, satuan).
    Arah tiap langkah diselaraskan dengan langkah sebelumnya (medan arus tidak punya tanda yang konsisten)."""
    H, W = noise.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = max(1, int(length_px / step))
    acc = noise.copy()
    wsum = np.ones_like(noise)
    for sgn in (1.0, -1.0):
        px, py = xx.copy(), yy.copy()
        dx, dy = ux * sgn, uy * sgn
        for k in range(n):
            vx = _bilinear(ux, px, py)
            vy = _bilinear(uy, px, py)
            flip = (vx * dx + vy * dy) < 0
            vx = np.where(flip, -vx, vx)
            vy = np.where(flip, -vy, vy)
            px += vx * step
            py += vy * step
            dx, dy = vx, vy
            w = 1.0 - k / n
            acc += w * _bilinear(noise, px, py)
            wsum += w
    return acc / wsum


def river_box(L, pad=5.0):
    js, is_ = np.nonzero(L.water)
    return (L.x0 + is_.min() * L.res - pad, L.x0 + is_.max() * L.res + pad,
            L.y0 + js.min() * L.res - pad, L.y0 + js.max() * L.res + pad)


def textures(L, water_z, size=1024, seed=71):
    x0, x1, y0, y1 = river_box(L)
    sx, sy = (x1 - x0) / size, (y1 - y0) / size
    cols = x0 + (np.arange(size) + 0.5) * sx
    rows = y1 - (np.arange(size) + 0.5) * sy               # baris 0 = y terbesar (image_from_array membalik)
    X, Y = np.meshgrid(cols, rows)
    fx = (X - L.x0) / L.res - 0.5
    fy = (Y - L.y0) / L.res - 0.5
    sd = _bilinear(L.sdf, fx, fy)

    # ---- arah arus: tegak lurus gradien sdf yang sangat dihaluskan; di garis tengah pakai sumbu utama sungai
    import analisis_reference as AR
    sm = L.sdf.copy()
    for _ in range(4):
        sm = AR.box_mean(sm, 10)
    gy, gx = np.gradient(sm)                                 # per sel, sumbu 0 = y
    tx, ty = -gy, gx
    mag = np.hypot(tx, ty)
    js, is_ = np.nonzero(L.water)
    P = np.stack([is_ - is_.mean(), js - js.mean()], 1).astype(np.float32)
    ev = np.linalg.eigh(P.T @ P)[1][:, -1]                  # sumbu utama (x, y)
    wgt = np.clip(mag / (np.percentile(mag[L.water], 60) + 1e-6), 0, 1)
    # ujung sungai terpotong batas layar -> gradien berputar di ujung; di dekat ujung paksa searah sumbu utama
    jj, ii = np.mgrid[0:L.sdf.shape[0], 0:L.sdf.shape[1]]
    proj = (ii - is_.mean()) * ev[0] + (jj - js.mean()) * ev[1]
    pw = proj[L.water]
    ramp = 30.0 / L.res                                      # 30 m
    wgt = wgt * np.clip((proj - pw.min()) / ramp, 0, 1) * np.clip((pw.max() - proj) / ramp, 0, 1)
    sgn = np.sign(tx * ev[0] + ty * ev[1]) + (tx * ev[0] + ty * ev[1] == 0)
    tx = (tx / (mag + 1e-9)) * sgn * wgt + ev[0] * (1 - wgt)
    ty = (ty / (mag + 1e-9)) * sgn * wgt + ev[1] * (1 - wgt)
    m2 = np.hypot(tx, ty) + 1e-9
    tx, ty = tx / m2, ty / m2
    fxm, fym = _bilinear(tx, fx, fy), _bilinear(ty, fx, fy)  # vektor meter (x ke kanan, y ke atas)
    ux, uy = fxm / sx, -fym / sy                             # ke piksel tekstur (baris turun = y turun)
    m3 = np.hypot(ux, uy) + 1e-9
    ux, uy = (ux / m3).astype(np.float32), (uy / m3).astype(np.float32)

    px_m = (sx + sy) / 2
    wl = waterline_sd(water_z)
    depth = np.maximum(water_z - bed_z(sd), 0)
    col, rough, nrm = bake(sd, ux, uy, depth, px_m, wl, seed=seed)
    return col, rough, nrm, (x0, x1, y0, y1)


def bake(sd, ux, uy, depth, px_m, wl, seed=71, fade=None, grain_m=None, nrm_k=6.0):
    """Tekstur air generik (dipakai kampung dan tile sungai modular).
    sd    : jarak bertanda ke tepi mask (m, negatif = di dalam air), per piksel tekstur (baris 0 = atas)
    ux,uy : arah arus satuan dalam koordinat piksel (kolom, baris)
    depth : kedalaman air (m) per piksel
    px_m  : ukuran piksel (m); wl: sd garis air yang terlihat
    fade  : 0..1 per piksel; detail acak (guratan, riak, buih) diredam ke 0 -> tepi tile mulus saat disambung
    grain_m: ukuran butir noise (m) bila piksel jauh lebih kecil dari riak (tile modular); None = per piksel
    nrm_k : kekuatan kemiringan normal map
    Kembali: (col sRGB HxWx3, rough HxWx3, normal-map HxWx3)."""
    size = sd.shape[0]
    rng = np.random.default_rng(seed)
    F = np.ones_like(sd) if fade is None else fade
    gr = 0 if grain_m is None else max(0, int(round(grain_m / px_m / 2)))
    def noise():
        n = rng.random((size, size)).astype(np.float32)
        return n if gr == 0 else C._blur(n, gr)

    # ---- warna dari kedalaman sungguhan (Beer-Lambert sederhana)
    a = 1 - np.exp(-ABSORB * depth)
    bed = C.hex_srgb(SHALLOW_BED)
    mid, deep = C.hex_srgb(WATER_MID), C.hex_srgb(WATER_DEEP)
    t_deep = np.clip((depth - 0.2) / 0.9, 0, 1)[..., None]
    water_c = mid * (1 - t_deep) + deep * t_deep
    col = bed * (1 - a[..., None]) + water_c * a[..., None]

    # variasi skala besar (endapan/plume) + guratan arus halus
    big = TR.fbm(size, seed + 1, base=4, octaves=5)
    col *= (0.94 + 0.12 * (0.5 + (big - 0.5) * F))[..., None] if fade is not None else (0.94 + 0.12 * big)[..., None]
    streak = _lic(noise(), ux, uy, length_px=6.0 / px_m)
    streak = (streak - streak.mean()) / (streak.std() + 1e-6)
    col *= (1 + 0.035 * np.clip(streak, -2.5, 2.5) * F)[..., None]

    # guratan terang (pantulan langit di riak arus), lebih banyak di alur tengah yang deras
    dots = (rng.random((size, size)) > 0.982).astype(np.float32)
    lines = _lic(dots, ux, uy, length_px=9.0 / px_m)
    lines = np.clip((lines - 0.05) / 0.12, 0, 1)
    flow_fast = np.clip((-sd - 1.0) / 6.0, 0, 1)
    hl = lines * (0.14 + 0.32 * flow_fast) * F

    # buih tipis di garis air (putus-putus oleh noise; di tepi tile pakai nilai rata)
    fn = TR.fbm(size, seed + 2, base=24, octaves=4)
    if fade is not None:
        fn = 0.62 + (fn - 0.62) * F
    edge = np.exp(-((sd - (wl - 0.25)) / 0.22) ** 2) * np.clip((fn - 0.42) * 3.0, 0, 1)
    foam = np.clip(edge * 0.6 + hl, 0, 1)
    col = col * (1 - foam[..., None]) + C.hex_srgb(FOAM) * foam[..., None]

    # ---- roughness: air terbuka licin, buih kasar
    rough = 0.07 + 0.10 * np.clip(1 - depth / 0.4, 0, 1) + 0.6 * foam
    rough = np.repeat(np.clip(rough, 0, 1)[..., None], 3, -1)

    # ---- normal: riak memanjang searah arus + riak angin
    rip = _lic(noise(), ux, uy, length_px=1.6 / px_m)
    rip = C._blur(rip, 1)
    wind = TR.fbm(size, seed + 3, base=64, octaves=3)
    hgt = (rip - rip.mean()) * 1.0 + (wind - wind.mean()) * 0.35
    hgt *= np.clip(depth / 0.15, 0, 1)                      # tepi yang sangat dangkal hampir datar
    hgt *= F
    gyh, gxh = np.gradient(hgt)
    k = nrm_k
    nrm = np.stack([-gxh * k, gyh * k, np.ones_like(hgt)], -1)  # baris turun = -v -> balik tanda y
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    return col, rough, nrm * 0.5 + 0.5


def material(L, water_z, size=1024):
    col, rough, nrm, box = textures(L, water_z, size)
    return make_material("M_water", "T_water", col, rough, nrm), box


def make_material(mat_name, tex_prefix, col, rough, nrm):
    """Principled BSDF: Base Color / Roughness / Normal dari tiga gambar (tanpa transmission)."""
    m = bpy.data.materials.get(mat_name) or bpy.data.materials.new(mat_name)
    m.use_nodes = True
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type in ("TEX_IMAGE", "NORMAL_MAP")]:
        nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["IOR"].default_value = 1.333
    b.inputs["Transmission Weight"].default_value = 0.0
    b.inputs["Metallic"].default_value = 0.0
    def tex(name, arr, noncolor, y):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = C.image_from_array(name, arr)
        if noncolor:
            t.image.colorspace_settings.name = "Non-Color"
        t.extension = "EXTEND"
        t.location = (b.location.x - 700, b.location.y + y)
        return t
    tc = tex(tex_prefix + "_col", col, False, 300)
    tr = tex(tex_prefix + "_rough", rough, True, 0)
    tn = tex(tex_prefix + "_nrm", nrm, True, -300)
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.55
    nm.location = (b.location.x - 300, b.location.y - 300)
    nt.links.new(tc.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], b.inputs["Roughness"])
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*C.hex_lin(WATER_MID), 1)
    return m


def apply_uv(ob, box):
    """UV bidang air = posisi di kotak sungai (0..1), cocok dengan tekstur T_water_*."""
    x0, x1, y0, y1 = box
    me = ob.data
    uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        v = ob.matrix_basis @ me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = ((v.x - x0) / (x1 - x0), (v.y - y0) / (y1 - y0))
