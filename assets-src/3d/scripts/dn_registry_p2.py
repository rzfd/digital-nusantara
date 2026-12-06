"""Registry batch 'semua P1/P2 sisanya' (diminta user 2026-12-06). Dimuat oleh dn_build.py."""


def register(reg, mod, _fas):
    def biz(fn, *a, **k):
        return lambda coll: getattr(mod("dn_kits_p1_biz"), fn)(coll, *a, **k)

    def klinik(coll):
        BP = mod("build_properti")
        BP.klinik(coll, (0, 0, 0))
        return dict(sockets={"door": (0.0, -5.6, 0.0), "fiber": (3.6, -3.4, 3.0)})

    # ---- BIZ P1
    reg("dn_biz_coffee_shop_l00_v01", "BIZ-002", biz("coffee_shop"),
        "Kedai kopi: etalase kaca, kolom kayu, kanopi kain belang, teras kayu dengan meja payung, papan nama KOPI NUSA (fiktif)")
    reg("dn_biz_minimarket_l00_v01", "BIZ-003", biz("minimarket"),
        "Minimarket 12x11 m: etalase kaca penuh, pita brand biru-merah MINIMART NUSA (fiktif), kanopi, ATM, parkir")
    reg("dn_biz_school_l00_v01", "BIZ-004", _fas("sekolah", (0, 0, 0), sockets={"door": (0.0, -7.2, 0.0), "fiber": (12.5, -3.6, 3.4)}),
        "Sekolah dasar 26x8 m: deretan kelas dengan selasar, atap terakota, tiang bendera, papan nama")
    reg("dn_biz_clinic_l00_v01", "BIZ-005", klinik,
        "Klinik: rumah 1 lantai dinding putih, atap terakota, papan nama berkaki dengan salib merah")
    reg("dn_biz_bank_branch_l00_v01", "BIZ-008", biz("bank_branch"),
        "Bank cabang 2 lantai: portiko 4 kolom, pita navy-emas BANK NUSA (fiktif), ATM 24 jam, tiang bendera, parkir")
    reg("dn_biz_logistics_warehouse_l00_v01", "BIZ-010", biz("logistics_warehouse"),
        "Gudang logistik 22x16 m: dinding seng, 3 pintu rol + dok muat 1.2 m, kantor 2 lantai, palet & kardus")
    reg("dn_biz_qris_pos_l00_v01", "BIZ-013", biz("qris_pos"),
        "Terminal kasir EDC + dudukan akrilik SCAN BAYAR (pola acak, fiktif — bukan QR/logo pembayaran asli)")
    # ---- ADS (ECOM-009 spanduk/billboard, ECOM-010 digital)
    reg("dn_ecom_billboard_l01_v01", "ECOM-009", biz("ads", 1), "Iklan ADS L1: spanduk kain di antara tiang bambu",
        upgrade_family="ADS", tier="L1 Spanduk")
    reg("dn_ecom_billboard_l02_v01", "ECOM-009", biz("ads", 2), "Iklan ADS L2: billboard cetak 6x3 m tiang tunggal, catwalk + lampu sorot",
        upgrade_family="ADS", tier="L2 Billboard")
    reg("dn_ecom_digital_billboard_l03_v01", "ECOM-010", biz("ads", 3), "Iklan ADS L3: LED billboard 6.4x3.6 m tiang tunggal",
        upgrade_family="ADS", tier="L3 LED billboard")
    reg("dn_ecom_digital_billboard_l04_v01", "ECOM-010", biz("ads", 4), "Iklan ADS L4: papan digital dua muka (V) di tiang 10 m",
        upgrade_family="ADS", tier="L4 Digital advertising network")
    reg("dn_ecom_digital_billboard_l05_v01", "ECOM-010", biz("ads", 5), "Iklan ADS L5: layar LED raksasa 14x7.8 m di rangka baja + kabin kontrol",
        upgrade_family="ADS", tier="L5 National ad platform")
    reg("dn_ecom_promo_booth_l00_v01", "ECOM-011", biz("promo_booth"), "Booth promosi tenda 3x3 m: meja daftar, modem contoh, roll-up banner")

    # ---- NET P1
    net = lambda fn, *a: (lambda coll: getattr(mod("dn_kits_p1_net"), fn)(coll, *a))
    reg("dn_net_odp_wall_l01_v01", "NET-004", net("odp_wall"), "ODP tembok 8 port: kotak ODP di pelat dudukan dinding, 3 kabel drop, feeder dari atas",
        upgrade_family="ODP", tier="L1 8 port (tembok)")
    reg("dn_net_fiber_terminal_l00_v01", "NET-012", net("fiber_terminal"), "Fiber termination box indoor (roset) dengan adaptor SC + patch cord kuning")
    reg("dn_net_manhole_l00_v01", "NET-013", net("manhole"), "Manhole kabel fiber: bingkai beton rata tanah, tutup besi cor bertulisan FO")
    reg("dn_net_microwave_antenna_l00_v01", "NET-015", net("microwave_antenna"), "Antena microwave 1.2 m (radome) + ODU pada pipa dudukan")
    reg("dn_net_repeater_l00_v01", "NET-016", net("repeater"), "Repeater nirkabel di tiang 3.2 m: kotak IP65, 2 antena panel, panel surya kecil")
    reg("dn_net_tower_l01_v01", "NET-014", net("tower", 1), "TOWER L1: tiang pipa 12 m, 2 antena sektor, kabinet", upgrade_family="TOWER", tier="L1 Tiang sederhana")
    reg("dn_net_tower_l02_v01", "NET-014", net("tower", 2), "TOWER L2: monopole 20 m, platform 3 sektor, 2 kabinet, pagar", upgrade_family="TOWER", tier="L2 Menara kecil")
    reg("dn_net_tower_l03_v01", "NET-014", _fas("bts_tower", (0, 0, 0), sockets={"gate": (0, -4.2, 0), "equipment": (-2.5, 2.4, 0)}),
        "TOWER L3: menara BTS lattice 30 m merah-putih, shelter, microwave, pagar (sama dengan peta kampung)", upgrade_family="TOWER", tier="L3 Tower regional")
    reg("dn_net_tower_l04_v01", "NET-014", net("tower", 4), "TOWER L4: lattice 42 m, 2 platform sektor, 4 microwave, shelter, pagar 11 m",
        upgrade_family="TOWER", tier="L4 Tower besar")
    reg("dn_net_tower_l05_v01", "NET-014", net("tower", 5), "TOWER L5: backbone hub — lattice 52 m, 3 platform, 8 microwave, gedung perangkat, genset, pagar 18 m",
        upgrade_family="TOWER", tier="L5 Backbone hub")

    # ---- VEH P1/P2
    veh = lambda fn: (lambda coll: getattr(mod("dn_kits_p1_veh"), fn)(coll))
    reg("dn_veh_pickup_l03_v01", "VEH-005", veh("pickup"), "Pickup teknisi FLEET L3: rak tangga, toolbox, haspel kabel, rotator, logo NUSANTARA NET",
        upgrade_family="FLEET", tier="L3 Pickup")
    reg("dn_veh_angkot_l00_v01", "VEH-006", veh("angkot"), "Angkot biru muda trayek KAMPUNG - PASAR (fiktif), pintu samping terbuka, rak atap")
    reg("dn_veh_ambulance_l00_v01", "VEH-007", veh("ambulance"), "Ambulans boks putih, strip merah-kuning, salib merah, light bar merah-biru")
    reg("dn_veh_logistics_truck_l05_v01", "VEH-008", veh("logistics_truck"), "Truk instalasi FLEET L5: bak datar, crane lipat, 2 haspel kabel fiber besar",
        upgrade_family="FLEET", tier="L5 Truk instalasi")
    reg("dn_veh_courier_car_l00_v01", "VEH-009", veh("courier_car"), "Mobil kurir panel van NUSA EKSPRES (fiktif)")
    reg("dn_veh_city_bus_l00_v01", "VEH-010", veh("city_bus"), "Bus kota 12 m hijau TRANS NUSANTARA (fiktif), pintu kiri, display trayek")

    # ---- NPC + ANIM (batch 9)
    def npc(look, clips, demo_clip=None):
        def fn(coll):
            K = mod("dn_kits_npc")
            custom, clipmeta = K.character(coll, look, clips)
            h = round(1.70 * K.LOOKS[look].get("scale", 1.0), 3)
            res = dict(custom=custom, anim="NLA_TRACKS", meta={"rig": "dn_rig_human (11 tulang, dipakai bersama)", "clips": clipmeta,
                                                                 "height_m": h})
            if K.LOOKS[look].get("scale", 1.0) != 1.0:
                res["meta"]["rig"] += "; diskalakan %.2f (tulang & mesh, tanpa object scale)" % K.LOOKS[look]["scale"]
            if demo_clip:
                res["preview"] = mod("dn_preview").anim_grid(demo_clip)
                res["meta"]["preview"] = "grid 2x2 = 4 frame merata dari klip (kiri-atas -> kanan-bawah)"
            return res
        return fn
    OFFICE = ["idle", "walk", "run", "sit", "type", "phone"]
    TECHOPS = OFFICE + ["rack_work"]
    staff = (("NPC-003", "sysadmin", TECHOPS, "System administrator: polo abu gelap, ID card, kacamata, tag kunci di sabuk"),
             ("NPC-004", "developer", OFFICE, "Software developer: hoodie hijau zaitun, headphone, jeans"),
             ("NPC-005", "devops", TECHOPS, "DevOps engineer: kaos gelap, topi hijau, ID card, tas laptop"),
             ("NPC-006", "sre", TECHOPS, "SRE engineer: kemeja teal lengan panjang, rambut sanggul, kacamata, headset on-call"),
             ("NPC-007", "security", OFFICE, "Security engineer: hijab abu-biru, tunik gelap, kacamata, ID card"),
             ("NPC-008", "sales", OFFICE, "Sales & marketing: kemeja putih lengan panjang, dasi merah bata, name tag"),
             ("NPC-010", "manager", OFFICE, "Manager perusahaan: blazer plum, kemeja putih, syal emas, rambut sanggul"))
    for aid, look, clips, d in staff:
        reg("dn_npc_%s_l01_v01" % look, aid, npc(look, clips), d + " (STAFF L1 Junior)", upgrade_family="STAFF", tier="L1 Junior")
    reg("dn_npc_school_child_l00_v01", "NPC-013", npc("school_child", ["idle", "walk", "run", "sit", "phone"]),
        "Anak SD: kemeja putih, celana pendek & dasi merah, ransel biru, kaus kaki putih; tinggi 1.26 m (proporsi kepala anak)")
    reg("dn_npc_courier_l00_v01", "NPC-015", npc("courier", ["idle", "walk", "run", "carry", "ride_motor"]),
        "Kurir paket: jaket oranye lengan panjang, topi, kotak antar besar di punggung (tanpa logo)")
    reg("dn_npc_warehouse_worker_l00_v01", "NPC-016", npc("warehouse_worker", ["idle", "walk", "run", "carry"]),
        "Pekerja gudang: rompi kuning reflektif, helm kuning, sarung tangan")
    reg("dn_npc_guard_l00_v01", "NPC-017", npc("guard", ["idle", "walk", "run", "sit", "phone"]),
        "Satpam: kemeja putih tulang, celana & topi navy, epolet, emblem emas, pentungan")
    for aid, clip, d in (("ANIM-003", "run", "Berlari"), ("ANIM-004", "sit", "Duduk"), ("ANIM-005", "type", "Mengetik komputer"),
                         ("ANIM-006", "phone", "Menggunakan telepon"), ("ANIM-010", "climb", "Memanjat tangga"),
                         ("ANIM-011", "rack_work", "Bekerja pada rack server")):
        reg("dn_anim_%s_l00_v01" % clip, aid, npc("technician", [clip], clip),
            "Klip animasi '%s' (%s) pada rig bersama dn_rig_human, didemokan dengan model teknisi" % (clip, d))
