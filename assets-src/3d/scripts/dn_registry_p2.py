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

    # ---- DC (batch 10)
    dc = lambda fn, *a: (lambda coll: getattr(mod("dn_kits_p1_dc"), fn)(coll, *a))
    DCT = {1: "L1 Server room", 2: "L2 Mini DC", 3: "L3 Regional DC", 4: "L4 Enterprise DC", 5: "L5 Hyperscale DC"}
    for lv, d in ((1, "ruang server 8x6 m dengan AC luar"), (2, "mini DC 14x10 m, 4 chiller atap, genset, pagar"),
                  (3, "regional DC 26x18 m, 6 chiller, 2 genset, trafo, tangki solar, pos satpam"),
                  (4, "enterprise DC 38x24 m + kantor kaca 3 lantai, 10 chiller, 4 genset, 2 trafo"),
                  (5, "hyperscale: 2 hall 60x34 m, 18 chiller, 8 genset, 3 trafo, panel surya, kantor 3 lantai")):
        reg("dn_dc_datacenter_l%02d_v01" % lv, "DC-001", dc("datacenter", lv), "Gedung DATA CENTER %s: %s" % (DCT[lv], d),
            upgrade_family="DC", tier=DCT[lv])
    CLT = {1: "L1 Private server", 2: "L2 Private cloud", 3: "L3 Hybrid cloud", 4: "L4 Multi-cloud", 5: "L5 National cloud"}
    for lv, d in ((1, "kantor 2 lantai, rack terlihat di balik kaca"), (2, "kantor 2 lantai + annex DC + jembatan"),
                  (3, "kantor 3 lantai + annex + parabola atap"), (4, "kantor 4 lantai + annex + pita provider (fiktif)"),
                  (5, "menara 7 lantai + 2 hall, genset, trafo, panel surya, helipad")):
        reg("dn_dc_cloud_partner_l%02d_v01" % lv, "DC-002", dc("cloud_partner", lv), "Gedung cloud partner %s: %s" % (CLT[lv], d),
            upgrade_family="CLOUD", tier=CLT[lv])
    fams = (("server", "DC-004", "SERVER", ("Mini PC", "Tower", "Rack-mounted", "Blade", "High-density cluster")),
            ("storage", "DC-005", "STORAGE", ("HDD", "NAS", "SAN", "All-flash", "Distributed storage")),
            ("ups", "DC-006", "UPS", ("Mini UPS", "Tower UPS", "Rack UPS", "Industrial UPS", "Redundant UPS")),
            ("cooling", "DC-007", "COOLING", ("Kipas", "AC", "Precision cooling", "Hot/cold aisle", "Liquid cooling")),
            ("noc", "DC-011", "NOC", ("Meja monitoring", "Ruang kecil", "Operations center", "NOC + SOC", "National command center")))
    for fn, aid, fam, tiers in fams:
        slug = "noc_soc" if fn == "noc" else fn
        for lv, t in enumerate(tiers, 1):
            reg("dn_dc_%s_l%02d_v01" % (slug, lv), aid, dc(fn, lv), "%s L%d %s" % (fam, lv, t), upgrade_family=fam, tier="L%d %s" % (lv, t))
    for name, aid, fn, d in (("server_rack", "DC-003", "server_rack", "Rack server 42U 0.6x1.1x2.0 m, muka campuran, PDU A/B"),
                             ("generator", "DC-008", "generator", "Genset kontainer silent di pondasi beton"),
                             ("fuel_tank", "DC-009", "fuel_tank_prop", "Tangki solar horizontal 4 m di bak tanggul beton"),
                             ("transformer", "DC-010", "transformer_prop", "Trafo listrik dengan sirip radiator, isolator, pagar"),
                             ("workstation", "DC-012", "workstation", "Meja workstation engineer 2 monitor + kursi"),
                             ("monitor_wall", "DC-013", "monitor_wall", "Monitor wall 3x3 dengan rangka berdiri"),
                             ("devops_workstation", "DC-014", "devops_workstation", "Workstation DevOps meja L, 3 monitor, laptop, mini server"),
                             ("solar_panel", "DC-015", "solar_array", "Panel surya modular 2x5 modul miring 15 derajat")):
        reg("dn_dc_%s_l00_v01" % name, aid, dc(fn), d)


    # ---- BIZ P2 + ECOM P2 (batch 11)
    be = lambda fn, *a, **k: (lambda coll: getattr(mod("dn_kits_p2_bizecom"), fn)(coll, *a, **k))
    reg("dn_biz_hotel_l00_v01", "BIZ-006", be("hotel"), "Hotel 7 lantai HOTEL NUSA INDAH (fiktif): lobi kaca, balkon kaca, porte-cochere, papan atap")
    reg("dn_biz_hospital_l00_v01", "BIZ-007", be("hospital"), "Rumah sakit 4 lantai RS NUSANTARA SEHAT (fiktif): pita kaca, salib merah atap, helipad, sayap IGD + teluk ambulans")
    reg("dn_biz_bank_hq_l00_v01", "BIZ-009", be("bank_hq"), "Kantor pusat BANK NUSA (fiktif): podium granit 2 lantai + menara kaca 11 lantai, mahkota navy-emas, kolam, tiang bendera")
    reg("dn_biz_ecommerce_office_l00_v01", "BIZ-011", be("ecommerce_office"), "Kantor e-commerce BELANJA NUSA (fiktif): 4 lantai sirip oranye, titik ambil paket + loker, parkir motor kurir")
    reg("dn_biz_office_modular_l00_v01", "BIZ-012", be("office_modular", 5, 4), "Gedung kantor modular 5 lantai x 4 bay (4.8 m), inti tangga/lift")
    reg("dn_biz_office_modular_l00_v02", "BIZ-012", be("office_modular", 9, 3), "Gedung kantor modular 9 lantai x 3 bay (varian tinggi dari modul yang sama)")
    WHT = {1: "L1 Gudang kecil", 2: "L2 Gudang regional", 3: "L3 Fulfillment center", 4: "L4 Automated warehouse", 5: "L5 National hub"}
    for lv, d in ((1, "gudang seng 12x10 m, 1 pintu rol"), (2, "24x18 m, 3 dok, kantor 2 lantai"), (3, "40x28 m, 6 dok, halaman trailer"),
                  (4, "56x36 m, 8 dok, panel surya, jembatan conveyor ke annex sortir"),
                  (5, "84x46 m, 14 dok depan+belakang, annex sortir, menara kontrol, pos gerbang, panel surya")):
        reg("dn_ecom_fulfillment_l%02d_v01" % lv, "ECOM-001", be("fulfillment", lv), "WAREHOUSE %s: %s" % (WHT[lv], d),
            upgrade_family="WAREHOUSE", tier=WHT[lv])
    for name, aid, fn, d in (("warehouse_rack", "ECOM-002", "warehouse_rack", "Rak palet 2 bay x 4 level (biru/oranye) berisi palet & kardus"),
                             ("conveyor", "ECOM-003", "conveyor", "Segmen conveyor belt lurus 4 m dengan paket"),
                             ("parcel", "ECOM-004", "parcels", "Set 6 kardus paket S/M/L dengan lakban & label polos"),
                             ("forklift", "ECOM-005", "forklift", "Forklift counterbalance kuning, roda terpisah"),
                             ("loading_dock", "ECOM-006", "loading_dock", "Modul loading dock: shelter, pintu rol, leveler, bumper, tangga"),
                             ("shipping_counter", "ECOM-007", "shipping_counter", "Loket pengiriman NUSA EKSPRES (fiktif): meja, timbangan, POS, rak paket"),
                             ("scanner", "ECOM-008", "scanner", "Scanner genggam + dudukan charger")):
        reg("dn_ecom_%s_l00_v01" % name, aid, be(fn), d)
