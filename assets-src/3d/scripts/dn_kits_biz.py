"""BIZ-001 isp_office (famili OFFICE): builder baru untuk L1 (ISP rumahan) dan L5 (National HQ).
L2 ruko = build_level.office_lv1, L3 kantor kecil = build_properti.office (kantor Nusantara Net di peta),
L4 gedung IT regional = build_level.office_lv3."""
import math
from mathutils import Vector, Matrix
import common as C
import build_rumah as BR
import build_level as BL


def isp_rumahan(coll):
    """L1: rumah warga 7.6 x 6 m yang dipakai jadi ISP rumahan: papan nama, tiang antena + sektor, kabel ke tiang."""
    M = BL.mats()
    w, d = 7.6, 6.0

    def extra(mb, w_, d_, zt, door_u):
        # papan nama berkaki dua di halaman depan (papan di dinding tertutup teritis 0.9 m dari sudut kamera isometrik)
        sx, sy = door_u + 3.3, -d_ / 2 - 1.9
        for px in (sx - 1.05, sx + 1.05):
            mb.box(px - 0.04, sy - 0.04, 0, px + 0.04, sy + 0.04, 1.95, M["galv"])
        Fs = BL.T(sx, sy + 0.06, 0)
        BL.sign_board(mb, M, Fs, -1.25, 1.25, 1.3, 1.95, "NUSANTARA NET", 0.24, y=-0.06)
        mb.box(-1.25 + sx, sy + 0.0, 1.12, 1.25 + sx, sy + 0.06, 1.3, M["mart_o"], sides="-y+x-x+y")
        BL.txt(mb, "PASANG WIFI", 0.12, M["sign_text"], Fs, 0, 1.21, y=-0.07)
        # tiang antena galvanis di sisi kanan-belakang rumah (menempel dinding samping)
        bx, by = w_ / 2 + 0.25, d_ / 2 - 1.0
        BL.limb(mb, (bx, by, 0), (bx, by, zt + 4.2), 0.05, 0.04, M["galv"], seg=6, smooth=False)
        for z in (1.2, zt - 0.3):
            mb.box(w_ / 2, by - 0.03, z, bx, by + 0.03, z + 0.06, M["galv"])
        for k in range(3):
            a = math.radians(-90 + 120 * k)
            Ma = BL.T(bx + 0.18 * math.cos(a), by + 0.18 * math.sin(a), zt + 3.2) @ BL.RZ(a + math.pi / 2)
            mb.box(-0.08, -0.03, 0, 0.08, 0.03, 0.75, M["dish"], Ma)
        # kotak perangkat (outdoor box) di tiang + kabel turun
        mb.box(bx - 0.15, by - 0.25, 1.4, bx + 0.15, by - 0.08, 1.85, M["odp"], bottom=True)
        BL.limb(mb, (bx, by - 0.12, 1.85), (bx, by - 0.08, zt + 3.2), 0.012, 0.012, M["cable"], seg=4, smooth=False)
        # parabola kecil di atap
        dc = Vector((-w_ / 4, d_ / 4, zt + 1.3))
        nrm = Vector((-1, -1, 1.1)).normalized()
        Md = BL.T(*dc) @ nrm.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mb.cyl(0.06, 0.0, 0.16, M["dish"], seg=14, M=Md, r_top=0.42, top=False, bottom=True, smooth=True)

    vis, col = BR.build_house("isp_l1", coll, {k[2:]: v for k, v in M.items() if k.startswith("r_")}, w=w, d=d, roof="t", wall="wall", extra=extra)
    return dict(visual=vis, collider=col,
                sockets={"door": (-w / 2 + 1.7, -d / 2 - 0.9, 0), "fiber": (w / 2 + 0.25, d / 2 - 1.0, 4.5), "parking": (-w / 2 + 4.3, -d / 2 - 2.2, 0)},
                meta={"upgrade_family": "OFFICE", "tier": "L1 ISP rumahan", "footprint_m": [w, d]})


def hq_l5(coll):
    """L5 National HQ: podium 2 lantai 30x22 m + menara 9 lantai 18x14 m berdinding kaca, mahkota bersinyal,
    helipad, plaza, parkir, tiang bendera, papan nama."""
    M = BL.mats()
    mb = C.MB("hq_l5", tex_m=4.0)
    s = "-y+x-x"
    # plaza
    PW, PD = 30.0, 22.0
    mb.box(-PW / 2 - 4, -PD / 2 - 14, 0, PW / 2 + 4, PD / 2 + 3, 0.2, M["conc"])
    BL.parking_lines(mb, M, PW / 2 - 16.0, -PD / 2 - 13.0, 6, bay_w=2.6, bay_d=5.0)
    # podium 2 lantai (lantai 4.5 m)
    z0, ph = 0.2, 9.0
    mb.box(-PW / 2, -PD / 2, z0, PW / 2, PD / 2, z0 + ph, M["white"], top=True)
    F = BR.facade_M("front", PW, PD)
    Fr = BR.facade_M("right", PW, PD)
    for Fx, L in ((F, PW), (Fr, PD)):
        for f in range(2):
            zb = z0 + f * 4.5
            u0, u1 = -L / 2 + 1.0, L / 2 - 1.0
            mb.box(u0, -0.06, zb + 0.6, u1, -0.02, zb + 3.9, M["glass_cw"], Fx, sides=s, top=False)
            n = int((u1 - u0) / 1.8)
            for i in range(n + 1):
                uu = u0 + (u1 - u0) * i / n
                mb.box(uu - 0.06, -0.12, zb + 0.6, uu + 0.06, -0.03, zb + 3.9, M["frame"], Fx, sides=s)
    # kanopi lobi + tiang
    mb.box(-6.0, -PD / 2 - 5.0, 5.0, 6.0, -PD / 2, 5.4, M["white"], bottom=True)
    for x in (-5.6, 5.6):
        mb.cyl(0.2, 0.2, 5.0, M["steel"], seg=10, M=BL.T(x, -PD / 2 - 4.6, 0), smooth=True)
    mb.box(-4.0, -PD / 2 - 2.0, 0.2, 4.0, -PD / 2, 0.45, M["plinth"])
    BL.sign_board(mb, M, F, -9.0, 9.0, z0 + ph + 0.2, z0 + ph + 1.5, "NUSANTARA NET", 1.0)
    # menara 9 lantai di atas podium (agak ke belakang)
    TW, TD, fh, nf = 18.0, 14.0, 3.6, 9
    ty = 2.5
    tz0 = z0 + ph
    tz1 = tz0 + fh * nf
    Tt = BL.T(0, ty, 0)
    mb.box(-TW / 2, -TD / 2, tz0, TW / 2, TD / 2, tz1, M["glass_cw"], Tt, top=False)
    FT = Tt @ BR.facade_M("front", TW, TD)
    FTr = Tt @ BR.facade_M("right", TW, TD)
    FTl = Tt @ BR.facade_M("left", TW, TD)
    FTb = Tt @ BR.facade_M("back", TW, TD)
    for Fx, L in ((FT, TW), (FTr, TD), (FTl, TD), (FTb, TW)):
        for f in range(nf + 1):                                                  # pita lantai putih
            zb = tz0 + f * fh
            mb.box(-L / 2 - 0.05, -0.15, zb - 0.25, L / 2 + 0.05, 0.0, zb + 0.25, M["white"], Fx, sides=s, bottom=True)
        n = int(L / 2.0)
        for i in range(n + 1):                                                   # sirip vertikal
            uu = -L / 2 + L * i / n
            mb.box(uu - 0.08, -0.35, tz0, uu + 0.08, 0.0, tz1, M["frame"], Fx, sides=s, top=True)
    # mahkota: atap + parapet tinggi + logo/papan nama + helipad + menara antena
    mb.box(-TW / 2 - 0.3, -TD / 2 - 0.3, tz1, TW / 2 + 0.3, TD / 2 + 0.3, tz1 + 2.2, M["white"], Tt)
    BL.sign_board(mb, M, FT, -6.5, 6.5, tz1 + 0.35, tz1 + 1.85, "NUSANTARA NET", 0.95, y=-0.42)
    hz = tz1 + 2.25
    mb.cyl(5.5, tz1 + 2.2, hz, M["roof_flat"], seg=24, M=BL.T(-2.0, ty, 0), top=True, smooth=False)       # helipad
    for a in (0.0, 1.0):
        pass
    mb.box(-2.6, ty - 1.8, hz, -2.2, ty + 1.8, hz + 0.01, M["white_p"], sides="")                          # huruf H
    mb.box(-1.8, ty - 1.8, hz, -1.4, ty + 1.8, hz + 0.01, M["white_p"], sides="")
    mb.box(-2.2, ty - 0.2, hz, -1.8, ty + 0.2, hz + 0.01, M["white_p"], sides="")
    tb = Vector((TW / 2 - 2.5, ty + TD / 2 - 2.5, tz1 + 2.2))
    for (dx, dy) in ((-0.7, -0.7), (0.7, -0.7), (0.7, 0.7), (-0.7, 0.7)):
        BL.limb(mb, tb + Vector((dx, dy, 0)), tb + Vector((dx * 0.25, dy * 0.25, 12.0)), 0.07, 0.05, M["galv"], seg=4, smooth=False)
    for zz in (3.0, 6.0, 9.0):
        k = 1 - 0.75 * zz / 12.0
        mb.box(tb.x - 0.7 * k, tb.y - 0.7 * k, tb.z + zz, tb.x + 0.7 * k, tb.y + 0.7 * k, tb.z + zz + 0.08, M["galv"])
    mb.blob(tuple(tb + Vector((0, 0, 12.15))), 0.18, M["av_light"], subdiv=1, jitter=0)
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        Ma = BL.T(tb.x + 0.35 * math.cos(a), tb.y + 0.35 * math.sin(a), tb.z + 9.5) @ BL.RZ(a + math.pi / 2)
        mb.box(-0.13, -0.05, 0, 0.13, 0.05, 1.5, M["dish"], Ma)
    for i in range(5):                                                                                     # unit AC/chiller di podium
        mb.box(PW / 2 - 6.0 + 0.0, -PD / 2 + 1.5 + i * 1.6, tz0, PW / 2 - 4.6, -PD / 2 + 2.7 + i * 1.6, tz0 + 1.1, M["dish"])
    for i, x in enumerate((-PW / 2 - 2.5, -PW / 2 - 1.0, PW / 2 + 1.0)):
        BL.flagpole(mb, M, x, -PD / 2 - 9.0, H=10.0 if i == 1 else 9.0)
    ob = mb.finish(coll)
    C.set_origin_bottom_center(ob)
    ob.location = (0, 0, 0)
    col = C.make_collider(ob, "hq_collider", coll, dims=(PW, PD, tz1 + 2.2))
    return dict(visual=ob, collider=col,
                sockets={"door": (0, -PD / 2 - 5.5 + 0.0, 0), "fiber": (PW / 2, PD / 2 - 1.0, 0.5), "parking": (PW / 2 - 8.0, -PD / 2 - 10.5, 0)},
                meta={"upgrade_family": "OFFICE", "tier": "L5 National HQ", "floors": 2 + nf, "height_m": round(tz1 + 14.4, 1)})
