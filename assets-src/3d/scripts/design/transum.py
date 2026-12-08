"""Aset transportasi umum & infrastruktur kota (dibuat prosedural di sini, tanpa aset luar).
Jalankan:  D:\\Blender\\blender.exe -b --python scripts\\transum.py -- [preview.png]
Hasil: blend\\transum.blend, satu koleksi per aset (<aset>_visual + <aset>_collider), pivot tengah-bawah, depan menghadap -Y.
- halte_a            halte bus 5 x 2 m (atap biru-abu, kaca belakang, bangku)
- rel_a              rel KA modular 8 m sepanjang X (balas, bantalan, 2 rel)
- perlintasan_a      perlintasan sebidang 8 m (rel + pelat beton jalan arah Y 6 m + 2 palang merah-putih)
- krl_a              satu kereta KRL 20 m (rangkaian = beberapa instance berjarak 20.4 m)
- peron_a            modul peron 20 m x 4.1 m + kanopi (sejajar rel, sisi -Y menghadap rel)
- stasiun_gedung_a   gedung stasiun 28 x 12 m, atap pelana merah bata, papan nama STASIUN NUSA (fiktif)
- terminal_bay_a     jalur terminal 24 m: pulau peron + kanopi
- terminal_kantor_a  loket/kantor terminal 14 x 5 m
- flyover_deck_a     dek flyover 8 m (aspal 2 lajur + marka + parapet + gelagar). PIVOT = tengah permukaan jalan
                     (dek dipasang miring utk ramp; tinggi permukaan jalan = z instance)
- flyover_pilar_a    pilar + balok kepala, puncak di z = 6.6 m (dipasang z = tinggi_gelagar - 6.6)"""
import sys, os, math
import bpy
from mathutils import Vector

REPO = r"D:\Blender-DigitalNusantara\_repo_p0\assets-src\3d"
sys.path[:0] = [os.path.join(REPO, "scripts"), os.path.join(REPO, "scripts", "lib")]
import common as C
import texreal as TR
import dn_kits as K

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = argv[0] if argv else r"D:\Blender-DigitalNusantara\renders\transum_sheet.png"
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc = bpy.context.scene
KM = K.mats()

M = {
    "conc": TR.pbr("M_ts_concrete", TR.concrete("#bdb7ab", seed=91, stain=0.08, speck=0.05), normal=0.3, relief=3),
    "conc_dark": TR.pbr("M_ts_concrete_dark", TR.concrete("#9d978c", seed=92, stain=0.12, speck=0.06), normal=0.3, relief=3),
    "ballast": TR.pbr("M_ts_ballast", TR.concrete("#8a8378", seed=93, stain=0.12, speck=0.35), normal=0.7, relief=7),
    "sleeper": C.material("M_ts_sleeper", "#a29c92", 0.9),
    "rail": C.material("M_ts_rail", "#6e6a66", 0.35, 0.85),
    "red": C.material("M_ts_red", "#b8433a", 0.6),
    "white": C.material("M_ts_white", "#eeeae2", 0.6),
    "bar": C.material("M_ts_barrier", "#d9d4c8", 0.8),
    "roof_blue": C.material("M_ts_roof_blue", "#3b6b86", 0.5),
    "roof_metal": TR.pbr("M_ts_roof_metal", TR.concrete("#7c8a8e", seed=95, stain=0.05, speck=0.02), normal=0.2, relief=2),
    "glass": C.material("M_ts_glass", "#9fb6bf", 0.08, 0.1),
    "steel": C.material("M_ts_steel", "#8d9296", 0.4, 0.7),
    "wall": TR.pbr("M_ts_wall", TR.plaster("#efe6d2", seed=96), normal=0.1, relief=2),
    "tile_red": TR.pbr("M_ts_roof_tile", TR.roof_tiles("#b4553b", seed=97, rows=10, cols=10), normal=0.4, relief=5),
    "yellow": C.material("M_ts_yellowline", "#e2c35a", 0.6),
    "sign": C.material("M_ts_sign", "#2d4a6b", 0.5),
    "sign_txt": C.material("M_ts_sign_text", "#f2efe6", 0.5, emission=("#f2efe6", 0.4)),
    "train": C.material("M_ts_train", "#eef0ef", 0.3),
    "twin": C.material("M_ts_train_window", "#26333f", 0.12, 0.2),
    "tstripe": C.material("M_ts_train_stripe", "#c3463b", 0.45),
    "troof": C.material("M_ts_train_roof", "#9fa5a8", 0.6, 0.3),
    "bogie": C.material("M_ts_bogie", "#3b3b3b", 0.7, 0.4),
    "wood": C.material("M_ts_bench", "#8a6a48", 0.7),
}
ASSETS = []


def new_asset(key):
    col = bpy.data.collections.new(key)
    sc.collection.children.link(col)
    return col, C.MB(key + "_visual", tex_m=4.0)


def done(key, col, mb, dims=None):
    ob = mb.finish(col)
    ob.name = key + "_visual"
    cl = C.make_collider(ob, key + "_collider", col, dims=dims) if dims else C.make_collider(ob, key + "_collider", col)
    cl.hide_render = True
    cl.hide_viewport = True
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    ASSETS.append((key, col, tris))
    return ob


# ---------------------------------------------------------------- halte
col, mb = new_asset("halte_a")
for x in (-2.3, 2.3):
    for y in (-0.85, 0.85):
        mb.box(x - 0.07, y - 0.07, 0, x + 0.07, y + 0.07, 2.6, M["steel"])
mb.box(-2.6, -1.3, 2.6, 2.6, 1.3, 2.62, M["steel"], sides="-y+x+y-x")
mb.box(-2.65, -1.35, 2.62, 2.65, 1.35, 2.78, M["roof_blue"], bottom=True)
mb.box(-2.4, 0.86, 0.35, 2.4, 0.92, 2.2, M["glass"])
mb.box(-2.4, -0.25, 0.42, 1.2, 0.35, 0.5, M["wood"], bottom=True)
for x in (-2.0, 0.8):
    mb.box(x - 0.05, 0.0, 0, x + 0.05, 0.1, 0.42, M["steel"])
mb.box(1.6, 0.6, 0, 1.75, 0.75, 2.2, M["steel"])                                     # tiang papan rute
mb.box(1.45, 0.55, 1.6, 1.9, 0.6, 2.2, M["sign"])
mb.box(1.5, 0.54, 1.95, 1.85, 0.55, 2.1, M["sign_txt"], sides="-y", top=False)
mb.box(-2.5, -1.0, 0, 2.5, 1.0, 0.12, M["conc"], bottom=False)                        # lantai
done("halte_a", col, mb)

# ---------------------------------------------------------------- rel modular
def track(mb, x0, x1, y=0.0):
    mb.box(x0, y - 2.4, 0, x1, y + 2.4, 0.35, M["ballast"], sides="-y+y")
    mb.face([(x0, y - 2.4, 0.35), (x0, y - 2.9, 0.0), (x1, y - 2.9, 0.0), (x1, y - 2.4, 0.35)][::-1], M["ballast"])
    mb.face([(x0, y + 2.4, 0.35), (x0, y + 2.9, 0.0), (x1, y + 2.9, 0.0), (x1, y + 2.4, 0.35)], M["ballast"])
    x = x0 + 0.3
    while x < x1:
        mb.box(x, y - 1.3, 0.35, x + 0.26, y + 1.3, 0.47, M["sleeper"], sides="-x+x")
        x += 0.8
    for yo in (-0.72, 0.72):
        mb.box(x0, y + yo - 0.035, 0.47, x1, y + yo + 0.035, 0.62, M["rail"], sides="-y+y")


col, mb = new_asset("rel_a")
track(mb, -4.0, 4.0)
done("rel_a", col, mb)

# ---------------------------------------------------------------- perlintasan sebidang
col, mb = new_asset("perlintasan_a")
track(mb, -4.0, 4.0)
mb.box(-3.0, -2.9, 0.0, 3.0, 2.9, 0.64, M["conc_dark"], sides="-y+y")
for sy in (-1, 1):
    px, py = 4.0 * sy, -sy * 4.6
    mb.box(px - 0.14, py - 0.14, 0, px + 0.14, py + 0.14, 1.35, M["white"])
    mb.box(px - 0.3, py - 0.3, 0, px + 0.3, py + 0.3, 0.25, M["conc"])
    mb.box(px - 0.25, py - 0.12, 1.35, px + 0.25, py + 0.12, 1.7, M["sign"])            # kotak lampu
    for k in range(6):
        a = px - sy * (0.3 + k * 0.9)
        mb.box(min(a, a - sy * 0.9), py - 0.06, 1.12, max(a, a - sy * 0.9), py + 0.06, 1.24, M["red"] if k % 2 == 0 else M["white"])
    mb.box(px - 0.5 * sy - 0.4, py - 0.03, 1.8, px - 0.5 * sy + 0.4, py + 0.03, 2.2, M["white"])  # rambu silang (disederhanakan)
done("perlintasan_a", col, mb)

# ---------------------------------------------------------------- KRL (1 kereta)
col, mb = new_asset("krl_a")
L = 20.0
a, b = -L / 2, L / 2
mb.box(a + 1.2, -1.3, 0.55, b - 1.2, 1.3, 1.0, M["bogie"], sides="-y+y")
for xb in (a + 3.0, b - 3.0):                                                         # bogie + roda
    mb.box(xb - 1.3, -1.25, 0.5, xb + 1.3, 1.25, 0.9, M["bogie"])
    for xw in (xb - 0.9, xb + 0.9):
        for sy in (-1, 1):
            mb.box(xw - 0.45, sy * 0.78 - 0.06, 0.05, xw + 0.45, sy * 0.78 + 0.06, 0.95, M["rail"])
mb.box(a, -1.45, 1.0, b, 1.45, 1.6, M["tstripe"], bottom=True)
mb.box(a, -1.45, 1.6, b, 1.45, 2.35, M["train"])
mb.box(a, -1.46, 2.35, b, 1.46, 3.2, M["twin"])
mb.box(a, -1.45, 3.2, b, 1.45, 3.8, M["train"])
mb.box(a + 0.3, -1.3, 3.8, b - 0.3, 1.3, 4.05, M["troof"])
for dx in (3.2, 10.0, 16.8):
    for sy in (-1, 1):
        mb.box(a + dx - 0.65, sy * 1.47 - 0.01, 1.05, a + dx + 0.65, sy * 1.47 + 0.01, 3.15, M["twin"], sides="-y+y", top=False)
for xa_ in (a + 5.5, b - 8.0):
    mb.box(xa_, -0.45, 4.05, xa_ + 2.5, 0.45, 4.25, M["troof"])                        # AC atap
mb.box(a + 7.5, -0.15, 4.05, a + 8.0, 0.15, 4.7, M["rail"])                            # pantograf (disederhanakan)
mb.box(a + 6.2, -0.8, 4.7, a + 9.3, 0.8, 4.78, M["rail"])
done("krl_a", col, mb)

# ---------------------------------------------------------------- peron
col, mb = new_asset("peron_a")
W = 4.1
mb.box(-10, -W / 2, 0, 10, W / 2, 1.0, M["conc"])
mb.box(-10, -W / 2, 1.0, 10, -W / 2 + 0.3, 1.005, M["yellow"], sides="", top=True)
for x in (-6, 0, 6):
    mb.box(x - 0.12, -0.12, 1.0, x + 0.12, 0.12, 4.4, M["steel"])
    mb.box(x - 0.12, -W / 2 - 0.2, 4.15, x + 0.12, W / 2 + 0.2, 4.4, M["steel"], sides="-x+x")
mb.box(-10, -W / 2 - 0.3, 4.4, 10, W / 2 + 0.3, 4.65, M["roof_metal"], bottom=True)
mb.box(-3.0, 0.4, 1.0, -0.6, 0.85, 1.45, M["wood"])
mb.box(2.0, 0.4, 1.0, 4.4, 0.85, 1.45, M["wood"])
done("peron_a", col, mb)

# ---------------------------------------------------------------- gedung stasiun
col, mb = new_asset("stasiun_gedung_a")
mb.box(-14, -6, 0, 14, 6, 0.4, M["conc"])
mb.box(-13, -5, 0.4, 13, 5, 5.2, M["wall"])
for x in range(-11, 12, 4):                                                            # jendela & pintu depan
    mb.box(x - 0.9, -5.02, 1.2 if abs(x) > 2 else 0.4, x + 0.9, -5.0, 3.6, M["glass"], sides="-y", top=False)
mb.box(-13.6, -5.6, 5.2, 13.6, 5.6, 5.5, M["wall"])
roof = [(-14.2, -6.2, 5.5), (14.2, -6.2, 5.5), (14.2, 0, 8.2), (-14.2, 0, 8.2)]
mb.face(roof, M["tile_red"])
mb.face([(-14.2, 6.2, 5.5), (-14.2, 0, 8.2), (14.2, 0, 8.2), (14.2, 6.2, 5.5)], M["tile_red"])
mb.face([(-14.2, -6.2, 5.5), (-14.2, 0, 8.2), (-14.2, 6.2, 5.5)], M["wall"])
mb.face([(14.2, 6.2, 5.5), (14.2, 0, 8.2), (14.2, -6.2, 5.5)], M["wall"])
mb.box(-6.5, -5.9, 4.2, 6.5, -5.6, 5.2, M["sign"])                                     # papan nama (fiktif)
for k, x in enumerate(range(-5, 6, 1)):
    mb.box(x - 0.32, -5.92, 4.45, x + 0.18, -5.9, 4.95, M["sign_txt"], sides="-y", top=False)
mb.box(-15, -9.5, 0, 15, -6, 0.15, M["conc"])                                          # pelataran
mb.box(-4, -9.5, 3.4, 4, -5.0, 3.6, M["roof_metal"], bottom=True)                       # kanopi pintu masuk
for x in (-3.6, 3.6):
    mb.box(x - 0.12, -9.3, 0.15, x + 0.12, -9.06, 3.4, M["steel"])
done("stasiun_gedung_a", col, mb)

# ---------------------------------------------------------------- terminal
col, mb = new_asset("terminal_bay_a")
mb.box(-12, -0.7, 0, 12, 0.7, 0.25, M["bar"])
for x in range(-10, 11, 5):
    mb.box(x - 0.12, -0.12, 0.25, x + 0.12, 0.12, 3.6, M["steel"])
mb.box(-12.5, -2.3, 3.6, 12.5, 2.3, 3.85, M["roof_metal"], bottom=True)
mb.box(-11.5, -2.36, 3.0, -7.5, -2.3, 3.55, M["sign"], sides="-y", top=False)
for x in (-6, 0, 6):
    mb.box(x - 1.0, 0.1, 0.25, x + 1.0, 0.5, 0.7, M["wood"])
done("terminal_bay_a", col, mb)

col, mb = new_asset("terminal_kantor_a")
mb.box(-7, -2.5, 0, 7, 2.5, 3.2, M["wall"])
for x in (-5, -1.5, 2, 5):
    mb.box(x - 1.1, -2.52, 1.0, x + 1.1, -2.5, 2.4, M["glass"], sides="-y", top=False)
mb.box(-7.6, -3.6, 3.2, 7.6, 3.1, 3.5, M["red"], bottom=True)
mb.box(-4, -3.65, 2.6, 4, -3.55, 3.2, M["sign"], sides="-y", top=False)
done("terminal_kantor_a", col, mb)

# ---------------------------------------------------------------- flyover
col, mb = new_asset("flyover_deck_a")
h = 4.0
mb.box(-h, -3.5, -0.03, h, 3.5, 0.0, KM["asphalt"], bottom=False, sides="")
for x in (-3.0, 1.0):
    mb.box(x, -0.07, 0.0, x + 2.0, 0.07, 0.004, KM["mark"], sides="")
for sy in (-1, 1):
    mb.box(-h, sy * 3.5 - 0.06, 0.0, h, sy * 3.5 + 0.06, 0.004, KM["mark"], sides="")
    y0, y1 = sorted((sy * 3.5, sy * 4.5))
    mb.box(-h, y0, -0.03, h, y1, 0.25, M["conc"], sides="")                          # bahu/kerb
    yb0, yb1 = sorted((sy * 4.15, sy * 4.5))
    mb.box(-h, yb0, 0.25, h, yb1, 1.1, M["bar"], sides="-y+y")                        # parapet
mb.box(-h, -4.5, -1.3, h, 4.5, -0.03, M["conc"], bottom=True, sides="-y+y", top=False)  # gelagar
mb.box(-h, -3.2, -1.7, h, 3.2, -1.3, M["conc_dark"], bottom=True, sides="-y+y", top=False)
done("flyover_deck_a", col, mb, dims=None)

col, mb = new_asset("flyover_pilar_a")
mb.box(-1.6, -1.6, 0, 1.6, 1.6, 0.3, M["conc_dark"])
mb.box(-0.9, -0.75, 0.3, 0.9, 0.75, 5.6, M["conc"])
mb.box(-0.45, -4.3, 5.6, 0.45, 4.3, 6.6, M["conc"], bottom=True)
mb.box(-0.8, -3.6, 5.3, 0.8, 3.6, 5.6, M["conc"], bottom=True, top=False)
done("flyover_pilar_a", col, mb)

# ---------------------------------------------------------------- preview
cam = C.render_rig(sc)
sc.render.film_transparent = True
Rm = cam.rotation_euler.to_matrix()
right, up, fwd = Rm.col[0], Rm.col[1], Rm.col[2]
layout = {"halte_a": (-40, 22), "rel_a": (-20, 22), "perlintasan_a": (-6, 22), "krl_a": (20, 22), "peron_a": (52, 22),
          "stasiun_gedung_a": (-34, -4), "terminal_bay_a": (2, -4), "terminal_kantor_a": (30, -4),
          "flyover_deck_a": (52, -4), "flyover_pilar_a": (52, -4)}
for key, c, tris in ASSETS:
    for o in c.objects:
        x, y = layout[key]
        o.location = (x, y, 6.6 + 1.7 if key == "flyover_deck_a" else 0)
cam.data.ortho_scale = 118
cam.location = Vector((8, 8, 4)) + fwd * 300
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.cycles.samples = 64
sc.render.filepath = PREVIEW
bpy.ops.render.render(write_still=True)
for key, c, tris in ASSETS:
    for o in c.objects:
        o.location = (0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=r"D:\Blender-DigitalNusantara\blend\transum.blend", compress=True)
print("TRANSUM_OK", [(k, t) for k, c, t in ASSETS])
