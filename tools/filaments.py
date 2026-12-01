"""Filament colours for the configurator's filament picker -> src/filaments.tsv

Twelve brands, the PLA, PETG, ABS and ASA lines each sells (the brands VAULTaway's configurator offers; docs/filaments.md
says which lines are left out and why, and how the weekly refresh runs).

Where each part comes from:
- Bambu Lab: the colours on sale, read from its EU store's product pages ("Jade White (10100)"), with their hex from
  Bambu's own table (BambuStudio resources/profiles/BBL/filament/filaments_color_codes.json, the one Bambu Studio and
  the AMS use), matched by the 5-digit colour code. A colour with no code or no hex there is reported, never guessed.
- The eleven others: SpoolmanDB (github.com/Donkie/SpoolmanDB, MIT licence), a community database of each maker's
  filaments with the colour's name as the maker writes it and its hex. Where the maker's store is a Shopify store,
  its public product list (/products.json) says which colours are on sale: a line whose colours are mostly found
  there keeps only those; a line hardly found (names written differently, or a line the store no longer sells) is
  kept whole and reported, never dropped on a guess. A store that can't be read leaves its brand as SpoolmanDB has it.

"On sale" means listed in the store, in stock or not.

usage:
  python -I tools/filaments.py src/filaments.tsv                 fetch everything (needs the stores' hosts)
  python -I tools/filaments.py src/filaments.tsv --bambu FILE    Bambu's store read from FILE (JSON: product handle
                                                                 -> "Name|code;Name|code…"), e.g. saved by a browser
  python -I tools/filaments.py src/filaments.tsv --no-stores     SpoolmanDB and Bambu's table only, no store check

It prints what changed against the file it overwrites and what it couldn't confirm: read it before committing.
"""
import collections, json, re, sys, time, urllib.error, urllib.parse, urllib.request

UA = "Mozilla/5.0 (compatible; 3D Vault Configurator filament list; weekly)"
CODES = "https://raw.githubusercontent.com/bambulab/BambuStudio/master/resources/profiles/BBL/filament/filaments_color_codes.json"
SPOOLMAN = "https://raw.githubusercontent.com/Donkie/SpoolmanDB/main/filaments/{}.json"
BAMBU_STORE = "https://eu.store.bambulab.com/products/"
# Bambu's store pages and the line each one is. Not here on purpose: fibre-filled (CF, GF), TPU, PA, PC, supports,
# PVA, packs and kits. A new page on the store needs a line here (the tool lists the filament pages it doesn't know).
BAMBU_LINES = [
    ("pla-basic-filament", "PLA", "PLA Basic"), ("pla-basic-gradient", "PLA", "PLA Basic Gradient"),
    ("pla-matte", "PLA", "PLA Matte"), ("pla-silk-upgrade", "PLA", "PLA Silk+"),
    ("pla-silk-multi-color", "PLA", "PLA Silk Multi-Color"), ("pla-translucent", "PLA", "PLA Translucent"),
    ("pla-tough-upgrade", "PLA", "PLA Tough+"), ("pla-sparkle", "PLA", "PLA Sparkle"), ("pla-metal", "PLA", "PLA Metal"),
    ("pla-glow", "PLA", "PLA Glow"), ("pla-marble", "PLA", "PLA Marble"), ("pla-galaxy", "PLA", "PLA Galaxy"),
    ("pla-wood", "PLA", "PLA Wood"), ("pla-pure", "PLA", "PLA Pure"), ("pla-palette", "PLA", "PLA Palette"),
    ("pla-aero", "PLA", "PLA Aero"), ("pla-lite", "PLA", "PLA Lite"),
    ("petg-basic", "PETG", "PETG Basic"), ("petg-matte", "PETG", "PETG Matte"), ("petg-hf", "PETG", "PETG HF"),
    ("petg-translucent", "PETG", "PETG Translucent"),
    ("abs-filament", "ABS", "ABS"), ("asa-filament", "ASA", "ASA"), ("asa-aero", "ASA", "ASA Aero"),
]
# Colour options as the store's page data lists them: \"value\":\"Jade White (10100)\",\"newFlag
BAMBU_VALUE = re.compile(r'\\"value\\":\\"([^"\\]+?) ?\((\d{5})\)\\",\\"newFlag')
# The others: name shown, SpoolmanDB file, Shopify store ('' = not a Shopify store: SpoolmanDB as it is)
BRANDS = [
    ("Anycubic", "anycubic", "https://store.anycubic.com"),
    ("Creality", "creality", ""),
    ("Elegoo", "elegoo", "https://us.elegoo.com"),
    ("eSUN", "esun", ""),
    ("Overture", "overture", "https://overture3d.com"),
    ("Polymaker", "polymaker", "https://us.polymaker.com"),
    ("Prusament", "prusament", ""),
    ("QIDI", "qiditech", "https://qidi3d.com"),
    ("Siddament", "siddament", ""),
    ("Snapmaker", "snapmaker", "https://us.snapmaker.com"),
    ("SUNLU", "sunlu", "https://store.sunlu.com"),
]
MATERIALS = {"PLA": "PLA", "PLA+": "PLA", "PETG": "PETG", "ABS": "ABS", "ABS+": "ABS", "ASA": "ASA"}
# Lines left out: not for a Vault's parts (supports, fibre-filled, conductive) or sold as a set of colours in one
SKIP = re.compile(r"support|breakaway|\bcf\b|-cf|\bgf\b|-gf|carbon|magnetite|esd|\bfr\b|\bv0\b", re.I)
# A line name keeps only what the page's plain-word rule lets through (SAFE_STR in src/template.html)
UNSAFE = re.compile(r"[^\w .,:#+\-/()]")
SHOP_MIN = 0.34  # a line whose colours the store lists fewer of than this is kept whole and reported


def get(url, tries=3, where=False):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json,text/html"})
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8")
                return (text, r.geturl()) if where else text
        except urllib.error.HTTPError as e:
            if e.code == 404 or k == tries - 1:
                raise
        except OSError:
            if k == tries - 1:
                raise
        time.sleep(2 + 3 * k)


def hex6(h):
    h = h.strip().lstrip("#")
    return "#" + h[:6].upper() if re.fullmatch(r"[0-9A-Fa-f]{6}([0-9A-Fa-f]{2})?", h) else None


def plain(s):
    s = s.replace("™", "").replace("®", "").replace("–", "-").replace("’", "'")
    return re.sub(r"\s+", " ", UNSAFE.sub("", s)).strip()


def norm(name):
    """A colour's name, for matching store and database: lower case, words only, no "(…)" nor hex code"""
    s = re.sub(r"hex code.*$|\(.*?\)", " ", name.lower())
    s = s.replace("grey", "gray").replace("colour", "color")
    return " ".join(re.findall(r"[a-z0-9]+", s))


# ---------- Bambu Lab ----------
def bambu(store_file, problems, notes):
    by = collections.defaultdict(list)
    for x in json.loads(get(CODES))["data"]:
        by[x["fila_color_code"]].append(x)
    if store_file:
        saved = json.load(open(store_file, encoding="utf-8"))
        pages = {h: [tuple(e.rsplit("|", 1)) for e in v.split(";") if e] for h, v in saved.items()}
    else:
        pages, hosts = {}, set()
        for handle, _, line in BAMBU_LINES:
            try:
                text, at = get(BAMBU_STORE + handle, where=True)
                hosts.add(urllib.parse.urlsplit(at).netloc)
                if at.rstrip("/").split("/")[-1].split("?")[0] != handle:  # sent to another page: not on sale under this name
                    notes.append(f"Bambu Lab {line}: {BAMBU_STORE + handle} leads to {at}, left out")
                    continue
                pages[handle] = list(dict.fromkeys(BAMBU_VALUE.findall(text)))
            except urllib.error.HTTPError as e:
                notes.append(f"Bambu Lab {line}: {e.code} on {BAMBU_STORE + handle} (not on sale under this name now)")
            except OSError as e:
                problems.append(f"Bambu Lab: store unreachable ({e}); the list keeps the colours it had")
                return None
            time.sleep(1)
    if not store_file and hosts - {urllib.parse.urlsplit(BAMBU_STORE).netloc}:
        # Bambu's EU store sends a visitor from elsewhere (a US cloud machine) to its own region's store: same lines
        notes.append(f"Bambu Lab: read on {', '.join(sorted(hosts))} (the EU store sent this machine there)")
    rows = []
    for handle, mat, line in BAMBU_LINES:
        found = pages.get(handle) or []
        if handle in pages and not found:
            notes.append(f"Bambu Lab {line}: no colour on {BAMBU_STORE + handle} (moved to another page, or the layout changed)")
        for name, code in found:
            hit = [x for x in by.get(code, []) if x["fila_type"] == line] or by.get(code, [])
            if not hit:
                problems.append(f"Bambu Lab {line} {name} ({code}): not in Bambu's colour table, left out")
                continue
            hexes = [h for h in (hex6(c) for c in hit[0]["fila_color"]) if h]
            if hexes:
                rows.append(["Bambu Lab", mat, line, code, plain(name), ",".join(hexes)])
    return rows


# ---------- SpoolmanDB, and the stores ----------
def spoolman(brand, file, problems):
    try:
        data = json.loads(get(SPOOLMAN.format(file)))
    except (OSError, ValueError) as e:
        problems.append(f"{brand}: SpoolmanDB unreadable ({e}); the list keeps the colours it had")
        return None
    lines = collections.OrderedDict()
    for f in data["filaments"]:
        mat = MATERIALS.get(f.get("material", "").upper().replace(" ", ""))
        if not mat or SKIP.search(f["name"]) or 1.75 not in f.get("diameters", [1.75]):
            continue
        label = plain(re.sub(r"\{color_name\}|\((NFC|RFID)\)|\bRFID\b|\bNFC\b|\s-\s*$", " ", f["name"]))
        label = re.sub(r"\s+", " ", label).strip(" -")
        if f.get("translucent") and not re.search(r"transl|transp|clear", label, re.I):
            label = (label + " Translucent").strip()
        if f.get("material", "").upper().endswith("+") and "+" not in label:
            label = ("+ " + label).strip()
        line = label if re.search(rf"\b{mat}", label, re.I) else (f"{mat}{label}" if label.startswith("+") else f"{mat} {label}".strip())
        line = line.replace("PLA+ +", "PLA+")
        for c in f["colors"]:
            h = c.get("hex") or (c.get("hexes") or [None])[0]
            hexes = [x for x in (hex6(v) for v in ([c["hex"]] if c.get("hex") else c.get("hexes") or [])) if x]
            if not h or not hexes:
                continue
            name = plain(c["name"])
            lines.setdefault((mat, line), {}).setdefault(name.lower(), [brand, mat, line, "", name, ",".join(hexes)])
    return lines


def shopify(host, problems, brand):
    """The colours a Shopify store lists, per material: {material: {normalised name}}"""
    seen = collections.defaultdict(set)
    try:
        for page in range(1, 20):
            products = json.loads(get(f"{host}/products.json?limit=250&page={page}"))["products"]
            if not products:
                break
            for p in products:
                t = p["title"]
                if SKIP.search(t) or re.search(r"bundle|pack\b|set\b|kit\b|sample|resin", t, re.I):
                    continue
                mats = [m for m in ("PETG", "PLA", "ABS", "ASA") if re.search(rf"\b{m}", t, re.I)]
                if len(mats) != 1:
                    continue
                for o in p.get("options", []):
                    if re.search(r"colou?r", o.get("name", ""), re.I):
                        for v in o.get("values", []):
                            n = norm(v)
                            seen[mats[0]].add(n)
                            # "Matte Charcoal Black", "Silk Gold", "Easy Red": the line's word first, often
                            w = n.split(" ", 1)
                            if len(w) == 2:
                                seen[mats[0]].add(w[1])
            time.sleep(1)
    except (OSError, ValueError, KeyError) as e:
        problems.append(f"{brand}: store unreadable ({e}); SpoolmanDB's colours kept as they are")
        return None
    return seen


def main(out, bambu_file=None, stores=True):
    sys.stdout.reconfigure(encoding="utf-8")
    problems, notes, rows = [], [], []
    old = []
    try:
        old = [l.rstrip("\n").split("\t") for l in open(out, encoding="utf-8") if l.strip() and not l.startswith("#")]
    except FileNotFoundError:
        pass
    keep_old = lambda brand: [r for r in old if r[0] == brand]

    b = bambu(bambu_file, problems, notes) if (stores or bambu_file) else None
    if b is None and not (stores or bambu_file):
        notes.append("Bambu Lab: store not read (--no-stores): the list keeps the colours it had")
    rows += b if b else keep_old("Bambu Lab")

    for brand, file, host in BRANDS:
        lines = spoolman(brand, file, problems)
        if lines is None:
            rows += keep_old(brand)
            continue
        shop = shopify(host, problems, brand) if (stores and host) else None
        for (mat, line), cols in lines.items():
            if shop is not None:
                have = shop.get(mat, set())
                ok = [r for r in cols.values() if norm(r[4]) in have or norm(re.sub(rf"^{re.escape(line)}\s*", "", r[4], flags=re.I)) in have]
                if len(ok) >= SHOP_MIN * len(cols):
                    gone = [r[4] for r in cols.values() if r not in ok]
                    if gone:
                        notes.append(f"{brand} {line}: not on its store now, left out: {', '.join(gone)}")
                    rows += ok
                    continue
                notes.append(f"{brand} {line}: {len(ok)} of {len(cols)} colours found on its store, kept whole (names may differ)")
            rows += list(cols.values())
        print(f"{brand}: {sum(len(c) for c in lines.values())} colours in {len(lines)} lines" + ("" if shop is None else ", checked on its store"))
        time.sleep(0.5)

    # The same colour twice in a line (a database that lists one colour under two products): the first one
    uniq, seen = [], set()
    for r in rows:
        k = (r[0], r[2], r[4].lower())
        if k not in seen:
            seen.add(k)
            uniq.append(r)
    if old and len(uniq) < 0.75 * len(old):
        print(f"! {len(uniq)} colours against {len(old)} in {out}: more than a quarter gone at once, {out} left as it was")
        for p in problems + notes:
            print("  ", p)
        sys.exit(2)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Filament colours for the filament picker, made by tools/filaments.py (docs/filaments.md): Bambu Lab's on\n"
                "# sale in its EU store with the hex from Bambu's own table; the other brands' from SpoolmanDB (MIT licence),\n"
                "# checked against their Shopify stores where they have one.\n"
                "# brand\tmaterial\tline\tcode\tname\thex (several for a multicolour filament)\n")
        f.writelines("\t".join(r) + "\n" for r in uniq)
    key = lambda r: (r[0], r[2], r[4])
    was, now = {key(r) for r in old}, {key(r) for r in uniq}
    print(f"{len(uniq)} colours, {len({(r[0], r[2]) for r in uniq})} lines -> {out}")
    print(f"  {len(now - was)} new, {len(was - now)} gone since the last list")
    for k in sorted(now - was)[:60]:
        print("  +", " · ".join(k))
    for k in sorted(was - now)[:60]:
        print("  -", " · ".join(k))
    for p in problems:
        print("  !", p)
    for n in notes:
        print("  ·", n)


if __name__ == "__main__":
    a = sys.argv[1:]
    bf = a[a.index("--bambu") + 1] if "--bambu" in a else None
    main(a[0], bf, "--no-stores" not in a)
