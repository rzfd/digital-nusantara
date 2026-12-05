"""Helper bersama untuk aset Digital Nusantara.

Semua geometri dan tekstur dibuat di sini dengan kode (tanpa aset unduhan / generator AI).
Dipakai oleh scripts/build_*.py. Bisa dijalankan tanpa MCP:
    blender --background --python scripts/build_rumah.py
"""
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Euler

# Salinan library dari folder desain Blender. Di repo, ROOT = folder scratch sementara
# (render/blend antara); output resmi ditulis oleh dn_export.py ke assets-src/3d/<kategori>/<nama>/.
ROOT = os.environ.get("DN_SCRATCH", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_scratch"))
RENDERS = os.path.join(ROOT, "renders")
BLEND = os.path.join(ROOT, "blend")

# Kalibrasi CAM_ISO (langkah 1): elevasi 31.5 deg, rotasi 45 deg, 8.797 px/m pada 1536x1024.
CAM_ELEV = 31.5
CAM_ROTZ = 45.0
CAM_ORTHO_MAP = 174.61


# ---------------------------------------------------------------- warna & material
def hex_lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def hex_srgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)


def material(name, color_hex="#cccccc", rough=0.8, metal=0.0, image=None, emission=None):
    """Material Principled BSDF saja (opsional: satu Image Texture ke Base Color)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in [n for n in nt.nodes if n.type == "TEX_IMAGE"]:
        nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    col = hex_lin(color_hex)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emission:
        b.inputs["Emission Color"].default_value = (*hex_lin(emission[0]), 1)
        b.inputs["Emission Strength"].default_value = emission[1]
    if image is not None:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image
        t.location = (b.location.x - 320, b.location.y)
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    m.diffuse_color = (*col, 1)
    return m


def _blur(a, r=1):
    out = a.copy()
    for ax in (0, 1):
        acc = np.zeros_like(out)
        for s in range(-r, r + 1):
            acc += np.roll(out, s, axis=ax)
        out = acc / (2 * r + 1)
    return out


def image_from_array(name, arr):
    """arr: HxWx3 sRGB float (0..1). Dibuat ukuran kelipatan 2 dan di-pack ke .blend."""
    h, w, _ = arr.shape
    img = bpy.data.images.get(name)
    if img and tuple(img.size) != (w, h):
        bpy.data.images.remove(img)
        img = None
    if img is None:
        img = bpy.data.images.new(name, w, h, alpha=False)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(arr, 0, 1)
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.update()
    img.pack()
    return img


def image_from_rgba(name, rgba):
    """rgba: HxWx4 float (sRGB, alpha lurus). Ukuran kelipatan 2, di-pack."""
    h, w, _ = rgba.shape
    img = bpy.data.images.get(name)
    if img and tuple(img.size) != (w, h):
        bpy.data.images.remove(img)
        img = None
    if img is None:
        img = bpy.data.images.new(name, w, h, alpha=True)
    img.alpha_mode = "STRAIGHT"
    img.pixels.foreach_set(np.clip(rgba[::-1], 0, 1).ravel())
    img.update()
    img.pack()
    return img


def tex_leaf_cluster(name, palette, size=512, n=420, seed=7, flower=None, flower_n=0, leaf_len=(26, 48)):
    """Rumpun daun beralpha: ratusan daun elips (warna dari palette, tulang daun lebih gelap),
    makin padat di tengah. flower=(hex, ...) menambah kuntum bunga bulat kecil."""
    rng = np.random.default_rng(seed)
    pal = [hex_srgb(h) for h in palette]
    img = np.zeros((size, size, 4), np.float32)
    c = size / 2
    for i in range(n):
        r = (rng.random() ** 0.6) * size * 0.43
        t = rng.uniform(0, 2 * math.pi)
        cx, cy = c + r * math.cos(t), c + r * math.sin(t)
        L = rng.uniform(*leaf_len); Wd = L * rng.uniform(0.32, 0.45)
        ang = rng.uniform(0, math.pi)
        R = int(L / 2 + 2)
        x0, x1 = int(max(0, cx - R)), int(min(size, cx + R))
        y0, y1 = int(max(0, cy - R)), int(min(size, cy + R))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        dx, dy = xx - cx, yy - cy
        u = dx * math.cos(ang) + dy * math.sin(ang)
        v = -dx * math.sin(ang) + dy * math.cos(ang)
        # bentuk daun runcing di ujung
        half = (Wd / 2) * np.sqrt(np.clip(1 - (2 * u / L) ** 2, 0, 1)) * (1 - 0.35 * (u / L + 0.5))
        inside = np.abs(v) < half
        if not inside.any():
            continue
        col = pal[rng.integers(len(pal))] * rng.uniform(0.85, 1.12)
        shade = 0.82 + 0.25 * (1 - np.abs(v) / (half + 1e-3))   # tengah daun sedikit terang
        shade = np.where(np.abs(v) < 0.9, 0.72, shade)          # tulang daun
        rgb = col[None, None, :] * shade[..., None]
        sub = img[y0:y1, x0:x1]
        sub[inside, :3] = rgb[inside]
        sub[inside, 3] = 1.0
    for i in range(flower_n):
        r = (rng.random() ** 0.5) * size * 0.42
        t = rng.uniform(0, 2 * math.pi)
        cx, cy = c + r * math.cos(t), c + r * math.sin(t)
        rad = rng.uniform(4, 8)
        R = int(rad + 1)
        x0, x1 = int(max(0, cx - R)), int(min(size, cx + R))
        y0, y1 = int(max(0, cy - R)), int(min(size, cy + R))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        inside = d < rad
        col = hex_srgb(flower[rng.integers(len(flower))]) * rng.uniform(0.9, 1.1)
        sub = img[y0:y1, x0:x1]
        sub[inside, :3] = col * (1.05 - 0.25 * (d[inside, None] / rad))
        sub[inside, 3] = 1.0
    return image_from_rgba(name, img)


def material_alpha(name, image, rough=0.75, tint="#ffffff"):
    """Principled BSDF dengan Base Color + Alpha dari satu Image Texture (untuk leaf card)."""
    m = material(name, tint, rough, image=image)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    return m


def tex_roof_tiles(name, base_hex, size=512, rows=8, cols=8, seed=1, var=0.10):
    """Genteng: baris bertumpuk, tiap genteng gradasi + variasi warna. 1 tile tekstur = 2 m."""
    rng = np.random.default_rng(seed)
    base = hex_srgb(base_hex)
    a = np.zeros((size, size, 3), np.float32)
    rh, cw = size // rows, size // cols
    yy = np.arange(rh)[:, None] / rh
    for r in range(rows):
        off = (cw // 2) * (r % 2)
        for c in range(cols + 1):
            tint = base * (1 + rng.uniform(-var, var)) + rng.uniform(-0.03, 0.03)
            # terang di atas, gelap di bibir bawah genteng (bayangan tumpukan)
            shade = 1.08 - 0.30 * yy ** 1.6
            x0 = c * cw - off
            xs = np.arange(x0, x0 + cw) % size
            xx = (np.arange(cw)[None, :] / cw)
            curve = 0.93 + 0.10 * np.sin(xx * math.pi)  # lengkung genteng
            tile = tint[None, None, :] * (shade * curve)[..., None]
            tile[:, :2] *= 0.75  # sambungan vertikal
            a[r * rh:(r + 1) * rh][:, xs] = tile
        a[(r + 1) * rh - 3:(r + 1) * rh] *= 0.55  # garis bayangan baris
    a += rng.normal(0, 0.012, a.shape)
    return image_from_array(name, _blur(a, 1))


def tex_noise(name, base_hex, size=512, amount=0.04, seed=2, blur=2, streaks=0.0):
    rng = np.random.default_rng(seed)
    base = hex_srgb(base_hex)
    n = _blur(rng.normal(0, 1, (size, size)).astype(np.float32), blur)
    n = n / (np.abs(n).max() + 1e-6)
    a = base[None, None, :] * (1 + amount * n[..., None])
    if streaks:
        s = _blur(rng.normal(0, 1, (1, size)).astype(np.float32).repeat(size, 0), 3)
        a *= (1 - streaks * np.clip(s[..., None], 0, 1))
    return image_from_array(name, a)


# ---------------------------------------------------------------- mesh builder
class MB:
    """Kumpulkan potongan geometri ke satu bmesh; UV dibuat otomatis (box / kemiringan atap)."""

    def __init__(self, name, tex_m=2.0):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []
        self.tex_m = tex_m  # 1 ulangan tekstur = tex_m meter
        self.group = None   # indeks vertex group (untuk skinning karakter)
        self.groups = []
        self.uvl = self.bm.loops.layers.uv.new("UVMap")
        self.fix = self.bm.faces.layers.int.new("fixuv")

    def face_uv(self, coords, uvs, m, M=None):
        """Face dengan UV eksplisit (tidak ditimpa UV otomatis), mis. leaf card 0..1."""
        f = self.face(coords, m, M)
        f[self.fix] = 1
        for l, uv in zip(f.loops, uvs):
            l[self.uvl].uv = uv
        return f

    def set_group(self, name):
        if name not in self.groups:
            self.groups.append(name)
        self.group = self.groups.index(name)
        self.dl = self.bm.verts.layers.deform.verify()  # dibuat sebelum vertex baru

    def _w(self, v):
        if self.group is not None:
            v[self.dl][self.group] = 1.0

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def face(self, coords, m, M=None):
        vs = [self.bm.verts.new((M @ Vector(c)) if M else c) for c in coords]
        for v in vs:
            self._w(v)
        f = self.bm.faces.new(vs)
        f.material_index = self.mi(m)
        f.smooth = False
        return f

    def box(self, x0, y0, z0, x1, y1, z1, m, M=None, bottom=False, sides="-y+x+y-x", top=True):
        P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F = {"-y": (0, 1, 5, 4), "+x": (1, 2, 6, 5), "+y": (2, 3, 7, 6), "-x": (3, 0, 4, 7)}
        if bottom:
            self.face([P[i] for i in (0, 3, 2, 1)], m, M)
        if top:
            self.face([P[i] for i in (4, 5, 6, 7)], m, M)
        for k, idx in F.items():
            if k in sides:
                self.face([P[i] for i in idx], m, M)

    def prism(self, poly, z0, z1, m, M=None, top=True, bottom=False, mtop=None, smooth=False):
        """poly: list (x,y) CCW dilihat dari atas."""
        n = len(poly)
        for i in range(n):
            (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
            f = self.face([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], m, M)
            f.smooth = smooth
        if top:
            self.face([(x, y, z1) for x, y in poly], mtop or m, M)
        if bottom:
            self.face([(x, y, z0) for x, y in reversed(poly)], m, M)

    def cyl(self, r, z0, z1, m, seg=12, M=None, r_top=None, top=True, bottom=False, smooth=True, mtop=None):
        rt = r if r_top is None else r_top
        n = seg
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            f = self.face([(r * c0, r * s0, z0), (r * c1, r * s1, z0), (rt * c1, rt * s1, z1), (rt * c0, rt * s0, z1)], m, M)
            f.smooth = smooth
        if top and rt > 0:
            self.face([(rt * math.cos(2 * math.pi * i / n), rt * math.sin(2 * math.pi * i / n), z1) for i in range(n)], mtop or m, M)
        if bottom:
            self.face([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z0) for i in reversed(range(n))], m, M)

    def blob(self, center, radius, m, subdiv=2, jitter=0.18, squash=1.0, seed=0, M=None):
        """Gumpalan daun organik: icosphere dengan vertex digeser acak."""
        rng = random.Random(seed)
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=1.0)
        cache = {}
        for v in tmp.verts:
            k = tuple(round(c, 4) for c in v.co)
            if k not in cache:
                cache[k] = 1 + rng.uniform(-jitter, jitter)
            d = v.co * cache[k]
            v.co = Vector((d.x * radius, d.y * radius, d.z * radius * squash)) + Vector(center)
        vmap = {}
        for v in tmp.verts:
            vmap[v] = self.bm.verts.new((M @ v.co) if M else v.co)
            self._w(vmap[v])
        for f in tmp.faces:
            nf = self.bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = self.mi(m)
            nf.smooth = True
        tmp.free()

    def add_mesh(self, me, m, M=None):
        """Salin geometri dari mesh lain (mis. teks yang sudah dikonversi) dengan satu material."""
        tmp = bmesh.new()
        tmp.from_mesh(me)
        vmap = {}
        for v in tmp.verts:
            vmap[v] = self.bm.verts.new((M @ v.co) if M else v.co)
            self._w(vmap[v])
        for f in tmp.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
                nf.material_index = self.mi(m)
            except ValueError:
                pass
        tmp.free()

    def face_dir(self, coords, m, want, smooth=False):
        """Face dengan normal searah `want` (urutan vertex dibalik bila perlu)."""
        a, b, c = Vector(coords[0]), Vector(coords[1]), Vector(coords[2])
        n = (b - a).cross(c - a)
        if n.dot(Vector(want)) < 0:
            coords = list(reversed(coords))
        f = self.face(coords, m)
        f.smooth = smooth
        return f

    def finish(self, coll, location=(0, 0, 0), bevel=0.0, bevel_angle=0.6, sharp_angle=None):
        bm = self.bm
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        if sharp_angle is not None:
            for e in bm.edges:
                if len(e.link_faces) == 2:
                    f1, f2 = e.link_faces
                    if f1.material_index != f2.material_index or e.calc_face_angle(0) > sharp_angle:
                        e.smooth = False
        if bevel > 0:
            edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > bevel_angle]
            if edges:
                bmesh.ops.bevel(bm, geom=edges, offset=bevel, offset_type="OFFSET", segments=1,
                                profile=0.5, affect="EDGES", clamp_overlap=True)
            bm.normal_update()
        uv = bm.loops.layers.uv.verify()
        fix = bm.faces.layers.int.get("fixuv")
        s = 1.0 / self.tex_m
        for f in bm.faces:
            if fix is not None and f[fix]:
                continue
            n = f.normal
            nz = abs(n.z)
            if 0.15 < nz < 0.985:  # bidang miring (atap): baris tekstur sejajar lis
                nh = Vector((n.x, n.y, 0)).normalized()
                eave = Vector((-nh.y, nh.x, 0))
                for l in f.loops:
                    p = l.vert.co
                    l[uv].uv = (p.dot(eave) * s, (-p.dot(nh) / max(nz, 0.2)) * s)
            else:
                ax = max(range(3), key=lambda i: abs(n[i]))
                for l in f.loops:
                    p = l.vert.co
                    if ax == 2:
                        l[uv].uv = (p.x * s, p.y * s)
                    elif ax == 0:
                        l[uv].uv = (p.y * s, p.z * s)
                    else:
                        l[uv].uv = (p.x * s, p.z * s)
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        for g in self.groups:
            ob.vertex_groups.new(name=g)
        ob.location = location
        return ob


def text_mesh(text, size=1.0, extrude=0.02, name="tmp_text"):
    """Teks -> mesh (font bawaan Blender). Objek font sementara dibuat lalu dibuang."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = text
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.fill_mode = "BOTH"
    cu.resolution_u = 2
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cu)
    return me


# ---------------------------------------------------------------- objek & koleksi
def get_collection(name, scene):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
    if c.name not in scene.collection.children:
        scene.collection.children.link(c)
    return c


def clear_collection(c):
    """Hapus objek hasil script sebelumnya di koleksi ini (hanya untuk rebuild script)."""
    for o in list(c.objects):
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if data is not None and getattr(data, "users", 1) == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Armature):
                bpy.data.armatures.remove(data)


def get_scene(name):
    sc = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    return sc


def soft_normals(ob, mat_names, center, zscale=1.3):
    """Normal lembut untuk kanopi: loop pada face bermaterial `mat_names` diarahkan keluar dari
    `center` (lokal). Face lain dibiarkan (custom normal 0 = bawaan)."""
    me = ob.data
    idx = {i for i, m in enumerate(me.materials) if m and m.name in mat_names}
    c = Vector(center)
    out = []
    for p in me.polygons:
        use = p.material_index in idx
        for li in p.loop_indices:
            if use:
                co = me.vertices[me.loops[li].vertex_index].co
                d = co - c
                d.z *= zscale
                out.append(d.normalized())
            else:
                out.append(Vector((0, 0, 0)))
    for p in me.polygons:
        if p.material_index in idx:
            p.use_smooth = True
    me.normals_split_custom_set(out)


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def set_origin_bottom_center(ob):
    me = ob.data
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    off = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
    me.transform(Matrix.Translation(-off))
    ob.location += off
    return ob


def apply_transforms(ob):
    me = ob.data
    M = Matrix.LocRotScale(None, ob.rotation_euler, ob.scale)
    me.transform(M)
    ob.rotation_euler = (0, 0, 0)
    ob.scale = (1, 1, 1)


def make_collider(visual, name, coll, dims=None, pad=0.0):
    """Collider = box sederhana dari bounding box visual (atau dims), pivot tengah bawah."""
    vs = [v.co for v in visual.data.vertices]
    if dims is None:
        x0, x1 = min(v.x for v in vs) - pad, max(v.x for v in vs) + pad
        y0, y1 = min(v.y for v in vs) - pad, max(v.y for v in vs) + pad
        z1 = max(v.z for v in vs)
    else:
        x0, x1, y0, y1, z1 = -dims[0] / 2, dims[0] / 2, -dims[1] / 2, dims[1] / 2, dims[2]
    mb = MB(name)
    m = bpy.data.materials.get("M_collider") or material("M_collider", "#ff00ff")
    mb.box(x0, y0, 0, x1, y1, z1, m, bottom=True)
    c = mb.finish(coll)
    c.parent = visual
    c.display_type = "WIRE"
    c.hide_render = True
    c["collider"] = True
    return c


# ---------------------------------------------------------------- rig render
def world_sore():
    w = bpy.data.worlds.get("W_sore") or bpy.data.worlds.new("W_sore")
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (*hex_lin("#b9c4d6"), 1)
    bg.inputs["Strength"].default_value = 0.9
    return w


def render_rig(sc):
    """Kamera RIG_CAM (sudut sama dengan CAM_ISO), matahari sore dari kiri-atas layar,
    dan shadow catcher, di koleksi RENDER_RIG. CAM_ISO sendiri ikut di-link ke scene."""
    rig = get_collection("RENDER_RIG_" + sc.name, sc)
    camd = bpy.data.cameras.get("RIG_CAM_" + sc.name) or bpy.data.cameras.new("RIG_CAM_" + sc.name)
    camd.type = "ORTHO"; camd.clip_start = 0.1; camd.clip_end = 2000
    cam = bpy.data.objects.get("RIG_CAM_" + sc.name) or bpy.data.objects.new("RIG_CAM_" + sc.name, camd)
    if cam.name not in rig.objects:
        rig.objects.link(cam)
    cam.rotation_euler = Euler((math.radians(90 - CAM_ELEV), 0, math.radians(CAM_ROTZ)))
    sund = bpy.data.lights.get("RIG_SUN") or bpy.data.lights.new("RIG_SUN", "SUN")
    sund.energy = 4.2
    sund.color = hex_lin("#ffe2bd")
    sund.angle = math.radians(6)
    sun = bpy.data.objects.get("RIG_SUN_" + sc.name) or bpy.data.objects.new("RIG_SUN_" + sc.name, sund)
    if sun.name not in rig.objects:
        rig.objects.link(sun)
    # cahaya datang dari -X (kiri-atas layar CAM_ISO), agak dari depan, elevasi ~42 deg
    d = Vector((1.0, 0.35, -0.95)).normalized()
    sun.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if "RIG_GROUND_" + sc.name not in bpy.data.objects:
        mb = MB("RIG_GROUND_" + sc.name)
        mb.face([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], material("M_ground", "#808080"))
        g = mb.finish(rig)
        g.is_shadow_catcher = True
    cam_iso = bpy.data.objects.get("CAM_ISO")
    if cam_iso and cam_iso.name not in rig.objects:
        rig.objects.link(cam_iso)
    sc.world = world_sore()
    sc.camera = cam
    r = sc.render
    try:
        r.engine = "CYCLES"
    except TypeError:
        pass
    try:
        sc.cycles.samples = 48
        sc.cycles.use_denoising = True
    except Exception:
        pass
    r.film_transparent = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    return cam


def world_matrix(o):
    """Matriks dunia dari matrix_basis (tidak bergantung update depsgraph)."""
    m = o.matrix_basis.copy()
    p = o.parent
    while p is not None:
        m = p.matrix_basis @ m
        p = p.parent
    return m


def fit_camera(cam, objs, margin=1.10):
    R = cam.rotation_euler.to_matrix()
    right, up, fwd = R.col[0], R.col[1], R.col[2]
    pts = []
    for o in objs:
        if o.type == "MESH":
            mw = world_matrix(o)
            pts += [mw @ v.co for v in o.data.vertices]
        else:
            pts += [world_matrix(o) @ Vector(c) for c in o.bound_box]
    xs = [p.dot(right) for p in pts]; ys = [p.dot(up) for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    cam.data.ortho_scale = max(w, h) * margin
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    cam.location = right * cx + up * cy + fwd * 300


def render_objects(sc, cam, show, path, size=512, frame=None):
    """Render transparan hanya objek `show` (objek mesh lain di scene disembunyikan sementara)."""
    hidden = []
    show_set = set(show)
    for o in sc.objects:
        if o.type in {"MESH", "ARMATURE", "CURVE", "FONT"} and not o.name.startswith("RIG_GROUND"):
            vis = (o in show_set) or (o.parent in show_set) or (o.parent and o.parent.parent in show_set)
            if o.get("collider"):
                vis = False
            if o.hide_render != (not vis):
                hidden.append((o, o.hide_render))
                o.hide_render = not vis
    fit_camera(cam, [o for o in show if o.type == "MESH"] + [c for o in show for c in o.children_recursive if c.type == "MESH" and not c.get("collider")])
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    if frame is not None:
        sc.frame_set(frame)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=sc.name)
    for o, v in hidden:
        o.hide_render = v
    return path


def save_group(sc, filename, extra=()):
    """Tulis scene ini (dan semua datanya) ke blend\\<filename> tanpa menyentuh scene lain.
    extra: datablock tambahan yang tidak direferensikan scene (mis. action yang tidak aktif)."""
    path = os.path.join(BLEND, filename)
    for img in bpy.data.images:
        if img.users and img.source == "GENERATED" and not img.packed_file:
            img.pack()
    bpy.data.libraries.write(path, {sc, *extra}, path_remap="NONE", fake_user=False, compress=True)
    return path
