"""Registry batch 2-5 (NET, BIZ, VEH, NPC, ANIM). Dimuat oleh dn_build.py."""


def register(reg, mod, _lvl, _prop, _fas):
    def net(fn, *a):
        return lambda coll: getattr(mod("dn_kits_net"), fn)(coll, *a)

    # ---------------- NET (batch 2)
    reg("dn_net_fiber_pole_l00_v01", "NET-001", net("fiber_pole"), "Tiang beton 7 m khusus kabel fiber optik: braket dead-end, slack loop, cincin peringatan")
    reg("dn_net_power_pole_l00_v01", "NET-002", _fas("tiang_pln", (0, 0, 0)), "Tiang listrik beton 11 m: palang TM 3 isolator, kabel TR pilin, plat nomor")
    reg("dn_net_odp_pole_l01_v01", "NET-003", _lvl("odp_lv1", sockets={"odp": (0, -0.27, 2.5), "drop": (0, -0.2, 2.3)}),
        "ODP L1 (8 port): tiang kayu 6.5 m, kotak ODP kecil, 2 kabel drop", upgrade_family="ODP", tier="L1 8 port")
    reg("dn_net_odp_pole_l02_v01", "NET-003", _prop("odp_pole", (0, 0, 0), sockets={"odp": (0, -0.35, 2.55), "drop": (0, -0.24, 2.27)}),
        "ODP L2 (16 port): tiang beton 7.5 m, kotak ODP, slack kabel, 3 kabel drop", upgrade_family="ODP", tier="L2 16 port")
    reg("dn_net_odp_pole_l03_v01", "NET-003", _lvl("odp_lv3", sockets={"odp": (0, -0.38, 3.3), "drop": (0, -0.26, 3.0), "fdt": (0.55, -0.9, 0)}),
        "ODP L3 (32 port): tiang besi 9 m, 2 kotak ODP, kabinet FDT di kaki tiang", upgrade_family="ODP", tier="L3 32 port")
    reg("dn_net_odc_l00_v01", "NET-005", net("odc"), "ODC kabinet luar ruang 2 pintu di atas pondasi beton, pipa kabel ke tanah")
    for lv in range(1, 6):
        reg("dn_net_olt_l0%d_v01" % lv, "NET-006", net("olt", lv), "OLT tier L%d (%s)" % (lv, ["4 port", "8 port", "16 port", "32 port", "modular chassis"][lv - 1]))
    reg("dn_net_network_rack_l00_v01", "NET-007", net("network_rack"), "Rack jaringan 42U terbuka depan berisi patch panel, switch, OLT, router, ODF, UPS")
    for lv in range(1, 6):
        reg("dn_net_router_l0%d_v01" % lv, "NET-008", net("router", lv), "Router tier L%d (%s)" % (lv, ["SOHO", "SMB", "Enterprise", "Core", "Backbone"][lv - 1]))
    reg("dn_net_ont_l00_v01", "NET-009", net("ont"), "Modem ONT GPON + WiFi dengan patch fiber kuning")
    reg("dn_net_switch_l00_v01", "NET-010", net("switch"), "Network switch rack 1U 24 port + 4 SFP")
    reg("dn_net_fiber_cable_l00_v01", "NET-011", net("fiber_cable"), "Kabel fiber udara: bentang 10 m dengan lendutan, klem dead-end di kedua ujung")
    reg("dn_net_cable_spool_l00_v01", "NET-017", net("cable_spool"), "Haspel kayu gulungan kabel FO")
    reg("dn_net_toolbox_l00_v01", "NET-018", net("toolbox"), "Toolbox logam teknisi")

    # ---------------- BIZ (batch 3): famili OFFICE L1..L5
    biz = lambda fn: (lambda coll: getattr(mod("dn_kits_biz"), fn)(coll))
    reg("dn_biz_isp_office_l01_v01", "BIZ-001", biz("isp_rumahan"), "Kantor ISP L1 — ISP rumahan: rumah dengan papan nama, tiang antena sektor, parabola")
    reg("dn_biz_isp_office_l02_v01", "BIZ-001", _lvl("office_lv1", sockets={"door": (0.0, -5.0, 0)}),
        "Kantor ISP L2 — ruko: etalase, folding gate, papan NUSANTARA NET, toren, antena", upgrade_family="OFFICE", tier="L2 Ruko")
    reg("dn_biz_isp_office_l03_v01", "BIZ-001", _prop("office", (0, 0, 0), sockets={"door": (-2.4, -6.5, 0)}),
        "Kantor ISP L3 — kantor kecil Nusantara Net (bangunan putih, parabola di atap) seperti di peta", upgrade_family="OFFICE", tier="L3 Kantor kecil")
    reg("dn_biz_isp_office_l04_v01", "BIZ-001", _lvl("office_lv3", sockets={"door": (-4.5, -8.0, 0)}),
        "Kantor ISP L4 — gedung IT regional 3 lantai: pita kaca, lobi, menara atap, genset, parkir, bendera", upgrade_family="OFFICE", tier="L4 Gedung IT regional")
    reg("dn_biz_isp_office_l05_v01", "BIZ-001", biz("hq_l5"), "Kantor ISP L5 — National HQ: podium 2 lantai + menara 9 lantai, helipad, menara antena")

    # ---------------- VEH (batch 4)
    veh = lambda fn, *a, **k: (lambda coll: getattr(mod("dn_kits_veh"), fn)(coll, *a, **k))
    reg("dn_veh_tech_motor_l01_v01", "VEH-001", veh("motor", "#2a3f66", kit="toolbox"),
        "Motor teknisi FLEET L1: motor matic biru tua, rak belakang, toolbox + gulungan kabel", upgrade_family="FLEET", tier="L1 Motor teknisi")
    reg("dn_veh_tech_motor_l02_v01", "VEH-001", veh("motor", "#2a3f66", kit="box"),
        "Motor teknisi FLEET L2: motor + boks besar berlogo NUSANTARA NET", upgrade_family="FLEET", tier="L2 Motor + box")
    reg("dn_veh_resident_motor_l00_v01", "VEH-002", veh("motor", "#b8322a"), "Motor matic warga (merah)")
    reg("dn_veh_private_car_l00_v01", "VEH-003", veh("car", "#ebe9e3"), "Mobil pribadi MPV putih")
    reg("dn_veh_private_car_l00_v02", "VEH-003", veh("car", "#7f878d"), "Mobil pribadi MPV abu-abu metalik")
    reg("dn_veh_private_car_l00_v03", "VEH-003", veh("car", "#7a2a26", old=True), "Mobil sedan lama merah marun")
    reg("dn_veh_isp_van_l04_v01", "VEH-004", veh("van"), "Van ISP FLEET L4: van boks putih, rak tangga, rotator, logo NUSANTARA NET")

    # ---------------- NPC + ANIM (batch 5)
    def npc(look, clips=None):
        def fn(coll):
            custom, clipmeta = mod("dn_kits_npc").character(coll, look, clips)
            res = dict(custom=custom, anim="NLA_TRACKS", meta={"rig": "dn_rig_human (11 tulang, dipakai bersama)", "clips": clipmeta,
                                                                 "height_m": 1.70})
            if clips and len(clips) == 1:            # aset ANIM: preview = 4 frame klip
                res["preview"] = mod("dn_preview").anim_grid(clips[0])
                res["meta"]["preview"] = "grid 2x2 = 4 frame merata dari klip (kiri-atas -> kanan-bawah)"
            return res
        return fn
    reg("dn_npc_technician_l01_v01", "NPC-001", npc("technician"), "Teknisi ISP (STAFF L1 junior): seragam biru tua, rompi oranye reflektif, helm putih, tas perkakas",
        upgrade_family="STAFF", tier="L1 Junior")
    reg("dn_npc_net_engineer_l01_v01", "NPC-002", npc("net_engineer"), "Network engineer (STAFF L1): kemeja biru muda lengan panjang, ID card, kacamata, tas laptop",
        upgrade_family="STAFF", tier="L1 Junior")
    reg("dn_npc_customer_service_l01_v01", "NPC-009", npc("customer_service"), "Customer service (STAFF L1): blazer biru, kerah putih, syal merah, headset",
        upgrade_family="STAFF", tier="L1 Junior")
    reg("dn_npc_resident_man_l00_v01", "NPC-011", npc("resident_man_v01"), "Warga laki-laki: kemeja batik coklat, peci hitam")
    reg("dn_npc_resident_man_l00_v02", "NPC-011", npc("resident_man_v02"), "Warga laki-laki: kaos krem, celana biru")
    reg("dn_npc_resident_woman_l00_v01", "NPC-012", npc("resident_woman_v01"), "Warga perempuan: hijab mauve, tunik ungu, celana panjang")
    reg("dn_npc_resident_woman_l00_v02", "NPC-012", npc("resident_woman_v02"), "Warga perempuan: rambut panjang, tunik peach, celana coklat")
    reg("dn_npc_merchant_l00_v01", "NPC-014", npc("merchant"), "Pedagang warung: kaos putih, celemek hijau, handuk di bahu")
    for aid, clip, d in (("ANIM-001", "idle", "Idle"), ("ANIM-002", "walk", "Berjalan"), ("ANIM-007", "carry", "Membawa barang"),
                         ("ANIM-008", "install_fiber", "Memasang kabel"), ("ANIM-009", "repair_odp", "Memperbaiki ODP"),
                         ("ANIM-012", "ride_motor", "Mengendarai motor")):
        reg("dn_anim_%s_l00_v01" % clip, aid, npc("technician", [clip]),
            "Klip animasi '%s' (%s) pada rig bersama dn_rig_human, didemokan dengan model teknisi" % (clip, d))
