"""Runner aset P0 Digital Nusantara — satu aset per proses Blender headless (memori dilepas tiap aset).

    blender --background --factory-startup --python assets-src/3d/scripts/dn_build.py -- <nama_aset>
    blender --background --factory-startup --python assets-src/3d/scripts/dn_build.py -- --list

Output: assets-src/3d/<kategori>/<slug>/<nama>/ (.blend, .glb, _preview.png, .meta.json).
Builder memakai library di scripts/lib (salinan script desain dari folder Blender) + dn_kits.py.
"""
import os, sys, importlib, json, math
HERE = os.path.dirname(os.path.abspath(globals().get("__file__", "dn_build.py")))
for p in (HERE, os.path.join(HERE, "lib")):
    if p not in sys.path:
        sys.path.insert(0, p)
import bpy
from mathutils import Vector
import common as C
import dn_export as X
import dn_preview as P

_mods = {}


def mod(name):
    if name not in _mods:
        _mods[name] = importlib.import_module(name)
    return _mods[name]


# ------------------------------------------------------------------ helper builder
def _house(w, d, roof="t", wall="wall", porch=False, fence=False, wall_hex=None):
    def fn(coll):
        BR = mod("build_rumah")
        M = BR.mats()
        if wall_hex:
            TR = mod("texreal")
            M["wall_x"] = TR.pbr("M_wall_" + wall_hex.strip("#"), TR.plaster(wall_hex, seed=17), normal=0.1, relief=3)
        vis, col = BR.build_house("h", coll, M, w=w, d=d, roof=roof, wall="wall_x" if wall_hex else wall, porch=porch, fence=fence)
        du = -w / 2 + 1.7
        front = -d / 2 - (2.4 if porch else 0.9)
        if fence:
            front = min(front, -d / 2 - 3.9)
        return dict(visual=vis, collider=col, sockets={"door": (du, front, 0.0), "fiber": (w / 2 - 0.25, -d / 2 - 0.08, 3.0)},
                    meta={"footprint_m": [w, d], "wall_height_m": 3.0, "roof": "terakota" if roof == "t" else "slate",
                          "porch": porch, "fence": fence})
    return fn


def _lvl(fn_name, sockets=None, rename=None):
    """Builder dari build_level.py (aset upgrade yang sudah dibuat di folder desain)."""
    def fn(coll):
        BL = mod("build_level")
        M = BL.mats()
        getattr(BL, fn_name)(coll, M, (0, 0, 0))
        return dict(sockets=sockets or {})
    return fn


def _prop(fn_name, *args, sockets=None, **kw):
    def fn(coll):
        BP = mod("build_properti")
        M = BP.mats()
        if fn_name in ("tree_cards", "bush_cards"):
            getattr(BP, fn_name)(coll, M, BP.leaf_mats(), *args, **kw)
        else:
            getattr(BP, fn_name)(coll, M, *args, **kw)
        return dict(sockets=sockets or {})
    return fn


def _fas(fn_name, *args, sockets=None, **kw):
    def fn(coll):
        FS = mod("build_fasilitas")
        M = FS.mats()
        getattr(FS, fn_name)(coll, M, *args, **kw)
        return dict(sockets=sockets or {})
    return fn


def _kit(fn_name, *args, leaf=False, **kw):
    def fn(coll):
        K = mod("dn_kits")
        if leaf:
            LM = mod("build_properti").leaf_mats()
            return getattr(K, fn_name)(coll, LM, *args, **kw)
        return getattr(K, fn_name)(coll, *args, **kw)
    return fn


def _warung_recolor(coll):
    """Warung kelontong varian: terpal biru-putih + papan kayu lebih terang."""
    BP = mod("build_properti")
    M = BP.mats()
    ob = BP.warung(coll, M, (0, 0, 0))
    awn = C.material("M_awning_blue", "#2f5f9a", 0.7, image=BP.tex_stripes("T_awning_blue", "#2f5f9a", "#efeee6"))
    wood = C.material("M_warung_wood_lt", "#a77a4c", 0.8, image=C.tex_noise("T_warung_wood_lt", "#a47749", amount=0.12, seed=62, blur=1, streaks=0.3))
    for i, m in enumerate(ob.data.materials):
        if m and m.name == "M_awning":
            ob.data.materials[i] = awn
        elif m and m.name == "M_warung_wood":
            ob.data.materials[i] = wood
    return dict(sockets={"front": (0, -2.9, 0)})


# ------------------------------------------------------------------ registry
# nama -> (asset_id, builder, deskripsi)
R = {}


def reg(name, aid, fn, desc, **meta):
    R[name] = dict(id=aid, fn=fn, desc=desc, meta=meta)


# ---- ENV-001 house_small (5 varian, l00 = scenery tanpa upgrade)
reg("dn_env_house_small_l00_v01", "ENV-001", _house(7.6, 5.6), "Rumah sederhana 7.6x5.6 m, dinding krem, atap limas terakota, kanopi pintu")
reg("dn_env_house_small_l00_v02", "ENV-001", _house(7.6, 5.6, roof="s", wall="wall2"), "Rumah sederhana, dinding putih tulang, atap slate abu-biru")
reg("dn_env_house_small_l00_v03", "ENV-001", _house(7.0, 6.0, porch=True), "Rumah sederhana dengan teras beratap")
reg("dn_env_house_small_l00_v04", "ENV-001", _house(7.6, 5.6, wall="wall2", fence=True), "Rumah sederhana dengan pagar besi putih & pilar bata")
reg("dn_env_house_small_l00_v05", "ENV-001", _house(6.8, 5.8, wall_hex="#ead7bf"), "Rumah sederhana kecil, dinding krem-peach")
# ---- ENV-002 house_medium
reg("dn_env_house_medium_l00_v01", "ENV-002", _house(9.0, 7.2, porch=True), "Rumah menengah 9x7.2 m dengan teras")
reg("dn_env_house_medium_l00_v02", "ENV-002", _house(9.0, 7.2, roof="s", wall="wall2", porch=True, fence=True), "Rumah menengah atap slate, teras + pagar")
reg("dn_env_house_medium_l00_v03", "ENV-002", _house(8.4, 8.0, fence=True), "Rumah menengah 8.4x8 m, pagar besi")
reg("dn_env_house_medium_l00_v04", "ENV-002", _lvl("house_lv3", sockets={"door": (-1.2, -6.0, 0.0), "fiber": (3.2, -4.1, 3.3)}),
    "Rumah menengah 2 lantai: balkon besi, carport, toren, parabola")
reg("dn_env_house_medium_l00_v05", "ENV-002", _house(9.4, 7.6, porch=True, fence=True, wall_hex="#ead7bf"), "Rumah menengah krem-peach, teras + pagar")
# ---- ENV-004 warung
reg("dn_env_warung_l00_v01", "ENV-004", _prop("warung", (0, 0, 0), sockets={"front": (0, -2.9, 0)}),
    "Warung kelontong papan kayu, etalase kaca, rak barang, terpal belang hijau, atap seng")
reg("dn_env_warung_l00_v02", "ENV-004", _lvl("warung_lv1", sockets={"front": (0, -1.4, 0)}), "Lapak warung sederhana: meja kayu di bawah terpal bertiang bambu")
reg("dn_env_warung_l00_v03", "ENV-004", _warung_recolor, "Warung kelontong varian terpal biru-putih, papan kayu terang")
# ---- ENV-005 pos ronda
reg("dn_env_pos_ronda_l00_v01", "ENV-005", _fas("pos_ronda", (0, 0, 0), sockets={"front": (0, -1.9, 0)}), "Pos ronda kayu panggung, atap seng pelana, kentongan, papan nama")
# ---- ENV-008 jalan modular (tile 8 x 8 m)
for v, k, d in (("v01", "straight", "lurus"), ("v02", "corner", "belokan 90 derajat"), ("v03", "t", "simpang T"), ("v04", "cross", "simpang empat")):
    reg("dn_env_road_modular_l00_" + v, "ENV-008", _kit("road", k), "Jalan aspal tile 8x8 m: " + d + ", trotoar 1.5 m + kerb, marka putih")
# ---- ENV-009 trotoar & gang
reg("dn_env_sidewalk_alley_l00_v01", "ENV-009", _kit("sidewalk", "straight"), "Trotoar lurus 4x1.5 m dengan kerb & nat paving")
reg("dn_env_sidewalk_alley_l00_v02", "ENV-009", _kit("sidewalk", "corner"), "Trotoar siku L (lengan 4 m)")
reg("dn_env_sidewalk_alley_l00_v03", "ENV-009", _kit("sidewalk", "gang"), "Gang beton 2 m x 4 m dengan saluran air terbuka kiri-kanan")
# ---- ENV-012 pohon
reg("dn_env_tree_l00_v01", "ENV-012", _prop("palm", (0, 0, 0)), "Pohon kelapa ~8 m dengan buah")
reg("dn_env_tree_l00_v02", "ENV-012", _prop("banana", (0, 0, 0)), "Pohon pisang dengan anakan")
reg("dn_env_tree_l00_v03", "ENV-012", _fas("mangga", (0, 0, 0)), "Pohon mangga berbuah")
reg("dn_env_tree_l00_v04", "ENV-012", _prop("tree_cards", "tree_shade_a", (0, 0, 0)), "Pohon rindang peneduh ~6.5 m")
# ---- ENV-013 vegetasi
reg("dn_env_vegetation_l00_v01", "ENV-013", _prop("bush_cards", (0, 0, 0), name="bush_pink_a", pink=True), "Semak bunga pink")
reg("dn_env_vegetation_l00_v02", "ENV-013", _prop("bush_cards", (0, 0, 0), name="bush_green_a", pink=False), "Semak hijau")
reg("dn_env_vegetation_l00_v03", "ENV-013", _kit("grass_tuft"), "Rumpun rumput liar")
reg("dn_env_vegetation_l00_v04", "ENV-013", _kit("potted_plant", leaf=True), "Tanaman bunga dalam pot terakota")
reg("dn_env_vegetation_l00_v05", "ENV-013", _kit("hedge", leaf=True), "Pagar tanaman (hedge) segmen 2 m")
# ---- ENV-014 pagar & tembok
reg("dn_env_fence_wall_l00_v01", "ENV-014", _kit("fence", "besi"), "Pagar besi putih di atas tembok rendah, pilar bata (segmen 2 m)")
reg("dn_env_fence_wall_l00_v02", "ENV-014", _kit("fence", "tembok"), "Tembok plester 2 m dengan pilar & lis (segmen 2 m)")
reg("dn_env_fence_wall_l00_v03", "ENV-014", _kit("fence", "bambu"), "Pagar bambu (segmen 2 m)")
# ---- ENV-015 lampu jalan
reg("dn_env_street_lamp_l00_v01", "ENV-015", _prop("street_lamp", (0, 0, 0), sockets={"light": (1.47, 0, 6.5)}), "Lampu jalan tiang besi lengan lengkung")
reg("dn_env_street_lamp_l00_v02", "ENV-015", _kit("solar_lamp"), "Lampu PJU tenaga surya (panel surya, kotak baterai, LED)")


# ---- batch 2-5: NET, BIZ, VEH, NPC, ANIM
mod("dn_registry_more").register(reg, mod, _lvl, _prop, _fas)
mod("dn_registry_p1").register(reg, mod, _fas)
mod("dn_registry_p2").register(reg, mod, _fas)
mod("dn_registry_p3").register(reg, mod, _fas)


# ------------------------------------------------------------------ eksekusi satu aset
def run(name):
    spec = R[name]
    coll = C.get_collection("DN_ASSET", bpy.context.scene)
    res = spec["fn"](coll) or {}
    objs = list(coll.objects)
    if res.get("custom"):
        root = res["custom"](name, coll)
    else:
        if "collider" in res:                           # builder menentukan sendiri (None = tanpa collider)
            col = res["collider"]
        else:
            col = next((o for o in objs if o.type == "MESH" and o.name.endswith("_collider")), None)
        extras = res.get("extra", [])
        extra_objs = {id(o) for _, o in extras}
        vis_objs = [o for o in objs if o.type == "MESH" and o is not col and id(o) not in extra_objs and not o.name.endswith("_collider")]
        for o in objs:                                  # collider sisa (bila builder membuat lebih dari satu)
            if o.type == "MESH" and o.name.endswith("_collider") and o is not col:
                bpy.data.objects.remove(o)
        vis = X.join(vis_objs, "tmp_visual")
        if col is None and "collider" not in res:
            col = C.make_collider(vis, "tmp_collider", coll)
        root = X.assemble(name, vis, col, res.get("sockets"), extras)
    meta = {"asset_id": spec["id"], "description": spec["desc"]}
    meta.update(spec["meta"])
    meta.update(res.get("meta", {}))
    out, m, sizes = X.export(root, meta, preview_fn=res.get("preview") or P.preview, export_anim=res.get("anim", False))
    print("DN_RESULT", name, m["triangles"], m["bounds_m"]["size"], {k: v for k, v in sizes.items()})
    return out, m


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv or argv[0] == "--list":
        print("DN_LIST", json.dumps(sorted(R)))
    else:
        run(argv[0])
