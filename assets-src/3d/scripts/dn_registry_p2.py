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
