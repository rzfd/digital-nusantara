# assets-src/3d — sumber aset 3D Digital Nusantara (P0 + kit lingkungan P1)

Aset original untuk vertical slice 3D isometrik (lihat `docs/ASSET_3D_CATALOG.csv` dan `docs/ASSET_3D_UPGRADES.md`).
Semua model dibuat prosedural dengan script bpy di folder ini (Blender 5.3). Tidak ada aset unduhan, tidak ada generator model AI.
Ini **bukan** runtime game: tidak ada yang dimuat oleh `web/`. Integrasi engine (PlayCanvas, DN-008) tetap gated.

## Struktur
```
assets-src/3d/<kategori>/<slug>/<nama>/
    <nama>.blend          sumber editable (scene <nama>, terkompresi)
    <nama>.glb            game-ready, glTF Y-up, transform di-apply
    <nama>_preview.png    render 512x512 transparan dari sudut kamera isometrik peta (elevasi 31.5°, rotasi 45°)
    <nama>.meta.json      dimensi, tris, material, tekstur, level/varian, collider, socket, klip animasi, provenance
INDEX.csv                 ringkasan semua file aset
scripts/                  builder (dn_build.py = runner, dn_kits*.py = builder baru, lib/ = salinan library desain)
```
Penamaan: `dn_<kategori>_<slug>_l<level>_v<varian>`; `l00` = scenery tanpa upgrade.

## Konvensi
- Satuan meter, pivot di titik tanah tengah tapak, depan aset menghadap **-Y** di Blender (= **+Z** di glTF).
- Hirarki: root Empty `<nama>` → `<nama>_visual` (+ `<nama>_visual_wheel_*` untuk roda), `<nama>_collider`
  (box sederhana, custom property `collider=1`, sembunyikan di engine), `<nama>_socket_*` (Empty: door, fiber, parking, steer, seat, edge_* ...).
- Material Principled BSDF saja; tekstur 512/1024 px dibuat numpy dan ter-embed di .glb.
- Kendaraan: roda terpisah dengan pivot di poros; `socket_steer*` = poros kemudi roda depan. Setir kanan, lalu lintas kiri.
- Karakter: rig bersama `dn_rig_human` (11 tulang), klip sebagai track NLA → animasi glTF terpisah:
  `idle` 48f, `walk` 24f, `carry` 24f, `install_fiber` 48f, `repair_odp` 48f, `ride_motor` 24f (24 fps, loop, tanpa root motion).
  Aset `anim/*` = model teknisi + satu klip; preview-nya grid 2x2 berisi 4 frame klip. Untuk `ride_motor`, taruh root karakter di `socket_rider_root` motor.
- Jalan modular: tile 8 x 8 m (aspal 5 m + trotoar 1.5 m), socket `edge_*` di tengah tepi untuk snap grid.
- Kit lingkungan P1 (`dn_kits_env_p1.py`): sungai modular, jembatan dan lahan memakai tile 16 x 16 m (= 2 x 2 tile jalan),
  pivot di tengah tile, z = 0 = permukaan tanah. Sungai: muka air z = -0.40, profil tebing identik di setiap tepi tile
  (lurus / belok / pertemuan bisa disambung bebas; v04 = kali kecil ~5 m untuk tepi barat pertemuan v03).
  Tingkat lebar sungai (progresi kampung -> kota): v04 kali kecil ~5 m -> v05 transisi -> v01-v03 sungai ~10 m -> v06 transisi
  + bendung (tile 32 m) -> v07 sungai besar bertalud ~22 m (tile 32 m, jembatan v03 bentang 32 m), tanpa collider (tandai area air di grid game). Jembatan diletakkan di atas
  `river_modular_v01` dengan origin sama. Tekstur air dibuat dengan metode yang sama dengan sungai peta kampung (`lib/air_kampung.py`).

## Membangun ulang
Satu aset per proses Blender headless (hemat memori; jangan jalankan build berat lewat MCP/GUI):
```
blender --background --factory-startup --python assets-src/3d/scripts/dn_build.py -- --list
blender --background --factory-startup --python assets-src/3d/scripts/dn_build.py -- dn_env_house_small_l00_v01
bash assets-src/3d/scripts/run_assets.sh dn_env_ dn_net_      # semua aset dengan prefix tsb
python assets-src/3d/scripts/dn_catalog.py --write            # status katalog PLANNED -> DELIVERED + INDEX.csv
```

## Status
Status katalog DELIVERED berarti file tersedia, **bukan** lolos review. Belum divalidasi di engine: import GLB, orientasi,
skala, normal, UV, pivot, animasi, dan frame time browser masih harus diuji (lihat `known_issues` di tiap meta.json).
