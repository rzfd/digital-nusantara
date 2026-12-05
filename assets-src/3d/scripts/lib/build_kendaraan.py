"""Mobil car_a: MPV kecil khas Indonesia, 4.5 x 1.8 x ~1.65 m, depan menghadap +X.
Jalankan: blender --background --python scripts/build_kendaraan.py
Hasil: scene SC_kendaraan, render ke renders/, file blend/kendaraan.blend.
"""
import sys, os, math, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(globals().get("__file__", r"D:\Blender-DigitalNusantara\scripts\x.py"))))
import common as C
importlib.reload(C)
from mathutils import Matrix, Vector

RX = Matrix.Rotation(math.radians(90), 4, "X")  # profil XY -> sisi XZ, ekstrusi sepanjang -Y


def mats(body_hex="#ebe9e3"):
    return {
        "body": C.material("M_car_body_white", body_hex, 0.22, 0.0),
        "glass": C.material("M_car_glass", "#1d272f", 0.04),
        "arch": C.material("M_wheel_arch", "#0f0f10", 0.9),
        "trim": C.material("M_car_trim", "#2b2d30", 0.6),
        "tire": C.material("M_tire", "#1d1d1f", 0.9),
        "rim": C.material("M_rim", "#b9bcc0", 0.35, 0.8),
        "head": C.material("M_headlight", "#f4f1e6", 0.2, emission=("#fff4d8", 0.6)),
        "tail": C.material("M_taillight", "#a3201d", 0.3),
        "plate": C.material("M_plate", "#1a1a1a", 0.6),
        "plate_rim": C.material("M_plate_rim", "#d9d9d9", 0.6),
        "stripe": C.material("M_car_stripe", "#c9652e", 0.5),
    }


# (x, z_bawah, z_garis_pinggang, z_atas, setengah_lebar_badan, setengah_lebar_atap)
STATIONS = [
    (-2.30, 0.42, 0.92, 1.50, 0.80, 0.62),
    (-2.24, 0.34, 0.96, 1.60, 0.86, 0.66),
    (-2.10, 0.31, 0.99, 1.65, 0.88, 0.68),
    (-1.70, 0.30, 1.00, 1.67, 0.89, 0.69),
    (-1.58, 0.30, 1.00, 1.67, 0.89, 0.69),
    (-0.66, 0.30, 1.00, 1.68, 0.89, 0.69),
    (-0.56, 0.30, 1.00, 1.68, 0.89, 0.69),
    (0.25, 0.30, 0.99, 1.64, 0.89, 0.68),
    (0.70, 0.30, 0.98, 1.34, 0.89, 0.75),
    (1.15, 0.30, 0.97, 1.03, 0.89, 0.84),
    (1.70, 0.31, 0.92, 0.95, 0.88, 0.84),
    (2.10, 0.34, 0.84, 0.87, 0.86, 0.80),
    (2.28, 0.42, 0.70, 0.75, 0.80, 0.74),
]
SIDE_GLASS = {1, 2, 4, 6, 7}      # interval stasiun dengan kaca samping
WINDSHIELD = {7, 8}               # interval dengan kaca depan di segmen atap


def ring(x, zb, zl, zt, hw, ht):
    half = [(0.0, zb), (hw - 0.10, zb), (hw, zb + 0.12), (hw + 0.015, (zb + zl) / 2), (hw, zl),
            (ht, zt - 0.07), (ht - 0.12, zt), (0.0, zt)]
    full = half + [(-y, z) for (y, z) in reversed(half[1:-1])]
    return [Vector((x, y, z)) for (y, z) in full]


def build_car(name, coll, M, loc=(0, 0, 0)):
    mb = C.MB(name + "_visual", tex_m=4.0)
    rings = [ring(*s) for s in STATIONS]
    n = len(rings[0])
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for j in range(n):
            k = (j + 1) % n
            seg = j
            m = M["body"]
            if seg in (4, 9) and i in SIDE_GLASS:
                m = M["glass"]
            if seg in (5, 6, 7, 8) and i in WINDSHIELD:
                m = M["glass"]
            if seg in (0, 13):
                m = M["trim"]
            f = mb.face([tuple(A[j]), tuple(A[k]), tuple(B[k]), tuple(B[j])], m)
            f.smooth = True
    # tutup belakang: bawah bodi, atas kaca belakang
    R0 = rings[0]
    mb.face_dir([tuple(R0[i]) for i in (0, 1, 2, 3, 4, 10, 11, 12, 13)], M["body"], (-1, 0, 0))
    mb.face_dir([tuple(R0[i]) for i in (4, 5, 6, 7, 8, 9, 10)], M["glass"], (-1, 0, 0))
    RN = rings[-1]
    mb.face_dir([tuple(RN[i]) for i in range(n)], M["body"], (1, 0, 0))
    # gril, lampu depan, bumper
    mb.box(2.25, -0.42, 0.50, 2.31, 0.42, 0.66, M["trim"], sides="+x-y+y")
    for sy in (-1, 1):
        y0, y1 = sorted((sy * 0.48, sy * 0.78))
        mb.box(2.12, y0, 0.72, 2.27, y1, 0.82, M["head"], sides="+x-y+y")
        ty0, ty1 = sorted((sy * 0.56, sy * 0.79))
        mb.box(-2.33, ty0, 0.72, -2.27, ty1, 1.12, M["tail"], sides="-x-y+y")
        # spion
        my0, my1 = sorted((sy * 0.90, sy * 1.03))
        mb.box(1.02, my0, 1.00, 1.18, my1, 1.12, M["body"], bottom=True)
        mb.box(1.10, my0, 0.99, 1.13, my1, 1.01, M["trim"], top=False, bottom=True, sides="")
        # gagang pintu
        for hx in (-0.95, 0.05):
            hy = sy * 0.912
            mb.box(hx, min(hy, hy + sy * 0.015), 0.86, hx + 0.16, max(hy, hy + sy * 0.015), 0.89, M["trim"], sides="-y+y")
        # strip aksen samping
        y = sy * 0.906
        mb.box(-2.15, min(y, y + sy * 0.012), 0.55, 2.0, max(y, y + sy * 0.012), 0.60, M["stripe"], sides="-y+y", top=False)
        # rel atap
        ry = sy * 0.55
        mb.box(-1.95, ry - 0.025, 1.68, 0.05, ry + 0.025, 1.73, M["rim"])
    mb.box(2.20, -0.86, 0.30, 2.34, 0.86, 0.48, M["trim"], bottom=True)
    mb.box(-2.36, -0.84, 0.30, -2.22, 0.84, 0.50, M["trim"], bottom=True)
    mb.box(2.34, -0.26, 0.34, 2.355, 0.26, 0.46, M["plate"], sides="+x-y+y")
    mb.box(-2.375, -0.26, 0.52, -2.33, 0.26, 0.64, M["plate"], sides="-x-y+y")
    # roda: rongga spatbor gelap + ban + velg 5 jari
    for x in (1.40, -1.40):
        for sy in (-1, 1):
            Rw = RX if sy < 0 else Matrix.Rotation(math.radians(-90), 4, "X")
            Ta = Matrix.Translation((x, sy * 0.912, 0.33))
            mb.cyl(0.44, 0.0, 0.004, M["arch"], seg=18, M=Ta @ Rw, top=True, smooth=False)
            T = Matrix.Translation((x, sy * 0.72, 0.33))
            mb.cyl(0.33, 0.0, 0.20, M["tire"], seg=18, M=T @ Rw, top=False, smooth=True)
            mb.cyl(0.33, 0.20, 0.215, M["tire"], seg=18, M=T @ Rw, r_top=0.24, top=False, smooth=True)
            mb.cyl(0.24, 0.215, 0.22, M["rim"], seg=18, M=T @ Rw, r_top=0.23, top=True, smooth=False)
            for s in range(5):
                a = 2 * math.pi * s / 5
                Ms = T @ Rw @ Matrix.Translation((0.14 * math.cos(a), 0.14 * math.sin(a), 0.222)) @ Matrix.Rotation(a, 4, "Z")
                mb.box(-0.035, -0.03, 0, 0.035, 0.03, 0.004, M["arch"], Ms, sides="")
            mb.cyl(0.05, 0.22, 0.235, M["trim"], seg=8, M=T @ Rw, top=True, smooth=False)
    ob = mb.finish(coll, sharp_angle=math.radians(50))
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    col = C.make_collider(ob, name + "_collider", coll, dims=(4.7, 1.9, 1.75))
    return ob, col


def build_car_old(name, coll, M, loc=(0, 0, 0)):
    mb = C.MB(name + "_visual", tex_m=4.0)
    W = 1.78
    # badan bawah (profil samping diekstrusi selebar W)
    lower = [(-2.22, 0.30), (2.18, 0.30), (2.26, 0.52), (2.24, 0.80), (1.95, 0.92), (1.20, 1.02),
             (-2.18, 1.06), (-2.26, 0.78), (-2.25, 0.45)]
    mb.prism(lower, -W / 2, W / 2, M["body"], RX, bottom=True)
    # kabin kaca
    cab = [(1.18, 1.0), (0.22, 1.56), (-1.92, 1.61), (-2.16, 1.04)]
    Wc = 1.56
    mb.prism(cab, -Wc / 2, Wc / 2, M["glass"], RX, bottom=True)
    # atap + pilar (warna bodi)
    mb.box(-1.97, -0.8, 1.58, 0.26, 0.8, 1.66, M["body"], bottom=True)
    for x0, x1 in ((-0.62, -0.50), (-1.75, -1.55)):
        mb.box(x0, -Wc / 2 - 0.015, 1.04, x1, Wc / 2 + 0.015, 1.60, M["body"], top=False)
    # pilar A miring
    for sy in (-1, 1):
        a = Vector((1.16, sy * (Wc / 2 + 0.01), 1.02)); b = Vector((0.22, sy * (Wc / 2 + 0.01), 1.58))
        v = b - a
        Mx = Matrix.Translation(a) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mb.box(-0.04, -0.03, 0, 0.04, 0.03, v.length, M["body"], Mx, top=False)
    # strip samping
    for sy in (-1, 1):
        y = sy * (W / 2 + 0.005)
        mb.box(-2.1, min(y, y + sy * 0.01), 0.62, 2.0, max(y, y + sy * 0.01), 0.70, M["stripe"], sides="-y+y", top=False)
    # bumper, gril, lampu, plat
    mb.box(2.12, -0.88, 0.30, 2.32, 0.88, 0.48, M["trim"], bottom=True)
    mb.box(-2.32, -0.88, 0.30, -2.16, 0.88, 0.46, M["trim"], bottom=True)
    mb.box(2.22, -0.45, 0.58, 2.27, 0.45, 0.74, M["trim"], sides="+x-y+y")
    for sy in (-1, 1):
        mb.box(2.12, sy * 0.80 - 0.18, 0.70, 2.25, sy * 0.80 + 0.18, 0.82, M["head"], sides="+x-y+y")
        mb.box(-2.29, sy * 0.78 - 0.12, 0.62, -2.20, sy * 0.78 + 0.12, 0.92, M["tail"], sides="-x-y+y")
        # spion
        mb.box(1.05, sy * 0.89 - 0.06 + sy * 0.06, 1.05, 1.22, sy * 0.89 + 0.06 + sy * 0.06, 1.16, M["trim"], bottom=True)
    mb.box(2.32, -0.26, 0.33, 2.34, 0.26, 0.45, M["plate"], sides="+x-y+y")
    mb.box(-2.34, -0.26, 0.48, -2.27, 0.26, 0.60, M["plate"], sides="-x-y+y")
    # roda
    for x in (1.42, -1.42):
        for sy in (-1, 1):
            T = Matrix.Translation((x, sy * 0.68, 0.33))
            R = RX if sy < 0 else Matrix.Rotation(math.radians(-90), 4, "X")
            mb.cyl(0.33, 0.0, 0.22, M["tire"], seg=14, M=T @ R, top=True, smooth=True)
            mb.cyl(0.20, 0.22, 0.235, M["rim"], seg=10, M=T @ R, top=True, smooth=False)
            # lengkung spatbor gelap
            mb.box(x - 0.42, sy * (W / 2) - 0.012, 0.30, x + 0.42, sy * (W / 2) + 0.012, 0.42, M["trim"], top=False, sides="-y+y")
    ob = mb.finish(coll, bevel=0.035)
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    col = C.make_collider(ob, name + "_collider", coll)
    return ob, col


def build_motor(name, coll, M, body_hex, loc=(0, 0, 0)):
    """Motor matic ~1.85 x 0.68 x 1.1 m, depan +X."""
    mb = C.MB(name + "_visual", tex_m=2.0)
    body = C.material("M_motor_" + body_hex.strip("#"), body_hex, 0.3)
    seat = C.material("M_motor_seat", "#1c1b1a", 0.7)
    dark = M["trim"]
    hw = 0.17
    mb.prism([(-0.86, 0.36), (-0.18, 0.36), (-0.12, 0.74), (-0.30, 0.80), (-0.88, 0.78), (-0.92, 0.55)], -hw, hw, body, RX, bottom=True)
    mb.box(-0.84, -0.15, 0.78, -0.16, 0.15, 0.88, seat, bottom=True)                    # jok
    mb.box(-0.20, -0.16, 0.30, 0.36, 0.16, 0.37, dark, bottom=True)                      # dek kaki
    mb.prism([(0.28, 0.30), (0.46, 0.30), (0.62, 0.92), (0.50, 1.00), (0.40, 0.95)], -0.19, 0.19, body, RX, bottom=True)  # tameng depan
    mb.box(0.50, -0.34, 0.99, 0.57, 0.34, 1.03, dark, bottom=True)                       # setang
    for sy in (-1, 1):
        mb.box(0.47, sy * 0.36 - 0.03, 0.98, 0.58, sy * 0.36 + 0.03, 1.05, seat, bottom=True)   # handgrip
        mb.box(0.56, sy * 0.23 - 0.02, 1.03, 0.58, sy * 0.23 + 0.02, 1.16, dark)            # tangkai spion
        mb.box(0.54, sy * 0.23 - 0.05, 1.16, 0.6, sy * 0.23 + 0.05, 1.22, dark, bottom=True)
    mb.box(0.60, -0.08, 0.82, 0.66, 0.08, 0.92, M["head"], sides="+x-y+y")               # lampu depan
    mb.box(-0.93, -0.07, 0.66, -0.88, 0.07, 0.72, M["tail"], sides="-x-y+y")             # lampu belakang
    mb.box(-0.95, -0.12, 0.52, -0.80, 0.12, 0.56, dark)                                  # spakbor belakang
    # garpu depan + roda
    a, b = Vector((0.60, 0, 0.98)), Vector((0.66, 0, 0.27))
    v = b - a
    Mf = Matrix.Translation(a) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mb.box(-0.025, -0.09, 0, 0.025, 0.09, v.length, dark, Mf)
    for x in (0.66, -0.62):
        T = Matrix.Translation((x, 0.05, 0.27)) @ RX
        mb.cyl(0.27, 0.0, 0.10, M["tire"], seg=14, M=T, top=True, bottom=True, smooth=True)
        T2 = Matrix.Translation((x, 0.058, 0.27)) @ RX
        mb.cyl(0.15, 0.0, 0.116, M["rim"], seg=10, M=T2, top=True, bottom=True, smooth=False)
    mb.box(-0.62, -0.22, 0.25, -0.15, -0.16, 0.33, M["rim"])                              # knalpot
    ob = mb.finish(coll, sharp_angle=math.radians(50))
    C.set_origin_bottom_center(ob)
    ob.location = Vector(loc)
    C.make_collider(ob, name + "_collider", coll, dims=(1.9, 0.75, 1.2))
    return ob


def build():
    sc = C.get_scene("SC_kendaraan")
    coll = C.get_collection("kendaraan", sc)
    C.clear_collection(coll)
    M = mats()
    car, col = build_car("car_a", coll, M)
    motors = [build_motor("motor_a", coll, M, "#b8322a", (0, 6, 0)), build_motor("motor_b", coll, M, "#222326", (3, 6, 0)),
              build_motor("motor_c", coll, M, "#2f5b9a", (6, 6, 0))]
    cam = C.render_rig(sc)
    C.render_objects(sc, cam, [car], os.path.join(C.RENDERS, "car_a.png"))
    # arah lain (diputar 90 deg) untuk cek bentuk dari sisi belakang
    car.rotation_euler.z = math.radians(180)
    C.render_objects(sc, cam, [car], os.path.join(C.RENDERS, "car_a_back.png"))
    car.rotation_euler.z = 0
    C.render_objects(sc, cam, motors, os.path.join(C.RENDERS, "motor_abc.png"))
    for m in motors:
        print(m.name, "tris", C.tris(m))
    blend = C.save_group(sc, "kendaraan.blend")
    print("car_a tris", C.tris(car), "dims", tuple(round(v, 2) for v in car.dimensions))
    print("saved", blend)


if __name__ == "__main__":
    build()
