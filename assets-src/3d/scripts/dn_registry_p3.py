"""Registry batch P3 (diminta user 2026-12-07/08): lingkungan, transit, fasum, kendaraan dinas. Dimuat oleh dn_build.py.

Model sumbernya dibangun oleh script desain (salinannya ada di scripts/design/: lingkungan.py, jalan.py, transum.py,
fasum.py, awan.py, tol_ic.py), yang menyimpan satu .blend per kelompok aset. Builder di sini mengambil objek
<kunci>_visual dari .blend desain itu, lalu membungkusnya dengan hirarki, collider, preview, dan GLB standar handoff.
Folder .blend desain diambil dari env DN_DESIGN_BLEND (default D:/Blender-DigitalNusantara/blend).
"""
import os

DESIGN = os.environ.get("DN_DESIGN_BLEND", r"D:/Blender-DigitalNusantara/blend")
MAX_TEX = 1024           # batas tekstur di repo (tekstur gunung 2048 di desain diperkecil supaya file < 25 MB)


def _design(blend, key, sockets=None, meta=None):
    def fn(coll):
        import bpy
        path = os.path.join(DESIGN, blend)
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n == key + "_visual"]
        ob = dst.objects[0]
        coll.objects.link(ob)
        ob.location = (0, 0, 0)
        ob.rotation_euler = (0, 0, 0)
        for im in bpy.data.images:                   # tekstur > MAX_TEX diperkecil (gunung 2048 -> 1024)
            if im.size[0] > MAX_TEX or im.size[1] > MAX_TEX:
                im.scale(min(im.size[0], MAX_TEX), min(im.size[1], MAX_TEX))
                im.pack()
            elif im.packed_file is None and im.source == "GENERATED":
                im.pack()
        m = {"design_source": "%s (objek %s_visual)" % (blend, key)}
        m.update(meta or {})
        return dict(sockets=sockets or {}, meta=m)
    return fn


def register(reg, mod, _fas):
    def D(name, aid, blend, key, desc, sockets=None, **meta):
        reg(name, aid, _design(blend, key, sockets, meta), desc)

    L, J, T, F, A = "lingkungan.blend", "jalan.blend", "transum.blend", "fasum.blend", "awan.blend"
    # ---- ENV-017 gunung & bukit (latar)
    D("dn_env_terrain_mountain_l00_v01", "ENV-017", L, "gunung_a", "Gunung api 760 m, kawah, erosi, kebun teh; tekstur warna+alpha tepi memudar",
      known_issues=["Aset latar sangat besar (760 m); di layout dipakai skala-z 0.5. Tekstur diperkecil ke 1024 px untuk repo."])
    D("dn_env_terrain_mountain_l00_v02", "ENV-017", L, "gunung_b", "Pegunungan tiga puncak 1040x600 m dengan lembah erosi",
      known_issues=["Aset latar sangat besar; tekstur diperkecil ke 1024 px untuk repo."])
    D("dn_env_terrain_mountain_l00_v03", "ENV-017", L, "bukit_a", "Bukit kebun teh 240 m")
    # ---- ENV-018 olahraga
    for v, k, d in (("v01", "lapangan_voli_a", "Lapangan voli dengan net & penonton"), ("v02", "lapangan_basket_a", "Lapangan basket"),
                    ("v03", "lapangan_futsal_a", "Lapangan futsal berpagar jaring"), ("v04", "pingpong_a", "Gazebo meja pingpong"),
                    ("v05", "gor_a", "GOR (gedung olahraga) beratap lengkung"), ("v06", "kolam_renang_a", "Kolam renang umum dengan dek")):
        D("dn_env_sports_facility_l00_" + v, "ENV-018", L, k, d)
    # ---- ENV-019 taman & rekreasi
    for v, k, d in (("v01", "taman_kota_a", "Alun-alun/taman kota dengan air mancur"), ("v02", "taman_bermain_a", "Taman bermain anak"),
                    ("v03", "bianglala_a", "Bianglala pasar malam"), ("v04", "layangan_a", "Layang-layang terbang (merah)"),
                    ("v05", "layangan_b", "Layang-layang terbang (kuning-biru)")):
        D("dn_env_park_recreation_l00_" + v, "ENV-019", L, k, d)
    # ---- ENV-020 ekonomi desa
    for v, k, d in (("v01", "kebun_sayur_a", "Kebun sayur bedengan"), ("v02", "tambak_a", "Tambak ikan dengan kincir"),
                    ("v03", "penggilingan_padi_a", "Penggilingan padi dengan lantai jemur gabah"), ("v04", "kandang_sapi_a", "Kandang sapi"),
                    ("v05", "jemuran_kerupuk_a", "Jemuran kerupuk (UMKM)"), ("v06", "saung_a", "Saung bambu beratap ijuk"),
                    ("v07", "menara_air_a", "Menara air (toren besar)")):
        D("dn_env_rural_productive_l00_" + v, "ENV-020", L, k, d)
    # ---- ENV-021 jalan tol & simpang susun
    for v, k, d in (("v01", "tol_a", "Segmen tol 20 m timbunan 2x2 lajur, lampu median"), ("v02", "tol_b", "Segmen tol 20 m tanpa lampu"),
                    ("v03", "tol_c", "Segmen tol 20 m, sisi utara terbuka (sambungan akses)"),
                    ("v04", "tol_d", "Segmen tol 20 m, kedua sisi terbuka (tempat ramp simpang susun)"),
                    ("v05", "gerbang_tol_a", "Gerbang tol 8 gardu, kanopi GERBANG TOL NUSA (fiktif)"),
                    ("v06", "gantry_tol_a", "Gantry rambu tol bentang 30 m"), ("v07", "gantry_kota_a", "Gantry rambu jalan kota bentang 22 m"),
                    ("v08", "simpang_tol_a", "Simpang susun terompet: jembatan, loop, 4 ramp, plaza gerbang, lampu, rambu")):
        D("dn_env_highway_toll_l00_" + v, "ENV-021", J, k, d)
    # ---- ENV-022 jalan arteri & desa
    for v, k, d in (("v01", "jalan_2arah_a", "Jalan 2 arah 22 m bermedian taman, lampu median"), ("v02", "jalan_2arah_b", "Jalan 2 arah 22 m tanpa lampu"),
                    ("v03", "jalan_desa_a", "Jalan desa aspal tua 4.5 m"), ("v04", "jalan_beton_a", "Rabat beton 3 m")):
        D("dn_env_road_arterial_rural_l00_" + v, "ENV-022", J, k, d)
    # ---- ENV-023 awan
    for v, k in (("v01", "cloud_a"), ("v02", "cloud_b"), ("v03", "cloud_c")):
        D("dn_env_cloud_l00_" + v, "ENV-023", A, k, "Awan dekoratif penutup zona terkunci")
    # ---- ENV-024..026 rel, flyover, terminal
    for v, k, d in (("v01", "rel_a", "Rel KA modular 8 m"), ("v02", "perlintasan_a", "Perlintasan sebidang dengan palang"),
                    ("v03", "peron_a", "Modul peron 20 m berkanopi"), ("v04", "stasiun_gedung_a", "Gedung stasiun KA STASIUN NUSA (fiktif)")):
        D("dn_env_rail_line_l00_" + v, "ENV-024", T, k, d)
    D("dn_env_flyover_l00_v01", "ENV-025", T, "flyover_deck_a", "Dek flyover 8 m (pivot = tengah permukaan jalan)")
    D("dn_env_flyover_l00_v02", "ENV-025", T, "flyover_pilar_a", "Pilar flyover (puncak z = 6.6 m)")
    for v, k, d in (("v01", "halte_a", "Halte bus"), ("v02", "terminal_bay_a", "Jalur terminal 24 m dengan pulau peron"),
                    ("v03", "terminal_kantor_a", "Kantor/loket terminal")):
        D("dn_env_bus_terminal_l00_" + v, "ENV-026", T, k, d)
    # ---- ENV-027 MRT layang, ENV-028 monorel
    D("dn_env_mrt_elevated_l00_v01", "ENV-027", F, "mrt_viaduct_a", "Viaduk MRT 30 m dengan pilar (dek z = 12 m)")
    D("dn_env_mrt_elevated_l00_v02", "ENV-027", F, "mrt_viaduct_b", "Viaduk MRT 30 m tanpa pilar (bentang)")
    D("dn_env_mrt_elevated_l00_v03", "ENV-027", F, "mrt_station_a", "Stasiun MRT layang 90 m: concourse, peron samping, atap lengkung, 4 tangga")
    D("dn_env_monorail_line_l00_v01", "ENV-028", F, "monorail_beam_a", "Balok monorel 24 m (2 jalur) dengan tiang-T")
    D("dn_env_monorail_line_l00_v02", "ENV-028", F, "monorail_beam_b", "Balok monorel 24 m tanpa tiang")
    D("dn_env_monorail_line_l00_v03", "ENV-028", F, "monorail_station_a", "Stasiun monorel 48 m, peron samping, MONOREL NUSA (fiktif)")
    # ---- BIZ fasum
    D("dn_biz_workshop_l00_v01", "BIZ-014", L, "bengkel_a", "Bengkel motor/mobil")
    D("dn_biz_gas_station_l00_v01", "BIZ-015", L, "spbu_a", "SPBU merek fiktif NUSA")
    D("dn_biz_police_station_l00_v01", "BIZ-016", F, "kantor_polisi_a", "Polsek 2 lantai atap slate, portiko, tiang bendera")
    D("dn_biz_fire_station_l00_v01", "BIZ-017", F, "damkar_a", "Pos pemadam kebakaran: 3 pintu garasi, menara selang")
    D("dn_biz_post_office_l00_v01", "BIZ-018", F, "kantor_pos_a", "Kantor pos dengan bis surat")
    D("dn_biz_puskesmas_l00_v01", "BIZ-019", F, "puskesmas_a", "Puskesmas dengan sayap rawat inap dan kanopi drop-off")
    D("dn_biz_district_office_l00_v01", "BIZ-020", F, "kantor_kecamatan_a", "Kantor kecamatan: pendopo joglo + kantor 2 lantai")
    D("dn_biz_worship_building_l00_v01", "BIZ-021", F, "masjid_raya_a", "Masjid raya: kubah hijau, 4 kubah kecil, menara, serambi")
    D("dn_biz_worship_building_l00_v02", "BIZ-021", F, "gereja_a", "Gereja dengan menara lonceng")
    D("dn_biz_worship_building_l00_v03", "BIZ-021", F, "klenteng_a", "Klenteng: atap hijau ekor walet, tiang merah, gapura")
    D("dn_biz_worship_building_l00_v04", "BIZ-021", F, "pura_a", "Pura: candi bentar, meru 5 tingkat, padmasana, bale")
    D("dn_biz_library_l00_v01", "BIZ-022", F, "perpustakaan_a", "Perpustakaan daerah 2 lantai, fasad kaca bersirip kayu")
    D("dn_biz_school_junior_l00_v01", "BIZ-023", F, "sekolah_smp_a", "SMP bentuk U 2 lantai dengan lapangan upacara")
    D("dn_biz_waste_depot_l00_v01", "BIZ-024", F, "tps_a", "TPS 3R: bak sekat, kontainer arm-roll, tong pilah")
    D("dn_biz_apartment_l00_v01", "BIZ-025", F, "rusun_a", "Rusunawa 5 lantai dengan selasar dan jemuran")
    D("dn_biz_apartment_l00_v02", "BIZ-025", F, "apartemen_a", "Apartemen 18 lantai di atas podium ritel")
    # ---- VEH
    D("dn_veh_hand_tractor_l00_v01", "VEH-011", L, "traktor_tangan_a", "Traktor tangan")
    D("dn_veh_commuter_train_l00_v01", "VEH-012", T, "krl_a", "Satu kereta KRL 20 m (rangkaian = beberapa instance berjarak 20.4 m)",
      pivot_note="pivot di atas rel (pasang z = 0.47 di atas rel_a)")
    D("dn_veh_mrt_train_l00_v01", "VEH-013", F, "mrt_train_a", "Kereta MRT kepala 20 m, hidung di +X", pivot_note="pivot = atas rel (z 12.42 di viaduk)")
    D("dn_veh_mrt_train_l00_v02", "VEH-013", F, "mrt_train_b", "Kereta MRT tengah 20 m", pivot_note="pivot = atas rel (z 12.42 di viaduk)")
    D("dn_veh_monorail_train_l00_v01", "VEH-014", F, "monorail_train_a", "Kereta monorel kepala 12 m (mengangkangi balok)",
      pivot_note="pivot = puncak balok (z 13.0); rok turun ke -1.15")
    D("dn_veh_monorail_train_l00_v02", "VEH-014", F, "monorail_train_b", "Kereta monorel tengah 12 m",
      pivot_note="pivot = puncak balok (z 13.0); rok turun ke -1.15")
    D("dn_veh_fire_truck_l00_v01", "VEH-015", F, "mobil_damkar_a", "Mobil pemadam kebakaran dengan tangga di atap")
    D("dn_veh_police_car_l00_v01", "VEH-016", F, "mobil_polisi_a", "Mobil polisi patroli dengan lampu rotator")
