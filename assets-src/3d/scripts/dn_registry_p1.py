"""Registry kit lingkungan P1 (diminta user 2026-12-06). Dimuat oleh dn_build.py."""


def register(reg, mod, _fas):
    def p1(fn, *a, **k):
        return lambda coll: getattr(mod("dn_kits_env_p1"), fn)(coll, *a, **k)

    # ---- ENV-003 house_modern
    reg("dn_env_house_modern_l00_v01", "ENV-003", p1("house_modern", 1),
        "Rumah minimalis 1 lantai: atap pelana abu, fasad putih + bingkai aksen abu, kisi kayu, carport kanopi datar, pagar kisi hitam")
    reg("dn_env_house_modern_l00_v02", "ENV-003", p1("house_modern", 2),
        "Rumah minimalis 2 lantai: lantai atas menjorok di atas carport, atap datar + parapet, kisi kayu, toren + pemanas surya")
    reg("dn_env_house_modern_l00_v03", "ENV-003", p1("house_modern", 3),
        "Rumah modern tropis: atap limas terakota lebar, dinding batu alam, pintu kaca geser, pergola kayu carport")
    # ---- ENV-006 mushola
    reg("dn_env_mushola_l00_v01", "ENV-006", _fas("musholla", (0, 0, 0), sockets={"door": (0.0, -7.7, 0.0), "fiber": (4.0, 0.0, 3.0)}),
        "Mushola 8x8 m: kubah hijau, menara, teras dengan tangga, papan nama")
    # ---- ENV-007 balai_rw
    reg("dn_env_balai_rw_l00_v01", "ENV-007", p1("balai_rw"),
        "Balai warga RW: pendopo semi-terbuka 11x7.5 m, atap limas terakota, kursi plastik, papan nama, tiang bendera")
    # ---- ENV-010 bridge
    reg("dn_env_bridge_l00_v01", "ENV-010", p1("bridge_road"),
        "Jembatan beton jalan 8 m (aspal + trotoar), bentang 16 m, pagar pipa putih, pilar tengah")
    reg("dn_env_bridge_l00_v02", "ENV-010", p1("bridge_foot"),
        "Jembatan gantung pejalan kaki: dek papan kayu, menara oker, kabel baja + penggantung, bentang 16 m")
    # ---- ENV-011 river_modular (tile 16 x 16 m)
    for v, k, d in (("v01", "straight", "lurus"), ("v02", "bend", "belokan 90 derajat"), ("v03", "junction", "pertemuan anak sungai sempit (T)"), ("v04", "narrow", "kali kecil lurus ~5 m (sambungan anak sungai v03)")):
        reg("dn_env_river_modular_l00_" + v, "ENV-011", p1("river", k, seed=int(v[1:])),
            "Sungai modular tile 16x16 m: " + d + ", kelok alami, tebing tanah + rumput, air keruh dengan riak gelombang")
    reg("dn_env_river_modular_l00_v05", "ENV-011", p1("river", "widen", seed=5),
        "Sungai modular tile 16x16 m: transisi kali kecil ~5 m (tepi -Y) -> sungai ~10 m (tepi +Y)")
    reg("dn_env_river_modular_l00_v06", "ENV-011", p1("river_big", "big_transition", seed=6),
        "Sungai modular tile 32x32 m: transisi sungai ~10 m -> sungai besar bertalud ~22 m, bendung beton + buih")
    reg("dn_env_river_modular_l00_v07", "ENV-011", p1("river_big", "big", seed=7),
        "Sungai besar bertalud tile 32x32 m: talud beton berblok, jalan inspeksi, pagar pipa, lubang drainase, air ~22 m")
    reg("dn_env_bridge_l00_v03", "ENV-010", p1("bridge_road", span=32.0, rise=0.8, piers=(-5.5, 5.5), abut=12.75, pier_z=-2.6, abut_z=-0.6),
        "Jembatan beton jalan 8 m bentang 32 m untuk sungai besar bertalud: 2 pilar di air, pagar pipa putih")
    # ---- ENV-016 field_lot
    reg("dn_env_field_lot_l00_v01", "ENV-016", p1("field_sawah"),
        "Petak sawah 16x16 m: 4 petak padi (tua + muda), pematang, saluran irigasi beton, orang-orangan sawah")
    reg("dn_env_field_lot_l00_v02", "ENV-016", p1("field_empty"),
        "Lahan kosong 16x16 m: rumput kering + tanah, puing, patok batas, papan TANAH DIJUAL")
