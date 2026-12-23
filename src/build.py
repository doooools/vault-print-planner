"""Assemble vault-planner.html from template.html + rules.js + the STL measurement table.

usage: python3 -I build.py [--public] <foot.tsv> <out.html> [previews/index.tsv]
--public: the version for sharing. Leaves out the Mac-only VaultPrint helper and Terminal script, and this Mac's paths.
Leave out previews/index.tsv to build without part pictures.
foot.tsv columns: path, bbox dx, dy, dz, volume mm3, footprint a, footprint b, angle
index.tsv columns: path, sprite sheet number, cell in sheet (from the thumbnail packer)
"""
import json
import pathlib
import re
import sys

here = pathlib.Path(__file__).resolve().parent
public = "--public" in sys.argv
if public:
    sys.argv.remove("--public")
foot, out = sys.argv[1], sys.argv[2]
thumbs = {}
if len(sys.argv) > 3:
    for line in pathlib.Path(sys.argv[3]).read_text(encoding="utf-8").strip().split("\n"):
        path, sheet, cell = line.split("\t")
        thumbs[path] = [int(sheet), int(cell)]

# Parts Bambu Studio warns about when sliced as exported without supports ("floating cantilever" and so on),
# from slicing every STL on its own: path, Bambu's warning (empty when it's happy)
needs = set()
audit = here / "bambu-support-audit.tsv"
if audit.exists():
    for line in audit.read_text(encoding="utf-8").strip().split("\n"):
        path, _, msg = line.partition("\t")
        if "enable support" in msg:
            needs.add(path)

# How far Bambu's supports reach past each part at any layer, from slicing it alone with the planner's settings
# (src/bambu-reach.tsv: path, printer, support reach, auto brim reach, skirt reach, warning). The packer keeps
# neighbours that far away, since supports, unlike brims, aren't trimmed around other parts.
reach = {}
rf = here / "bambu-reach.tsv"
if rf.exists():
    for line in rf.read_text(encoding="utf-8").strip().split("\n"):
        c = line.split("\t")
        if len(c) > 2 and c[2] and not line.startswith("#"):
            reach[c[0]] = round(float(c[2]), 1)

# Print time per file (src/print-times.tsv, from tools/print_times.py): seconds, and 1 when it is USSA's own figure
# (Bambu Lab H2S, basic settings), 0 when estimated from the file's volume. Print's hours.
secs = {}
tf = here / "print-times.tsv"
if tf.exists():
    for line in tf.read_text(encoding="utf-8").splitlines():
        c = line.split("\t")
        if len(c) > 3 and not line.startswith("#"):
            secs[c[0]] = [int(c[1]), 1 if c[3] == "u" else 0]

rows = []
for line in pathlib.Path(foot).read_text(encoding="utf-8").strip().split("\n"):
    p, bx, by, bz, vol, fa, fb, ang = line.split("\t")
    a, b = sorted((float(fa), float(fb)), reverse=True)
    # Round parts (keys, knobs, disks): turning them doesn't shrink their footprint, so keep them as exported
    if float(bx) * float(by) <= float(fa) * float(fb) * 1.03:
        a, b, ang = *sorted((float(bx), float(by)), reverse=True), "0"
    rows.append([p, a, b, float(bz), int(float(vol)), float(ang)] + thumbs.get(p, [0, 0]) + [1 if p in needs else 0, reach.get(p, -1), float(bx), float(by)] + secs.get(p, [0, 0]))

catalog = "window.VAULT_FILES=" + json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + ";"
# Bambu Studio's own project settings per printer (src/bambu-settings/<printer id>.json, each saved by Bambu Studio itself).
# Keys every printer shares are stored once.
sets = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((here / "bambu-settings").glob("*.json"))}
base = {k: v for k, v in next(iter(sets.values()), {}).items() if all(k in d and d[k] == v for d in sets.values())}
bambu = {"base": base, "per": {i: {k: v for k, v in d.items() if k not in base} for i, d in sets.items()}}
catalog += "window.BAMBU_SETTINGS=" + json.dumps(bambu, ensure_ascii=False, separators=(",", ":")) + ";"
# Bed sizes for the "My printer isn't listed" lookup (src/printer-beds.tsv, from OrcaSlicer's profiles by src/orca-beds.py)
beds = [l.split("\t") for l in (here / "printer-beds.tsv").read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
catalog += "window.PRINTER_BEDS=" + json.dumps([[b, m, int(w), int(d), int(h)] for b, m, w, d, h in beds], ensure_ascii=False, separators=(",", ":")) + ";"
# Where each part goes in an assembled unit, for the 3D stack view (src/stl-placements.json, from tools/placements)
pf = here / "stl-placements.json"
if pf.exists():
    pl = json.loads(pf.read_text(encoding="utf-8"))
    # hardware: the unit's bolts ([spec, group, m, {part}], drawn from the standard sizes in hardware_sizes, see
    # tools/placements/hardware.py); only what the page draws them with is kept
    sizes = {k: v for k, v in pl.get("hardware_sizes", {}).items() if k != "note"}
    hw = lambda u: {"hardware": [[b[0], b[1], b[2], {k: v for k, v in b[3].items() if k != "why"}] for b in u["hardware"]]} if u.get("hardware") else {}
    dvs = lambda u: {"dividers": {st: {k: v for k, v in d.items() if k in ("floor", "rows", "cols", "back", "back_face", "cells")} for st, d in u["dividers"].items()}} if u.get("dividers") else {}
    # bbox: every part of the unit as placed, for the stack's outside size (stackSize in template.html)
    box = lambda u: {"bbox": [[round(v, 1) for v in c] for c in u["bbox"]]} if u.get("bbox") else {}
    # layouts: several drawers in a 2F/4F module (tools/placements/README.md "Layouts"): drawers, parts, motion, bolts
    lays = lambda u: {"layouts": {i: {"drawers": l["drawers"], "parts": l["parts"], "motion": l["motion"], **hw(l)}
                                  for i, l in u["layouts"].items()}} if u.get("layouts") else {}
    place = {"stack": {**{k: pl["stack"][k] for k in ("first", "per_level")}, **({"case": pl["stack"]["case"]["rise"]} if "case" in pl["stack"] else {})}, **({"sizes": sizes} if sizes else {}), "units": {k: {"parts": u["parts"], **({"hinge": {x: u["hinge"][x] for x in ("origin", "axis", "open_deg")}} if "hinge" in u else {}), **({"motion": u["motion"]} if "motion" in u else {}), **({"floor": {k: v for k, v in u["floor"].items() if k != "note"}} if "floor" in u else {}), **({"casters": u["casters"]} if "casters" in u else {}), **({"column": u["column"]} if "column" in u else {}), **({"wall": {"t": u["wall"]["t"]}} if "wall" in u else {}), **box(u), **dvs(u), **hw(u), **lays(u)} for k, u in pl["units"].items()}}
    # what a unit's bbox holds that only some builds have (tools/placements/measure_envelope.py)
    if "envelope" in pl:
        place["envelope"] = {k: pl["envelope"][k] for k in ("front", "grid_plate")}
    # case dividers (tools/placements/measure_dividers.py): each body style's wall slots, and each divider file standing
    if "divider_files" in pl:
        place["divider_files"] = pl["divider_files"]
    # drawer grid dividers (tools/placements/measure_grid.py): each box size's hole grid (from its 1F box), each box file's
    # size and the matrix it was measured with, and each divider, edge piece and pin file standing
    if "grid_boxes" in pl:
        fam = lambda p: re.search(r"/((?:S|M|L|XL)\d) Box ", p).group(1)
        place["grid"] = {fam(p): {k: g[k] for k in ("floor", "x", "z", "pitch", "walls")} for p, g in pl["grid_boxes"].items() if " Box 1F" in p}
        place["grid_boxes"] = {p: [fam(p), g["m"]] for p, g in pl["grid_boxes"].items()}
        place["grid_files"] = pl["grid_files"]
    # module connectors (tools/placements/measure_connectors.py): the modules' back corner holes and each connector file
    if "connectors" in pl:
        c = pl["connectors"]
        place["connectors"] = {"holes": {k: c["holes"][k] for k in ("inset", "low", "high", "pitch")}, **{k: c[k] for k in ("pair", "bottom", "files", "h", "t", "w")}}
    # Packed for size (the page unpacks it on load, unpackPlacements in template.html): each part's file path and each
    # part's and bolt's matrix go in a table once, by index; whole numbers lose their ".0". About half the bytes.
    paths, mats = {}, {}
    num = lambda x: int(x) if isinstance(x, float) and x.is_integer() else x
    def mat(m):
        key = json.dumps([num(x) for x in m], separators=(",", ":"))
        return mats.setdefault(key, len(mats))
    def pack(entry):
        for q in entry.get("parts", []):
            q[0] = paths.setdefault(q[0], len(paths)); q[3] = mat(q[3])
        for b in entry.get("hardware", []):
            b[2] = mat(b[2])
    for u in place["units"].values():
        pack(u)
        for l in u.get("layouts", {}).values(): pack(l)
    place["paths"] = list(paths); place["mats"] = [json.loads(k) for k in mats]
    catalog += "window.VAULT_PLACEMENTS=" + json.dumps(place, ensure_ascii=False, separators=(",", ":")) + ";"
# USSA's later deliveries (src/stl-revisions.json, from tools/placements/revisions.py): per first-delivery path, the
# files that replaced it (new name, size) and the matrix that brings each back into the first delivery's coordinates
rf = here / "stl-revisions.json"
if rf.exists():
    rv = json.loads(rf.read_text(encoding="utf-8"))
    keep = lambda r: {k: r[k] for k in ("file", "size", "fix") if k in r}
    catalog += "window.VAULT_REVISIONS=" + json.dumps({p: [keep(r) for r in rs] for p, rs in rv["files"].items()}, ensure_ascii=False, separators=(",", ":")) + ";"
# Filament colours for the filament picker (src/filaments.tsv, from tools/filaments.py; docs/filaments.md): brands,
# lines [brand, material, line], colours [line, code, name, hex or "hex,hex…" for a multicolour filament]
ft = here / "filaments.tsv"
if ft.exists():
    brands, lines, cols = [], {}, []
    for c in (l.split("\t") for l in ft.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")):
        if c[0] not in brands: brands.append(c[0])
        k = (brands.index(c[0]), c[1], c[2])
        if k not in lines: lines[k] = len(lines)
        cols.append([lines[k], c[3], c[4], c[5]])
    catalog += "window.FILAMENTS=" + json.dumps({"brands": brands, "lines": [list(k) for k in lines], "colors": cols}, ensure_ascii=False, separators=(",", ":")) + ";"
# The labels' icons (src/label-icons.json, from tools/label_icons.py): Lucide's, thickened and filled, [id, name, path]
li = here / "label-icons.json"
if li.exists():
    catalog += "window.LABEL_ICONS=" + json.dumps(json.loads(li.read_text(encoding="utf-8"))["icons"], ensure_ascii=False, separators=(",", ":")) + ";"
# The objects for scale of the 3D view (src/scale-objects.json, from tools/scale_objects.mjs): free models, packed; the
# page decodes one only when it is first put in the view
so = here / "scale-objects.json"
if so.exists():
    catalog += "window.SCALE_OBJECTS=" + json.dumps(json.loads(so.read_text(encoding="utf-8"))["objects"], ensure_ascii=False, separators=(",", ":")) + ";"
html = (here / "template.html").read_text(encoding="utf-8")
if public:
    catalog += "window.VAULT_PUBLIC=true;"
    html = re.sub(r'<script type="text/plain" id="py3mf">.*?</script>\n', "", html, flags=re.S)
    html = re.sub(r"const SRC_DEFAULT = '[^']*/", "const SRC_DEFAULT = '", html)
    # The VaultPrint helper and Terminal script only work on the author's Mac (the public template has them removed already)
    html = re.sub(r"  /\*MAC\*/.*?/\*END MAC\*/", "  const macPanel = () => '', bindMac = () => {};", html, flags=re.S)
# What's new (the link under the page's name opens it): src/public/CHANGELOG.md, every date.
# "## " starts a section, "- " is a line of its list, any other line a paragraph (a section's or, before the first
# section, the introduction). The section "About this fork" is the fork's credit to Romy's planner: it gets a frame.
def changelog_html():
    import html as h, hashlib
    intro, days, cur, seen = [], [], None, set()
    # the public repo keeps the changelog at its root, the author's tree in src/public/
    log = here / "public" / "CHANGELOG.md"
    log = log if log.exists() else here.parent / "CHANGELOG.md"
    def inline(text):
        t = h.escape(text.strip(), quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        return re.sub(r"\[(.+?)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    for line in log.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            cur = [line[3:].strip(), []]; days.append(cur)
        elif line.startswith("# ") or not line.strip():
            continue
        elif line.startswith("- "):
            if cur is None: continue
            if not cur[1] or not cur[1][-1].startswith("<ul>"): cur[1].append("<ul></ul>")
            # a dated section's line gets an id, from its bold lead (else its text) and, when two share it, its date:
            # the page's "New since your last visit" window shows the lines this browser hasn't seen (newsIds)
            n = ""
            if re.match(r"\d{4}-\d{2}-\d{2}", cur[0]):
                m = re.match(r"\*\*(.+?)\*\*", line[2:])
                lead = (m.group(1) if m else line[2:]).strip().rstrip(":").strip()
                key = lead if lead not in seen else cur[0][:10] + " " + lead
                seen.add(lead)
                n = f' data-n="{hashlib.sha1(key.encode("utf-8")).hexdigest()[:8]}"'
            cur[1][-1] = cur[1][-1][:-5] + f"<li{n}>{inline(line[2:])}</li></ul>"
        else:
            (cur[1] if cur else intro).append(f"<p>{inline(line)}</p>")
    def day(d):
        about = ' class="about"' if d[0].lower().startswith("about") else ""
        return f'<section{about}><h3>{h.escape(d[0], quote=False)}</h3>{"".join(d[1])}</section>'
    return "".join(intro) + "".join(day(d) for d in days)
# The page's two typefaces (src/fonts/, latin subsets from Fontsource, licences beside them), inlined so the page
# fetches no font: Archivo (one variable file, weight 100-900 and width 62-125 %) and IBM Plex Mono 400/500
def fonts_css():
    import base64
    faces = [("Archivo", "archivo-wdth-wght", "100 900", "62% 125%"),
             ("IBM Plex Mono", "ibm-plex-mono-400", "400", "100%"), ("IBM Plex Mono", "ibm-plex-mono-500", "500", "100%")]
    return "\n".join(f'@font-face {{ font-family: "{fam}"; font-style: normal; font-weight: {w}; font-stretch: {s}; font-display: swap; '
                      f'src: url(data:font/woff2;base64,{base64.b64encode((here / "fonts" / (f + ".woff2")).read_bytes()).decode()}) format("woff2"); }}'
                      for fam, f, w, s in faces)
html = html.replace("/*FONTS*/", fonts_css())
html = html.replace("<!--CHANGELOG-->", changelog_html())
html = html.replace("/*CATALOG*/", catalog).replace("/*RULES*/", (here / "rules.js").read_text(encoding="utf-8"))
pathlib.Path(out).write_text(html, encoding="utf-8", newline="\n")
print(f"{len(rows)} files -> {out} ({len(html) // 1024} KB)")
