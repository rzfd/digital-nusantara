"""Kendaraan P0 (VEH): motor teknisi L1/L2 (FLEET), motor warga, mobil pribadi x3, van ISP (FLEET L4).
Model desain menghadap +X; di sini diputar -90 deg sehingga depan = -Y (konsisten dengan aset lain).
Roda dipisah jadi submesh `_visual_wheel_*` dengan pivot di poros; socket `steer_*` = poros kemudi roda depan."""
import math
import bpy, bmesh
from mathutils import Vector, Matrix
import common as C
import dn_export as X

ROT = Matrix.Rotation(math.radians(-90), 4, "Z")      # +X -> -Y


def _rotate(ob):
    ob.data.transform(ROT)
    ob.location = (0, 0, 0)


def split_wheels(ob, wheel_mats, two_wheel=False, spoke_r=0.0):
    """Pisahkan roda per material (ban/velg). Return list (part, obj), dict sockets."""
    me = ob.data
    names = [m.name if m else "" for m in me.materials]
    tire = {i for i, n in enumerate(names) if n == wheel_mats[0]}
    # pusat & lebar tiap roda dari face BAN saja (velg/knalpot bisa berbagi material), per kuadran
    groups = {}
    for p in me.polygons:
        if p.material_index in tire:
            key = (p.center.y > 0, (p.center.x > 0) if not two_wheel else None)
            groups.setdefault(key, []).extend(me.vertices[v].co.copy() for v in p.vertices)
    extras, sockets = [], {}
    for key in sorted(groups, key=lambda k: (k[0], str(k[1]))):
        pts = groups[key]
        xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
        cen = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2))
        rad = (max(zs) - min(zs)) / 2 + 0.02
        x0, x1 = min(xs) - 0.03, max(xs) + 0.03
        front = not key[0]                       # depan = -Y
        side = "" if two_wheel else ("_l" if key[1] else "_r")   # depan -Y -> kiri kendaraan = +X
        part = "wheel_%s%s" % ("front" if front else "rear", side)

        def pred(c, cos, cen=cen, rad=rad, x0=x0, x1=x1):
            return all(x0 <= v.x <= x1 and ((v.y - cen.y) ** 2 + (v.z - cen.z) ** 2) ** 0.5 <= rad for v in cos)
        o = X.split_by(ob, pred, part)
        if o is None:
            continue
        X.set_pivot(o, cen)
        extras.append((part, o))
        if front:
            sockets["steer" + side] = tuple(round(v, 3) for v in cen)
    return extras, sockets


def _finish_vehicle(objs, coll, name, wheel_mats=("M_tire", "M_rim"), two_wheel=False, dims=None):
    ob = X.join(objs, name)
    _rotate(ob)
    col = C.make_collider(ob, name + "_collider", coll, dims=dims)   # sebelum roda dipisah -> mencakup roda
    extras, sockets = split_wheels(ob, wheel_mats, two_wheel)
    return ob, col, extras, sockets


# ------------------------------------------------------------------ motor
def motor(coll, body_hex, kit=None):
    import build_kendaraan as BK
    import build_level as BL
    M = BK.mats()
    m = BK.build_motor("motor", coll, M, body_hex)
    for o in list(coll.objects):
        if o.name.endswith("_collider"):
            bpy.data.objects.remove(o)
    objs = [m]
    if kit:
        LM = BL.mats()
        mb = C.MB("kit", tex_m=1.0)
        # rak belakang besi
        mb.box(-0.98, -0.2, 0.88, -0.5, 0.2, 0.91, LM["iron"], bottom=True)
        for x in (-0.95, -0.55):
            mb.box(x - 0.015, -0.18, 0.6, x + 0.015, -0.15, 0.88, LM["iron"])
            mb.box(x - 0.015, 0.15, 0.6, x + 0.015, 0.18, 0.88, LM["iron"])
        if kit == "toolbox":                                   # L1: toolbox merah + gulungan kabel diikat
            mb.box(-0.95, -0.2, 0.91, -0.55, 0.2, 1.1, C.material("M_toolbox_red", "#b8352b", 0.4, 0.3), bottom=True)
            mb.cyl(0.13, 0, 0.12, LM["cable"], seg=12, M=Matrix.Translation((-0.75, 0.0, 1.1)), r_top=0.13, top=True, smooth=True)
            mb.cyl(0.06, 0, 0.125, LM["dark"], seg=8, M=Matrix.Translation((-0.75, 0.0, 1.1)), top=True, smooth=False)
        else:                                                  # L2: boks besar berlogo
            mb.box(-1.12, -0.28, 0.91, -0.42, 0.28, 1.5, LM["white_p"], bottom=True)
            mb.box(-1.13, -0.29, 1.47, -0.41, 0.29, 1.52, LM["sign"], bottom=True)
            for sy in (-1, 1):
                Tm = Matrix.Translation((-0.77, sy * 0.285, 1.17)) @ Matrix.Rotation(-sy * math.pi / 2, 4, "X") @ Matrix.Rotation(math.pi if sy > 0 else 0, 4, "Z")
                mb.box(-0.32, -0.1, 0, 0.32, 0.1, 0.004, LM["sign"], Tm, sides="")
                BL.add_text(mb, "NUSANTARA NET", 0.075, LM["sign_text"], Tm @ Matrix.Translation((0, 0, 0.006)))
        k = mb.finish(coll)
        objs.append(k)
    ob, col, extras, sockets = _finish_vehicle(objs, coll, "motor", two_wheel=True, dims=None)
    sockets["seat"] = (0.0, 0.5, 0.85)
    sockets["rider_root"] = (0.0, 0.18, 0.0)      # root karakter untuk klip ride_motor
    sockets["rider_hands"] = (0.0, -0.55, 1.02)
    return dict(visual=ob, collider=col, extra=extras, sockets=sockets,
                meta={"wheels": "roda terpisah, pivot di poros; socket steer = poros kemudi depan", "seat_height_m": 0.85})


# ------------------------------------------------------------------ mobil
def car(coll, body_hex, old=False):
    import build_kendaraan as BK
    M = BK.mats(body_hex)
    if old:
        vis, col = BK.build_car_old("car", coll, M)
    else:
        vis, col = BK.build_car("car", coll, M)
    bpy.data.objects.remove(col)
    ob, col, extras, sockets = _finish_vehicle([vis], coll, "car")
    sockets["door_driver"] = (-1.0, -0.3, 0.0)      # setir kanan (Indonesia): kanan pengemudi = -X (depan -Y)
    return dict(visual=ob, collider=col, extra=extras, sockets=sockets,
                meta={"wheels": "4 roda terpisah, pivot di poros; socket steer_l/steer_r = poros kemudi depan",
                      "body_color": body_hex, "drive": "setir kanan, lalu lintas kiri"})


def van(coll):
    import build_level as BL
    M = BL.mats()
    BL.van_lv3(coll, M, (0, 0, 0))
    vis = next(o for o in coll.objects if o.name.endswith("_visual"))
    for o in list(coll.objects):
        if o.name.endswith("_collider"):
            bpy.data.objects.remove(o)
    ob, col, extras, sockets = _finish_vehicle([vis], coll, "van")
    sockets["door_driver"] = (-1.0, -1.6, 0.0)
    sockets["rear_door"] = (0.0, 2.8, 0.0)
    return dict(visual=ob, collider=col, extra=extras, sockets=sockets,
                meta={"upgrade_family": "FLEET", "tier": "L4 Van teknisi", "wheels": "4 roda terpisah, pivot di poros"})
