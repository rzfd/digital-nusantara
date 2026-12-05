"""Perbarui docs/ASSET_3D_CATALOG.csv dari aset yang benar-benar ada di assets-src/3d (Python biasa, tanpa Blender).

    python assets-src/3d/scripts/dn_catalog.py            # tampilkan rencana perubahan
    python assets-src/3d/scripts/dn_catalog.py --write    # tulis ke CSV

Aturan: hanya baris dengan .glb + .blend + .meta.json lengkap yang diubah PLANNED -> DELIVERED,
asset_path = folder famili (assets-src/3d/<kategori>/<slug>/). Tidak pernah menulis PASS/APPROVED.
Juga menulis assets-src/3d/INDEX.csv (satu baris per file aset)."""
import csv, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
CAT = os.path.join(REPO, "docs", "ASSET_3D_CATALOG.csv")
ROOT = os.path.join(REPO, "assets-src", "3d")


def scan():
    found = {}
    for dp, dn, fn in os.walk(ROOT):
        for f in fn:
            if f.endswith(".meta.json"):
                name = f[:-len(".meta.json")]
                ok = all(os.path.exists(os.path.join(dp, name + ext)) for ext in (".glb", ".blend", "_preview.png"))
                m = json.load(open(os.path.join(dp, f), encoding="utf-8"))
                found[name] = dict(meta=m, dir=os.path.relpath(dp, REPO).replace("\\", "/"), complete=ok)
    return found


def main():
    write = "--write" in sys.argv
    found = scan()
    by_id = {}
    for name, a in found.items():
        by_id.setdefault(a["meta"].get("asset_id"), []).append((name, a))
    raw = open(CAT, "rb").read().decode("utf-8")
    rows = list(csv.reader(io.StringIO(raw)))
    head, body = rows[0], rows[1:]
    ix = {k: i for i, k in enumerate(head)}
    changed = []
    for r in body:
        aid = r[ix["asset_id"]]
        items = by_id.get(aid)
        if not items or not all(a["complete"] for _, a in items):
            continue
        fam = os.path.dirname(items[0][1]["dir"]) + "/"
        if r[ix["status"]] != "DELIVERED" or r[ix["asset_path"]] != fam:
            changed.append((aid, r[ix["status"]], fam, sorted(n for n, _ in items)))
            r[ix["status"]] = "DELIVERED"
            r[ix["asset_path"]] = fam
    for c in changed:
        print("%-9s %s -> DELIVERED  %s  (%d file: %s)" % (c[0], c[1], c[2], len(c[3]), ", ".join(c[3])))
    if write:
        out = io.StringIO()
        w = csv.writer(out, quoting=csv.QUOTE_ALL, lineterminator="\r\n")
        w.writerow(head)
        w.writerows(body)
        open(CAT, "wb").write(out.getvalue().encode("utf-8"))
        idx = io.StringIO()
        w = csv.writer(idx, lineterminator="\n")
        w.writerow(["name", "asset_id", "category", "slug", "level", "variant", "tris_visual", "size_x_m", "size_y_m", "size_z_m", "materials", "path"])
        for name in sorted(found):
            m = found[name]["meta"]
            sz = m["bounds_m"]["size"]
            w.writerow([name, m.get("asset_id"), m["category"], m["slug"], m["level"], m["variant"], m["triangles"]["visual"],
                        sz[0], sz[1], sz[2], m["material_count"], found[name]["dir"] + "/"])
        open(os.path.join(ROOT, "INDEX.csv"), "w", encoding="utf-8", newline="").write(idx.getvalue())
        print("ditulis:", CAT, "dan assets-src/3d/INDEX.csv")


if __name__ == "__main__":
    main()
