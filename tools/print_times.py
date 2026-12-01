"""Print time of every Vault file, for Print's hours (src/print-times.tsv).

usage: python -I tools/print_times.py <ussa.json> [--write]

<ussa.json> is the print data USSA Design publishes on its Vault page (https://www.ussadesign.com/pages/vault,
the "Known print-time subtotal" of its estimator): open the page, then in the browser console
    copy(JSON.stringify(VAULT_PRINT_DATA))
and paste it into a file. It gives, per part family, size and height, the time and grams USSA sliced on a Bambu Lab
H2S with its basic settings ("Source"), a few filled in by USSA from their neighbours ("Estimated") and none for the
lock rails ("Unavailable"). Nothing of it is a mesh: only numbers, as src/stl-measurements.tsv.

This script gives each of those entries its file (the page's own paths, first delivery: src/stl-measurements.tsv),
then estimates the files USSA gives no time for (roofs, bases, wheels, handles, dividers...) from their volume and
size, with a least-squares fit on USSA's "Source" entries. Without --write it prints the fit and what it matched.

src/print-times.tsv columns: path, seconds, grams (USSA's, empty when estimated), source
    u  USSA's figure for that file
    e  estimated here from the file's volume and size (USSA gives none for it)
"""
import json
import pathlib
import re
import sys

here = pathlib.Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith("--")]
write = "--write" in sys.argv
if len(args) != 1:
    sys.exit(__doc__)
data = json.loads(pathlib.Path(args[0]).read_text(encoding="utf-8"))
if data.get("printer") != "Bambu Lab H2S":
    sys.exit("not USSA's print data: printer is " + repr(data.get("printer")))

meas = {}
for line in (here / "src" / "stl-measurements.tsv").read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    p, bx, by, bz, vol, fa, fb, ang = line.split("\t")
    meas[p] = dict(bx=float(bx), by=float(by), bz=float(bz), vol=float(vol))
lower = {p.lower(): p for p in meas}

D, S = "01. DRAWERS/", "02. SUSTAINERS/"
FAM = {"S": "01. S Families", "M": "02. M Families", "L": "03. L Families"}
DXL, SXL = "05. XL Families", "04. XL Families"


def fam(top, f):
    return top + (FAM[f] if f in FAM else (DXL if top == D else SXL)) + "/"


def files(e):
    """The files one entry of USSA's data stands for, and how many of the entry's items one file holds."""
    part, f, d, h = e["part"], e["family"], e["length"], e["height"]
    if part == "Drawer facade":
        return [(D + DXL + "/XL Facade 1F.stl", 1)] if f == "XL" else [(fam(D, f) + f"Facades/{f}{h}F (Turn On Supports).stl", 1)]
    if part == "Sustainer facade":
        if f == "XL":
            return [(S + SXL + "/XL1F Facade.stl", 1)]  # USSA: "XL-1F is shared with drawers" (same figure)
        return [(fam(S, f) + f"Facades/{f}{h}F Facade.stl", 1), (fam(S, f) + f"Facades/{f}{h}F' Facade.stl", 1)]
    if part == "Drawer box":
        # XL6 and XL7 boxes come in two parts: USSA's figure is for the box, shared out by volume below
        return [(fam(D, f) + f"{f}{d}/Boxes/{f}{d} Box {h}F{n}.stl", 1) for n in ("", " Part 1", " Part 2")]
    if part == "Drawer body":
        return [(fam(D, f) + f"{f}{d}/Modules/{f}{d} Module {h}F.stl", 1)]
    if part == "Sustainer body":
        # S and M have one body; L and XL three floors (dividers, flat, sealed), given USSA's one figure each
        return [(fam(S, f) + f"{f}{d}/Modules/{f}{d} {h}F{s} Module{sp}.stl", 1) for s in ("", " Dividers", " Flat", " Sealed") for sp in ("", " ")]
    if part == "Sustainer lid":
        return [(fam(S, f) + f"{f}{d}/{r}/{f}{d}{sp}{n}.stl", 1) for r in ("Roofs", "Roof") for sp in (" ", "  ") for n in ("Roof", "Roof Whole")]
    if part == "Rail 1":
        return [(D + f"07. Universal/Runners/x{d} Runner Slide.stl", 1)]
    if part == "Rail 2":
        return [(D + f"07. Universal/Runners/x{d} Runner Guide.stl", 1)]
    if part == "Drawer lock":
        return [(D + "07. Universal/Key (Turn On Supports).stl", 1)]
    if part == "Lock cap":
        return [(D + "07. Universal/Key Cap.stl", 1)]
    if part == "Spring":
        return [(D + "07. Universal/Springs.stl", 2)]  # one file holds the pair
    return []  # lock rails (no figure), a case's set of accessories (several files: one figure for the set)


ussa = {}
for e in data["parts"]:
    if e["seconds"] is None:
        continue
    found = [(lower[p.lower()], k) for p, k in files(e) if p.lower() in lower]
    parts = [q for q, k in found if re.search(r" Part [12]\.stl$", q)]
    whole = sum(meas[q]["vol"] for q in parts)
    for q, k in found:
        share = meas[q]["vol"] / whole if q in parts else 1
        ussa[q] = (e["seconds"] * k * share, round(e["grams"] * k * share, 2), e["status"] if share == 1 else "Shared")

# The fit, on the files USSA sliced itself: USSA's times run 70 to 90 s per gram, so the time follows the grams the
# page estimates from a file's volume (gramsOf in src/template.html, the same formula), plus its volume and a
# constant. Weighted by 1 / time: the small parts count as much as the big ones.
def grams_of(m):
    s = min(1, m["vol"] / (m["bx"] * m["by"] * m["bz"] or 1))
    return m["vol"] / 1000 * 1.24 * max(0.2, min(0.68, 0.68 - 0.55 * s)) * 0.85


def feats(m):
    return [grams_of(m), m["vol"] / 1000, 1.0]


rows = [([x / s for x in feats(meas[p])], 1.0) for p, (s, g, st) in ussa.items() if st == "Source"]


def lstsq(rows):
    n = len(rows[0][0])
    a = [[sum(r[0][i] * r[0][j] for r in rows) for j in range(n)] for i in range(n)]
    b = [sum(r[0][i] * r[1] for r in rows) for i in range(n)]
    for i in range(n):  # Gauss-Jordan
        piv = max(range(i, n), key=lambda k: abs(a[k][i]))
        a[i], a[piv], b[i], b[piv] = a[piv], a[i], b[piv], b[i]
        for k in range(n):
            if k != i:
                f = a[k][i] / a[i][i]
                a[k] = [x - f * y for x, y in zip(a[k], a[i])]
                b[k] -= f * b[i]
    return [b[i] / a[i][i] for i in range(n)]


coef = lstsq(rows)


def est(m):
    return max(120.0, sum(c * x for c, x in zip(coef, feats(m))))


errs = sorted(abs(est(meas[p]) - s) / s for p, (s, g, st) in ussa.items() if st == "Source")
print(f"USSA entries matched to {len(ussa)} files; fit on {len(rows)}: seconds = "
      f"{coef[0]:.1f} x estimated grams + {coef[1]:.1f} x cm3 + {coef[2]:.0f}")
print(f"fit error on USSA's own files: median {errs[len(errs) // 2] * 100:.0f} %, 90th {errs[int(len(errs) * .9)] * 100:.0f} %")
unmatched = [e["key"] for e in data["parts"] if e["seconds"] is not None and not any(p.lower() in lower for p, k in files(e))]
print("USSA entries with no file here:", ", ".join(unmatched) or "none")

out = ["# Print time per Vault file: USSA's figures (Bambu Lab H2S, basic settings, ussadesign.com/pages/vault) or,",
       "# where USSA gives none, estimated from the file's volume and size (tools/print_times.py).",
       "# path\tseconds\tgrams\tsource (u = USSA, e = estimated)"]
for p in meas:
    if p in ussa:
        s, g, st = ussa[p]
        out.append(f"{p}\t{round(s)}\t{g:g}\tu")
    else:
        out.append(f"{p}\t{round(est(meas[p]) / 60) * 60}\t\te")
if write:
    (here / "src" / "print-times.tsv").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print("wrote src/print-times.tsv:", sum(1 for p in meas if p in ussa), "USSA,", sum(1 for p in meas if p not in ussa), "estimated")
