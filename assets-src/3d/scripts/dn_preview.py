"""Preview standar dari sudut CAM_ISO (elevasi 31.5 deg, rotasi 45 deg; kalibrasi ke reference kampung.webp)
dan gambar perbandingan skala-sama dengan potongan artwork referensi."""
import os, math
import bpy
import numpy as np
import common as C

PX_PER_M = 8.797     # skala kampung.webp (1536x1024) hasil kalibrasi CAM_ISO


def _scene():
    sc = bpy.data.scenes.get("DN_PREVIEW") or bpy.data.scenes.new("DN_PREVIEW")
    return sc


def preview(sc_asset, objs, path, size=512):
    """Render transparan objek aset di scene sementara DN_PREVIEW (scene aset tidak tercemar rig)."""
    sc = _scene()
    for o in objs:
        if o.name not in sc.collection.objects:
            sc.collection.objects.link(o)
    cam = C.render_rig(sc)
    show = [o for o in objs if o.type == "MESH" and not o.get("collider")]
    C.render_objects(sc, cam, show, path, size=size)
    for o in objs:
        if o.name in sc.collection.objects:
            sc.collection.objects.unlink(o)
    return path


def compare_with_reference(objs, ref_path, ref_px, out_path, crop=150, up=3, samples=64):
    """Kiri: potongan reference (crop x crop px di sekitar ref_px) diperbesar `up` kali.
    Kanan: render aset pada skala piksel/meter yang sama (PX_PER_M * up)."""
    sc = _scene()
    for o in objs:
        if o.name not in sc.collection.objects:
            sc.collection.objects.link(o)
    cam = C.render_rig(sc)
    show = [o for o in objs if o.type == "MESH" and not o.get("collider")]
    C.fit_camera(cam, show)
    side = crop * up
    cam.data.ortho_scale = side / (PX_PER_M * up)
    tmp = out_path + ".render.png"
    sc.cycles.samples = samples
    # render tanpa fit ulang
    hidden = []
    for o in sc.objects:
        if o.type == "MESH" and not o.name.startswith("RIG_GROUND"):
            vis = o in show
            if o.hide_render != (not vis):
                hidden.append((o, o.hide_render)); o.hide_render = not vis
    sc.render.resolution_x = sc.render.resolution_y = side
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True, scene=sc.name)
    for o, v in hidden:
        o.hide_render = v
    im = bpy.data.images.load(tmp, check_existing=False)
    a = np.array(im.pixels[:], np.float32).reshape(side, side, 4)[::-1]
    bpy.data.images.remove(im)
    os.remove(tmp)
    ref = bpy.data.images.load(ref_path, check_existing=False)
    W, H = ref.size
    r = np.array(ref.pixels[:], np.float32).reshape(H, W, 4)[::-1]
    bpy.data.images.remove(ref)
    x0 = int(ref_px[0] - crop / 2); y0 = int(ref_px[1] - crop / 2)
    rc = r[y0:y0 + crop, x0:x0 + crop]
    rc = rc.repeat(up, 0).repeat(up, 1)
    bg = rc.copy()                                           # render ditumpuk di atas warna rumput reference rata-rata
    bgc = np.median(r[y0:y0 + crop, x0:x0 + crop].reshape(-1, 4), 0)
    base = np.ones_like(a) * bgc
    comp = a * a[..., 3:4] + base * (1 - a[..., 3:4])
    comp[..., 3] = 1
    gap = np.ones((side, 12, 4), np.float32)
    sheet = np.concatenate([rc, gap, comp], 1)
    o = bpy.data.images.new("dn_compare", sheet.shape[1], sheet.shape[0])
    o.pixels.foreach_set(sheet[::-1].ravel())
    o.filepath_raw = out_path
    o.file_format = "PNG"
    o.save()
    bpy.data.images.remove(o)
    for ob in objs:
        if ob.name in sc.collection.objects:
            sc.collection.objects.unlink(ob)
    return out_path


def anim_grid(clip, n=4, size=512):
    """Preview klip: 2x2 frame (256 px) dari action `clip` pada armature aset."""
    def fn(sc_asset, objs, path):
        rig = next(o for o in objs if o.type == "ARMATURE")
        act = bpy.data.actions[clip]
        ad = rig.animation_data or rig.animation_data_create()
        for t in ad.nla_tracks:                   # track NLA lain jangan ikut dievaluasi
            t.mute = True
        ad.action = act
        try:                                      # Blender 4.4+/5: action perlu slot agar dievaluasi
            if getattr(ad, "action_slot", None) is None and len(act.slots):
                ad.action_slot = act.slots[0]
        except AttributeError:
            pass
        f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
        frames = [f0 + round((f1 - f0) * i / n) for i in range(n)]
        sc = _scene()
        for o in objs:
            if o.name not in sc.collection.objects:
                sc.collection.objects.link(o)
        cam = C.render_rig(sc)
        show = [o for o in objs if o.type == "MESH" and not o.get("collider")] + [rig]   # rig harus ikut dirender agar pose dievaluasi
        half = size // 2
        tiles = []
        fit0 = C.fit_camera                       # fit kamera memakai pose diam -> beri margin untuk pose klip
        C.fit_camera = lambda cam_, objs_, margin=1.1: fit0(cam_, objs_, margin=1.75)
        for f in frames:
            tmp = path + ".f%d.png" % f
            sc.frame_start = sc.frame_end = f       # render op memakai frame scene konteks -> samakan keduanya
            sc_asset.frame_set(f)
            C.render_objects(sc, cam, show, tmp, size=half, frame=f)
            im = bpy.data.images.load(tmp, check_existing=False)
            tiles.append(np.array(im.pixels[:], np.float32).reshape(half, half, 4))
            bpy.data.images.remove(im)
            os.remove(tmp)
        C.fit_camera = fit0
        top = np.concatenate([tiles[0], tiles[1]], 1)       # frame awal di kiri-atas
        bot = np.concatenate([tiles[2], tiles[3]], 1)
        a = np.concatenate([bot, top], 0)                   # pixel Blender: baris 0 = bawah
        o = bpy.data.images.new("dn_anim_grid", size, size, alpha=True)
        o.pixels.foreach_set(a.ravel())
        o.filepath_raw = path
        o.file_format = "PNG"
        o.save()
        bpy.data.images.remove(o)
        for ob in objs:
            if ob.name in sc.collection.objects:
                sc.collection.objects.unlink(ob)
        rig.animation_data.action = None
        sc_asset.frame_set(1)
        return path
    return fn
