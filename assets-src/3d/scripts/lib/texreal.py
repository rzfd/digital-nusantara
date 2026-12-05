"""Tekstur 'lebih real' buatan sendiri (numpy), tanpa aset luar.

Setiap generator mengembalikan dict {col, rough, height} (array HxW, tileable) lalu `pbr()`
merakit material Principled BSDF: Base Color (sRGB), Roughness (Non-Color) dan Normal Map
(Non-Color, dihitung dari height). Opsional `macro`: gambar variasi skala besar dengan UV
kedua ("UVMacro"), dikalikan ke warna dasar (satu node Mix, tanpa node procedural).
"""
import math
import numpy as np
import bpy
import common as C


# ----------------------------------------------------------------- noise dasar (tileable)
def vnoise(size, cells, rng):
    g = rng.random((cells, cells)).astype(np.float32)
    t = np.arange(size, dtype=np.float32) / size * cells
    i0 = np.floor(t).astype(int)
    f = t - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells
    i0 = i0 % cells
    a, b = g[i0][:, i0], g[i0][:, i1]
    c, d = g[i1][:, i0], g[i1][:, i1]
    fy, fx = f[:, None], f[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(size, seed, base=4, octaves=6, gain=0.5):
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cells = base * 2 ** o
        if cells > size:
            break
        out += vnoise(size, cells, rng) * amp
        tot += amp
        amp *= gain
    return out / tot


def smooth01(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    if np.ndim(t) == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def srgb(h):
    return C.hex_srgb(h)


def stamp_dots(size, rng, n, rmin, rmax):
    """Kumpulan titik bulat kecil -> (mask float, id acak per titik)."""
    m = np.zeros((size, size), np.float32)
    ids = np.zeros((size, size), np.float32)
    x = rng.random(n) * size
    y = rng.random(n) * size
    r = rng.uniform(rmin, rmax, n)
    v = rng.random(n)
    R = int(math.ceil(rmax))
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            d = math.hypot(dx, dy)
            sel = d <= r
            if not sel.any():
                continue
            xi = (x[sel].astype(int) + dx) % size
            yi = (y[sel].astype(int) + dy) % size
            fall = np.clip(1 - d / (r[sel] + 1e-3), 0, 1)
            m[yi, xi] = np.maximum(m[yi, xi], fall)
            ids[yi, xi] = v[sel]
    return m, ids


def strokes(size, rng, n, lmin, lmax, ang=None, ang_sd=None):
    """Goresan pendek (helai rumput) -> list koordinat (yi, xi, t sepanjang goresan, id)."""
    x = rng.random(n) * size
    y = rng.random(n) * size
    L = rng.uniform(lmin, lmax, n)
    a = rng.uniform(0, 2 * math.pi, n) if ang is None else rng.normal(ang, ang_sd, n)
    ids = rng.random(n)
    out = []
    steps = int(math.ceil(lmax))
    for k in range(steps):
        sel = k <= L
        t = k / L[sel]
        xi = (x[sel] + np.cos(a[sel]) * k).astype(int) % size
        yi = (y[sel] + np.sin(a[sel]) * k).astype(int) % size
        out.append((yi, xi, t, ids[sel]))
    return out


def cracks(size, rng, n, length, jitter=0.12):
    m = np.zeros((size, size), np.float32)
    for _ in range(n):
        x, y = rng.random() * size, rng.random() * size
        a = a0 = rng.uniform(0, 2 * math.pi)
        for _ in range(int(length)):
            a += rng.normal(0, jitter)
            a = a * 0.98 + a0 * 0.02
            x += math.cos(a)
            y += math.sin(a)
            m[int(y) % size, int(x) % size] = 1
            if rng.random() < 0.01:          # cabang
                a += rng.choice((-1, 1)) * 0.9
    return C._blur(m, 1) * 3


# ----------------------------------------------------------------- material PBR
def _img_gray(name, a):
    img = C.image_from_array(name, np.repeat(np.clip(a, 0, 1)[..., None], 3, -1))
    img.colorspace_settings.name = "Non-Color"
    return img


def _img_normal(name, h, strength):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    n = np.stack([-gx * strength, gy * strength, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    img = C.image_from_array(name, n * 0.5 + 0.5)
    img.colorspace_settings.name = "Non-Color"
    return img


def pbr(name, tex, normal=1.0, relief=8.0, metal=0.0, macro=None):
    """name 'M_xxx' -> gambar T_xxx_col / _rough / _nrm (+ _macro)."""
    base = name[2:] if name.startswith("M_") else name
    m = C.material(name, "#ffffff", 0.8, metal, image=C.image_from_array("T_%s_col" % base, tex["col"]))
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type in ("NORMAL_MAP", "MIX", "MIX_RGB", "UVMAP")]:
        nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tcol = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    x0 = b.location.x
    if "rough" in tex:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = _img_gray("T_%s_rough" % base, tex["rough"])
        t.location = (x0 - 320, b.location.y - 300)
        nt.links.new(t.outputs["Color"], b.inputs["Roughness"])
    if "height" in tex and normal > 0:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = _img_normal("T_%s_nrm" % base, tex["height"], relief)
        t.location = (x0 - 620, b.location.y - 600)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal
        nm.location = (x0 - 300, b.location.y - 600)
        nt.links.new(t.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if macro is not None:
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = "UVMacro"
        uvn.location = (x0 - 1000, b.location.y + 300)
        tm = nt.nodes.new("ShaderNodeTexImage")
        tm.image = C.image_from_array("T_%s_macro" % base, macro)
        tm.extension = "EXTEND"
        tm.location = (x0 - 700, b.location.y + 300)
        nt.links.new(uvn.outputs["UV"], tm.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.location = (x0 - 250, b.location.y + 150)
        nt.links.new(tcol.outputs["Color"], mix.inputs["A"])
        nt.links.new(tm.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


# ----------------------------------------------------------------- generator
def grass(base_rgb, size=1024, seed=1, lush=1.0, dry_amt=0.8):
    """Rumput tropis dilihat dari atas: ribuan helai, rumpun, bercak kering & tanah."""
    rng = np.random.default_rng(seed)
    base = np.array(base_rgb, np.float32)
    clump = fbm(size, seed + 1, base=8, octaves=5)
    dry = fbm(size, seed + 2, base=3, octaves=5)
    soil = srgb("#6b5536")
    col = lerp(base * 0.42, soil * 0.8, smooth01(dry, 0.62, 0.75) * dry_amt)
    h = np.full((size, size), 0.15, np.float32)
    pal = [base * np.array(k, np.float32) for k in
           ((0.80, 0.92, 0.80), (0.95, 1.0, 0.95), (1.08, 1.06, 0.95), (0.70, 0.82, 0.70), (1.15, 1.08, 0.80))]
    straw = srgb("#a8955a")
    for (yi, xi, t, ids) in strokes(size, rng, int(150000 * lush), 4, 11):
        k = (ids * len(pal)).astype(int) % len(pal)
        c = np.stack([p for p in pal])[k]
        cl = clump[yi, xi][:, None]
        c = c * (0.82 + 0.36 * cl)
        dr = smooth01(dry[yi, xi], 0.55, 0.72)[:, None]
        c = c * (1 - dr * 0.6 * dry_amt / 0.8) + straw * dr * 0.6 * dry_amt / 0.8
        c = c * (0.78 + 0.32 * t[:, None])                  # ujung helai lebih terang
        col[yi, xi] = c
        h[yi, xi] = 0.35 + 0.65 * t
    # bunga liar kecil
    fl, fid = stamp_dots(size, rng, 260, 0.8, 1.6)
    fcol = np.where(fid[..., None] < 0.6, srgb("#f2efe2"), srgb("#e8c94a"))
    col = lerp(col, fcol, (fl > 0.3) * 0.9)
    ao = C._blur(h, 2)
    col *= (0.72 + 0.4 * ao)[..., None]
    col *= (0.93 + 0.14 * clump)[..., None]
    rough = 0.82 + 0.12 * (1 - h)
    return {"col": col, "rough": rough, "height": C._blur(h, 1)}


def grass_macro(size=1024, seed=5, tone=(1.0, 1.0, 1.0), amount=1.0):
    """Variasi besar (dikali): petak lebih hijau / lebih kuning / lebih gelap."""
    n1 = fbm(size, seed, base=4, octaves=5)
    n2 = fbm(size, seed + 7, base=6, octaves=4)
    warm = np.array([1.10, 1.04, 0.82], np.float32)
    cool = np.array([0.86, 0.98, 0.92], np.float32)
    c = lerp(cool, warm, smooth01(n1, 0.35, 0.65))
    c *= (0.86 + 0.26 * n2)[..., None]
    c = 1.0 + (c - 1.0) * amount          # amount < 1: variasi besar lebih halus
    return c * np.array(tone, np.float32)


def asphalt(size=1024, seed=11, clean=False):
    rng = np.random.default_rng(seed)
    k = 0.25 if clean else 1.0      # clean: aspal rata, noda/tambalan/retak sangat tipis
    n = fbm(size, seed, base=4, octaves=7)
    col = np.repeat((0.25 + 0.06 * (n - 0.5))[..., None], 3, -1) * np.array([1.0, 1.0, 1.03], np.float32)
    h = np.full((size, size), 0.3, np.float32)
    # agregat: batu kecil terang & gelap
    for (cnt, lo, hi, shade) in ((26000, 0.6, 1.5, (0.42, 0.62)), (16000, 0.6, 1.3, (0.12, 0.18)), (2500, 1.2, 2.2, (0.38, 0.52))):
        m, ids = stamp_dots(size, rng, cnt, lo, hi)
        v = shade[0] + (shade[1] - shade[0]) * ids
        sel = m > 0.25
        col[sel] = (v[sel][:, None] * np.array([1.0, 0.98, 0.95], np.float32)[None, :]) * (0.8 + 0.3 * m[sel][:, None])
        h = np.where(sel, np.maximum(h, 0.3 + 0.6 * m), h)
    # tambalan & noda oli
    patch = smooth01(fbm(size, seed + 3, base=3, octaves=5), 0.66, 0.70)
    col *= (1 - 0.22 * k * patch)[..., None]
    oil = smooth01(fbm(size, seed + 4, base=6, octaves=4), 0.70, 0.82)
    col *= (1 - 0.25 * k * oil)[..., None]
    # retak
    cr = np.clip(cracks(size, rng, 2 if clean else 8, 200), 0, 1) * (0.5 if clean else 1.0)
    col *= (1 - 0.55 * cr)[..., None]
    h -= cr * 0.4
    # aus/terang karena debu
    dust = fbm(size, seed + 5, base=2, octaves=4)
    col = lerp(col, srgb("#8d877b"), smooth01(dust, 0.55, 0.85) * 0.18 * k)
    rough = np.clip(0.86 - 0.3 * k * oil - 0.06 * patch + 0.05 * (n - 0.5), 0, 1)
    return {"col": col, "rough": rough, "height": h}


def concrete(base_hex, size=512, seed=21, stain=0.06, speck=0.08):
    rng = np.random.default_rng(seed)
    base = srgb(base_hex)
    n = fbm(size, seed, base=4, octaves=6)
    st = fbm(size, seed + 1, base=3, octaves=5)
    col = base * (1 + 0.08 * (n - 0.5) * 2)[..., None]
    col *= (1 - stain * smooth01(st, 0.5, 0.8))[..., None]
    m, ids = stamp_dots(size, rng, int(size * size * 0.03), 0.5, 1.1)
    col *= (1 + speck * (ids - 0.5) * 2 * (m > 0.2))[..., None]
    cr = np.clip(cracks(size, rng, 2, size * 0.3), 0, 1)
    col *= (1 - 0.18 * cr)[..., None]
    h = 0.5 + 0.3 * (n - 0.5) + 0.2 * m - 0.4 * cr
    return {"col": col, "rough": 0.85 + 0.1 * (n - 0.5), "height": h}


def plaster(base_hex, size=512, seed=31, clean=True):
    """Dinding plester dicat. clean=True: cat rata & bersih (butiran sangat halus, tanpa noda/lumut)
    supaya dinding tidak tampak bergelombang dari kamera isometrik."""
    rng = np.random.default_rng(seed)
    if clean:
        base = srgb(base_hex)
        grain = fbm(size, seed, base=128, octaves=2)
        col = base * (1 + 0.012 * (grain - 0.5) * 2)[..., None]
        col = np.broadcast_to(col, (size, size, 3)).copy()
        h = 0.5 + 0.15 * (grain - 0.5)
        return {"col": col, "rough": np.full((size, size), 0.86, np.float32), "height": h}
    base = srgb(base_hex)
    grain = fbm(size, seed, base=64, octaves=3)
    st = fbm(size, seed + 1, base=2, octaves=6)
    col = base * (1 + 0.035 * (grain - 0.5) * 2)[..., None]
    col *= (1 - 0.07 * smooth01(st, 0.45, 0.85))[..., None]
    col = lerp(col, srgb("#8f8a6a") * 1.1, smooth01(fbm(size, seed + 2, base=5, octaves=4), 0.74, 0.86) * 0.18)
    cr = np.clip(cracks(size, rng, 1, size * 0.25), 0, 1)
    col *= (1 - 0.08 * cr)[..., None]
    h = 0.5 + 0.5 * (grain - 0.5) - 0.3 * cr
    return {"col": col, "rough": 0.9 + 0.05 * (grain - 0.5), "height": h}


def roof_tiles(base_hex, size=1024, rows=8, cols=8, seed=3, var=0.12, moss=0.25, slate=False, clean=False):
    """Genteng bertumpuk (8 baris / 2 m): warna per genteng, lengkung, bibir bawah gelap,
    noda hitam mengalir, lumut/lichen, garis bayangan baris. Height -> relief."""
    rng = np.random.default_rng(seed)
    base = srgb(base_hex)
    col = np.zeros((size, size, 3), np.float32)
    h = np.zeros((size, size), np.float32)
    rh, cw = size // rows, size // cols
    yy = (np.arange(rh, dtype=np.float32) / rh)[:, None]
    xx = (np.arange(cw, dtype=np.float32) / cw)[None, :]
    if slate:
        prof = 0.6 + 0.4 * yy * np.ones_like(xx)
        curve = 0.97 + 0.03 * np.sin(xx * math.pi)
    else:
        prof = 0.25 + 0.75 * yy ** 0.8 * np.ones_like(xx)          # makin tebal ke bibir bawah
        curve = 0.86 + 0.18 * np.sin(xx * math.pi) ** 0.7
    hue_alt = [np.array(k, np.float32) for k in ((1, 1, 1), (1.06, 0.95, 0.9), (0.92, 0.9, 0.95), (1.02, 1.03, 0.98), (0.86, 0.82, 0.8))]
    if clean:   # genteng baru & rapi: variasi warna tipis, tanpa noda/lumut
        hue_alt = [np.array(k, np.float32) for k in ((1, 1, 1), (1.02, 0.98, 0.97), (0.98, 0.98, 1.0))]
        var = min(var, 0.035)
        moss = 0.0
    for r in range(rows):
        off = (cw // 2) * (r % 2)
        for c in range(cols + 1):
            tint = base * hue_alt[rng.integers(len(hue_alt))] * (1 + rng.uniform(-var, var))
            shade = (1.10 - 0.32 * yy ** 1.5) * curve
            tile = tint[None, None, :] * shade[..., None]
            tile[:, :max(2, cw // 40)] *= 0.62
            x0 = c * cw - off
            xs = np.arange(x0, x0 + cw) % size
            col[r * rh:(r + 1) * rh][:, xs] = tile
            h[r * rh:(r + 1) * rh][:, xs] = prof * curve
        lip = max(3, rh // 14)
        col[(r + 1) * rh - lip:(r + 1) * rh] *= 0.45
        h[(r + 1) * rh - lip:(r + 1) * rh] *= 0.6
    if clean:
        col *= (1 + rng.normal(0, 0.006, (size, size)).astype(np.float32))[..., None]
        rough = np.full((size, size), 0.86 if not slate else 0.66, np.float32)   # tanah liat matte (0.62 terlalu memantulkan langit)
        return {"col": C._blur(col, 1), "rough": rough, "height": C._blur(h, 2)}
    # noda hitam mengalir (vertikal) + kotoran
    streak = C._blur(C._blur(rng.random((1, size)).astype(np.float32), 6).repeat(size, 0), 2)
    streak = (streak - streak.min()) / (streak.max() - streak.min() + 1e-6)
    sv = fbm(size, seed + 1, base=3, octaves=4)
    dirt = smooth01(streak, 0.6, 0.9) * smooth01(sv, 0.35, 0.7)
    col *= (1 - 0.22 * dirt)[..., None]
    grime = fbm(size, seed + 2, base=6, octaves=5)
    col *= (0.88 + 0.22 * grime)[..., None]
    # lumut / lichen
    if moss > 0:
        mm = smooth01(fbm(size, seed + 3, base=8, octaves=5), 0.68, 0.80) * moss
        lm, lid = stamp_dots(size, rng, int(size * 1.2), 0.8, 2.2)
        lcol = np.where(lid[..., None] < 0.5, srgb("#b7b29a"), srgb("#6f7a3e"))
        col = lerp(col, srgb("#5b6233"), mm)
        col = lerp(col, lcol, (lm > 0.3) * 0.55 * moss * 2)
    col *= (1 + rng.normal(0, 0.02, (size, size)).astype(np.float32))[..., None]
    rough = np.clip(0.72 - 0.08 * (grime - 0.5) + 0.12 * dirt, 0, 1) if not slate else np.clip(0.55 + 0.1 * grime, 0, 1)
    return {"col": C._blur(col, 1), "rough": rough, "height": C._blur(h, 1)}


def wood(base_hex, size=512, seed=41, planks=4, vertical=True):
    rng = np.random.default_rng(seed)
    base = srgb(base_hex)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    warp = fbm(size, seed, base=4, octaves=5)
    u = xx if vertical else yy
    v = yy if vertical else xx
    g = np.sin((u * 60 + warp * 6 + np.floor(u * planks) * 3.1) * math.pi)
    fine = fbm(size, seed + 1, base=64, octaves=2)
    col = base * (0.86 + 0.12 * g + 0.08 * (fine - 0.5))[..., None]
    seam = (np.abs((u * planks) % 1 - 0.0) < 0.012) | (np.abs((u * planks) % 1 - 1.0) < 0.012)
    col[seam] *= 0.45
    knots, _ = stamp_dots(size, rng, 6, 3, 6)
    col *= (1 - 0.35 * knots)[..., None]
    h = 0.5 + 0.15 * g - 0.5 * seam
    return {"col": col, "rough": 0.7 + 0.1 * fine, "height": h}


def soil_bank(size=512, seed=51):
    rng = np.random.default_rng(seed)
    n = fbm(size, seed, base=4, octaves=6)
    wet = fbm(size, seed + 1, base=2, octaves=4)
    col = lerp(srgb("#8c7853"), srgb("#5e4e35"), smooth01(wet, 0.4, 0.7))
    col *= (0.85 + 0.3 * n)[..., None]
    m, ids = stamp_dots(size, rng, 1400, 0.8, 2.4)
    pc = lerp(srgb("#6f6a60"), srgb("#a39c8c"), ids)
    col = lerp(col, pc, (m > 0.2) * 0.9)
    gm = smooth01(fbm(size, seed + 2, base=6, octaves=4), 0.6, 0.75)
    col = lerp(col, srgb("#5c6e30"), gm * 0.6)
    h = 0.4 + 0.3 * n + 0.4 * m
    return {"col": col, "rough": np.clip(0.9 - 0.3 * smooth01(wet, 0.5, 0.8), 0, 1), "height": h}


def paddy(size=512, rows=24, seed=61, young=False):
    """Sawah: baris rumpun padi (helai) di atas air keruh yang memantul."""
    rng = np.random.default_rng(seed)
    water = srgb("#5d6640") if not young else srgb("#6b6b48")
    col = np.repeat(water[None, None, :], size, 0).repeat(size, 1) * (0.9 + 0.2 * fbm(size, seed, 4, 4))[..., None]
    h = np.zeros((size, size), np.float32)
    rh = size / rows
    g1 = srgb("#7fa63a") if not young else srgb("#a3be4c")
    g2 = srgb("#5d852c") if not young else srgb("#86a63c")
    for r in range(rows):
        yc = (r + 0.5) * rh
        nclump = int(size / 7)
        cx = (np.arange(nclump) + rng.random(nclump) * 0.5) * 7
        for x0 in cx:
            nb = rng.integers(6, 12)
            for _ in range(nb):
                a = rng.normal(-math.pi / 2, 0.7)
                L = rng.uniform(3, rh * (0.75 if not young else 0.55))
                c = lerp(g2, g1, rng.random()) * rng.uniform(0.9, 1.1)
                for k in range(int(L)):
                    xi = int(x0 + math.cos(a) * k * 0.6) % size
                    yi = int(yc + rh * 0.25 + math.sin(a) * k) % size
                    col[yi, xi] = c * (0.8 + 0.3 * k / L)
                    h[yi, xi] = 0.4 + 0.6 * k / L
    rough = np.where(h > 0, 0.75, 0.18).astype(np.float32)
    return {"col": col, "rough": rough, "height": C._blur(h, 1)}
