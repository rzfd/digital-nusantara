"""Rumah kampung 1 lantai: house_a (dasar), house_b (atap slate), house_c (lebih besar),
house_d (teras + pagar rendah). Jalankan: blender --background --python scripts/build_rumah.py
Hasil: scene SC_rumah, render ke renders/, file blend/rumah.blend.
"""
import sys, os, math, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(globals().get("__file__", r"D:\Blender-DigitalNusantara\scripts\x.py"))))
import common as C
importlib.reload(C)
import texreal as TR
importlib.reload(TR)
from mathutils import Matrix, Vector


# Warna genteng terakota dikalibrasi ke reference/kampung.webp (median atap = #b55133 setelah cahaya).
TERRACOTTA = "#a8432a"
RIDGE_T = "#863319"
EAVE_OVER = 0.9       # teritis atap (m); reference memperlihatkan teritis lebar


def mats():
    M = {}
    M["roof_t"] = TR.pbr("M_roof_terracotta", TR.roof_tiles(TERRACOTTA, seed=3, clean=True), normal=0.45, relief=7)
    M["roof_s"] = TR.pbr("M_roof_slate", TR.roof_tiles("#5a6c82", seed=5, slate=True, clean=True), normal=0.35, relief=6)
    M["ridge_t"] = C.material("M_ridge_terracotta", RIDGE_T, 0.7)
    M["ridge_s"] = C.material("M_ridge_slate", "#465566", 0.7)
    M["wall"] = TR.pbr("M_wall_cream", TR.plaster("#e8dcc3", seed=11), normal=0.1, relief=3)
    M["wall2"] = TR.pbr("M_wall_bone", TR.plaster("#efe9dc", seed=12), normal=0.1, relief=3)
    M["dado"] = C.material("M_wall_dado", "#c9b69a", 0.9)
    M["plinth"] = TR.pbr("M_plinth", TR.concrete("#9a9083", seed=13, stain=0.03, speck=0.03), normal=0.3, relief=4)
    M["vent"] = C.material("M_roster_dark", "#3d3a36", 0.9)
    M["fascia"] = C.material("M_fascia", "#f3ede2", 0.8)
    M["frame"] = C.material("M_window_frame", "#f4f1ea", 0.6)
    M["glass"] = C.material("M_glass", "#3b4f5e", 0.15)
    M["door"] = TR.pbr("M_door_wood", TR.wood("#6c4225", seed=14), normal=0.5, relief=5)
    M["tile"] = C.material("M_porch_tile", "#b9a68c", 0.8)
    M["post"] = C.material("M_post_white", "#efe9de", 0.8)
    M["fence"] = C.material("M_fence_white", "#ece6da", 0.8)
    M["brick"] = C.material("M_brick_pillar", "#a85b3b", 0.9)
    return M


def facade_M(side, w, d):
    """Matriks dari koordinat fasad (u=x sepanjang dinding, -y = keluar, z) ke koordinat rumah."""
    ang, t = {"front": (0, (0, -d / 2, 0)), "right": (90, (w / 2, 0, 0)),
              "back": (180, (0, d / 2, 0)), "left": (-90, (-w / 2, 0, 0))}[side]
    return Matrix.Translation(t) @ Matrix.Rotation(math.radians(ang), 4, "Z")


def window(mb, M, u, z0, ww, wh, m, shutters=False):
    F = m["frame"]
    s = "-y+x-x"
    mb.box(u - ww / 2 - 0.08, -0.05, z0 - 0.08, u + ww / 2 + 0.08, 0, z0 + wh + 0.08, F, M, sides=s)   # kusen
    mb.box(u - ww / 2, -0.07, z0, u + ww / 2, -0.04, z0 + wh, m["glass"], M, sides=s, top=False)      # kaca
    mb.box(u - 0.025, -0.09, z0, u + 0.025, -0.05, z0 + wh, F, M, sides=s)                             # tiang tengah
    mb.box(u - ww / 2, -0.09, z0 + wh * 0.62, u + ww / 2, -0.05, z0 + wh * 0.62 + 0.05, F, M, sides=s)  # palang
    mb.box(u - ww / 2 - 0.14, -0.16, z0 - 0.14, u + ww / 2 + 0.14, 0, z0 - 0.06, F, M, sides=s)        # ambang
    mb.box(u - ww / 2 - 0.12, -0.12, z0 + wh + 0.08, u + ww / 2 + 0.12, 0, z0 + wh + 0.16, m["dado"], M, sides=s)  # lis atas
    roster(mb, M, u, z0 + wh + 0.24, ww, m)


def roster(mb, M, u, z0, ww, m, hh=0.24):
    """Lubang angin (roster) khas rumah Indonesia: bingkai + kotak-kotak gelap."""
    if "vent" not in m:
        return
    s = "-y+x-x"
    n = max(3, int(ww / 0.24))
    cw = ww / n
    mb.box(u - ww / 2 - 0.04, -0.03, z0 - 0.04, u + ww / 2 + 0.04, 0, z0 + hh + 0.04, m["frame"], M, sides=s)
    for i in range(n):
        x0 = u - ww / 2 + i * cw + 0.03
        mb.box(x0, -0.035, z0 + 0.03, x0 + cw - 0.06, -0.03, z0 + hh - 0.03, m["vent"], M, sides="-y", top=False)


def door(mb, M, u, z0, m, dw=0.95, dh=2.1):
    F = m["frame"]
    s = "-y+x-x"
    mb.box(u - dw / 2 - 0.09, -0.05, z0, u + dw / 2 + 0.09, 0, z0 + dh + 0.09, F, M, sides=s)
    mb.box(u - dw / 2, -0.08, z0, u + dw / 2, -0.04, z0 + dh, m["door"], M, sides=s)
    for zz in (z0 + 0.25, z0 + 1.15):  # panel pintu
        mb.box(u - dw / 2 + 0.12, -0.10, zz, u + dw / 2 - 0.12, -0.07, zz + 0.75, m["door"], M, sides=s)
    mb.box(u + dw / 2 - 0.16, -0.13, z0 + 1.0, u + dw / 2 - 0.10, -0.08, z0 + 1.08, m["frame"], M, sides=s)  # gagang
    # ventilasi atas pintu (roster)
    mb.box(u - dw / 2, -0.07, z0 + dh + 0.14, u + dw / 2, -0.03, z0 + dh + 0.36, m["glass"], M, sides=s)
    mb.box(u - dw / 2 - 0.06, -0.05, z0 + dh + 0.09, u + dw / 2 + 0.06, 0, z0 + dh + 0.41, F, M, sides=s, top=True)


def hip_roof(mb, w, d, z, over, pitch_h, mroof, mridge, mfascia):
    a, b = w / 2 + over, d / 2 + over
    h = pitch_h
    if d >= w:
        r0, r1 = (0, -(b - a), z + h), (0, b - a, z + h)
        c = [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]
        mb.face([c[0], c[1], r0], mroof)
        mb.face([c[1], c[2], r1, r0], mroof)
        mb.face([c[2], c[3], r1], mroof)
        mb.face([c[3], c[0], r0, r1], mroof)
        mb.box(-0.09, r0[1] - 0.05, z + h - 0.06, 0.09, r1[1] + 0.05, z + h + 0.07, mridge)
    else:
        r0, r1 = (-(a - b), 0, z + h), (a - b, 0, z + h)
        c = [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]
        mb.face([c[0], c[1], r1, r0], mroof)
        mb.face([c[1], c[2], r1], mroof)
        mb.face([c[2], c[3], r0, r1], mroof)
        mb.face([c[3], c[0], r0], mroof)
        mb.box(r0[0] - 0.05, -0.09, z + h - 0.06, r1[0] + 0.05, 0.09, z + h + 0.07, mridge)
    # lis/fascia keliling
    ft = 0.16
    cb = [(-a, -b), (a, -b), (a, b), (-a, b)]
    for i in range(4):
        (x0, y0), (x1, y1) = cb[i], cb[(i + 1) % 4]
        mb.face([(x0, y0, z - ft), (x1, y1, z - ft), (x1, y1, z), (x0, y0, z)], mfascia)
    mb.face([(x, y, z - ft) for x, y in reversed(cb)], mfascia)  # plafon teritis
    # bubungan jurai (hip ridge caps)
    rr = [r0, r0, r1, r1] if d >= w else [r0, r1, r1, r0]
    for (cx, cy, cz), (rx, ry, rz) in zip(c, rr):
        v = Vector((rx - cx, ry - cy, rz - cz))
        L = v.length
        Mx = Matrix.Translation((cx, cy, cz)) @ v.to_track_quat("Z", "X").to_matrix().to_4x4()
        mb.box(-0.06, -0.06, 0, 0.06, 0.06, L, mridge, Mx, sides="-y+x+y-x", top=False)


def build_house(name, coll, M, w=7.0, d=8.0, wall_h=3.0, roof="t", wall="wall", porch=False, fence=False, loc=(0, 0, 0), extra=None, over=None):
    mb = C.MB(name + "_visual", tex_m=2.0)
    pl = 0.35
    mb.box(-w / 2 - 0.2, -d / 2 - 0.2, 0, w / 2 + 0.2, d / 2 + 0.2, pl, M["plinth"])
    zt = pl + wall_h
    mb.box(-w / 2, -d / 2, pl, w / 2, d / 2, zt, M[wall], top=False)
    mb.box(-w / 2 - 0.02, -d / 2 - 0.02, pl, w / 2 + 0.02, d / 2 + 0.02, pl + 0.45, M["dado"], top=True)
    # bukaan
    door_u = -w / 2 + 1.7
    door(mb, facade_M("front", w, d), door_u, pl, M)
    window(mb, facade_M("front", w, d), door_u + 1.9, pl + 1.0, 1.1, 1.25, M)
    if w >= 7.5:
        window(mb, facade_M("front", w, d), door_u + 3.6, pl + 1.0, 1.1, 1.25, M)
    # rumah dangkal (d < 6.5 m): satu jendela samping di tengah, supaya jendela tidak berdempetan
    for u in ((-d / 2 + 2.0, d / 2 - 2.2) if d >= 6.5 else (0.0,)):
        window(mb, facade_M("right", w, d), u, pl + 1.0, 1.1, 1.25, M)
    window(mb, facade_M("left", w, d), 0, pl + 1.0, 1.1, 1.25, M)
    window(mb, facade_M("back", w, d), 0, pl + 1.2, 0.8, 0.9, M)
    door(mb, facade_M("back", w, d), -w / 2 + 1.4, pl, M, dw=0.85, dh=2.0)
    # tangga depan
    mb.box(door_u - 0.7, -d / 2 - 0.55, 0, door_u + 0.7, -d / 2 - 0.2, 0.18, M["plinth"])
    over = EAVE_OVER if over is None else over
    hip_roof(mb, w, d, zt, over, (min(w, d) / 2 + over) * 0.72, M["roof_" + roof], M["ridge_" + roof], M["fascia"])
    if not porch:
        # kanopi kecil di atas pintu depan + 2 siku penyangga
        Mf = facade_M("front", w, d)
        kx0, kx1 = door_u - 0.95, door_u + 0.95
        kz0, kz1, kd = pl + 2.62, pl + 2.42, 0.95
        mb.face([(kx0, 0, kz0), (kx0, -kd, kz1), (kx1, -kd, kz1), (kx1, 0, kz0)], M["roof_" + roof], Mf)
        mb.box(kx0, -kd, kz1 - 0.1, kx1, -kd + 0.04, kz1, M["fascia"], Mf, sides="-y+x-x")
        mb.box(kx0, -kd, kz1 - 0.1, kx1, 0, kz1 - 0.07, M["fascia"], Mf, top=False, bottom=True, sides="")
        for kx in (kx0 + 0.08, kx1 - 0.08):
            mb.box(kx - 0.03, -0.75, kz1 - 0.1, kx + 0.03, 0, kz1 - 0.04, M["frame"], Mf)
            mb.box(kx - 0.03, -0.06, kz1 - 0.55, kx + 0.03, 0, kz1 - 0.08, M["frame"], Mf)
    if porch:
        pw, pd = 3.6, 2.0
        x0, x1 = door_u - 1.0, door_u - 1.0 + pw
        y0 = -d / 2 - pd
        mb.box(x0, y0, 0, x1, -d / 2 - 0.2, pl, M["tile"])
        mb.box(door_u - 0.6, y0 - 0.35, 0, door_u + 0.6, y0, 0.18, M["plinth"])
        for px in (x0 + 0.12, x1 - 0.12):
            mb.box(px - 0.09, y0 + 0.03, pl, px + 0.09, y0 + 0.21, zt - 0.45 - 0.16, M["post"])
        # atap teras (genteng satu sisi) menempel di bawah teritis
        zr0, zr1 = zt - 0.05, zt - 0.45
        ye = y0 - 0.35
        mb.face([(x0 - 0.3, ye, zr1), (x1 + 0.3, ye, zr1), (x1 + 0.3, -d / 2, zr0), (x0 - 0.3, -d / 2, zr0)], M["roof_" + roof])
        mb.box(x0 - 0.3, ye, zr1 - 0.14, x1 + 0.3, ye + 0.03, zr1, M["fascia"], sides="-y+x-x")
        mb.box(x0 - 0.3, ye, zr1 - 0.18, x1 + 0.3, -d / 2, zr1 - 0.14, M["fascia"], top=False, bottom=True, sides="")
    if fence:
        fy = -d / 2 - 3.2
        fx0, fx1 = -w / 2 - 1.2, w / 2 + 1.2
        gate0, gate1 = door_u - 0.9, door_u + 0.9
        for px in (fx0, gate0, gate1, fx1):
            mb.box(px - 0.15, fy - 0.15, 0, px + 0.15, fy + 0.15, 1.05, M["brick"])
            mb.box(px - 0.19, fy - 0.19, 1.05, px + 0.19, fy + 0.19, 1.12, M["fascia"])
        for a0, a1 in ((fx0 + 0.15, gate0 - 0.15), (gate1 + 0.15, fx1 - 0.15)):
            mb.box(a0, fy - 0.08, 0, a1, fy + 0.08, 0.35, M["brick"])  # dinding rendah
            for zz in (0.55, 0.85):
                mb.box(a0, fy - 0.03, zz, a1, fy + 0.03, zz + 0.05, M["fence"])
            n = max(2, int((a1 - a0) / 0.35))
            for i in range(1, n):
                xx = a0 + (a1 - a0) * i / n
                mb.box(xx - 0.025, fy - 0.025, 0.35, xx + 0.025, fy + 0.025, 0.95, M["fence"])
        # pagar samping pendek
        for sx in (fx0, fx1):
            mb.box(sx - 0.06, fy, 0, sx + 0.06, -d / 2 - 0.2, 0.35, M["brick"])
    if extra:
        extra(mb, w, d, zt, door_u)
    ob = mb.finish(coll)
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    C.apply_transforms(ob)
    col = C.make_collider(ob, name + "_collider", coll)
    return ob, col


def build():
    import bpy
    sc = C.get_scene("SC_rumah")
    coll = C.get_collection("rumah", sc)
    C.clear_collection(coll)
    M = mats()
    specs = [
        ("house_a", dict(w=7.0, d=8.0, roof="t", wall="wall")),
        ("house_b", dict(w=7.0, d=8.0, roof="s", wall="wall")),
        ("house_c", dict(w=8.0, d=9.5, roof="t", wall="wall2")),
        ("house_d", dict(w=7.0, d=8.0, roof="t", wall="wall", porch=True, fence=True)),
    ]
    out = {}
    for i, (n, kw) in enumerate(specs):
        ob, col = build_house(n, coll, M, loc=(i * 16.0, 0, 0), **kw)
        out[n] = ob
    cam = C.render_rig(sc)
    paths = []
    for n, ob in out.items():
        paths.append(C.render_objects(sc, cam, [ob], os.path.join(C.RENDERS, n + ".png")))
    C.render_objects(sc, cam, list(out.values()), os.path.join(C.RENDERS, "rumah_lineup.png"), size=1024)
    blend = C.save_group(sc, "rumah.blend")
    for n, ob in out.items():
        print(n, "tris", C.tris(ob), "dims", tuple(round(v, 2) for v in ob.dimensions))
    print("saved", blend)


if __name__ == "__main__":
    build()
