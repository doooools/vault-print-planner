# The filament catalogue

Issue #121 (Dols, 2026-12-01): every filament Bambu Lab sells, and the other brands' too, as VAULTaway's configurator
offers them, kept up to date every week.

## What the picker offers

"Add a filament" (Paint), "Change color…" (the 3D view's Selected card) and the part preview open one picker
(`filamentPicker`). Its catalogue: a brand (a list, "All brands" first; the last one picked is kept in localStorage
`filBrand`, and the picker opens on the brand of the colour in use), a search field (name, line, code; with "All brands"
the brand too), the materials as pills (All, PLA, PETG, ABS, ASA: the ones the brand has), the brand's lines as pills
(under a material, "PLA Matte" shows as "Matte"), then the swatches by shade. A multicolour filament shows its colours
side by side. Right-click a swatch: "Pick this color", "Show only <brand> <line>".

A colour picked joins the tray as before. Bambu Lab's keep what they always kept (`code`, `line` "PLA Basic"); the
others keep `ref` (brand:line:name, how the tray finds it again), `line` with their brand ("Polymaker PLA PolyLite")
and `mat`. The Bambu Studio project still gives every colour filament 1's PLA settings: Paint's panel says which
materials need their own profile in Bambu Studio (it said so for PETG only).

## Where the colours come from

`tools/filaments.py` writes `src/filaments.tsv` (brand, material, line, code, name, hex); `build.py` embeds it as
`window.FILAMENTS` (about 60 KB: 1,751 colours in 145 lines on 2026-12-01).

- **Bambu Lab:** the colours on sale in its EU store (eu.store.bambulab.com, one page per line, "Jade White (10100)"),
  their hex from Bambu's own table (BambuStudio `filaments_color_codes.json`, the one Bambu Studio and the AMS use),
  matched by colour code. As `tools/bambu_colors.py` did for PLA and PETG Basic / Matte, now for every PLA, PETG, ABS
  and ASA line on the store (23 lines, 209 colours on 2026-12-01). The EU store sends a visitor from elsewhere to its own
  region's store: from the cloud (a US machine) the tool reads us.store.bambulab.com, same pages and codes, and says
  so. A page that is gone (PLA Lite) or leads to another one is left out.
- **Anycubic, Creality, Elegoo, eSUN, Overture, Polymaker, Prusament, QIDI, Siddament, Snapmaker, SUNLU:**
  [SpoolmanDB](https://github.com/Donkie/SpoolmanDB) (MIT licence), a community database of each maker's filaments with
  the colour as the maker names it and its hex. Most makers publish no hex of their own: SpoolmanDB is the closest
  public source. Where the maker's store is a Shopify store (Anycubic, Elegoo, Overture, Polymaker, QIDI, Snapmaker,
  SUNLU), its public product list (`/products.json`) says which colours are on sale: a line whose colours are mostly
  there (a third at least) keeps only those, a line hardly found (names written differently, or no longer sold there)
  is kept whole and reported. First run, 2026-12-01: most lines 90 to 100 % found, 44 colours left out (11 of
  Overture's Matte PLA, SUNLU's "Pri-" colours…), Polymaker CosPLA and SUNLU's High Speed Marble (not found) kept whole. Creality, eSUN, Prusament
  and Siddament have no such list: SpoolmanDB as it is.
- **On sale** means listed in the store, in stock or not.

Left out on purpose: supports, fibre-filled (CF, GF), conductive and flame-retardant lines (not for a Vault's parts),
2.85 mm only, TPU, PA, PC (the configurator's TPU is fixed for the tires). Brands: VAULTaway's twelve; another one is a
line in `BRANDS` if SpoolmanDB has it.

## The weekly refresh

A scheduled task of the project, "Filaments du configurateur" (Mondays, 6:23 Paris), starts a new thread, which
runs in the project's cloud environment ("Default"): its network allows the stores above (eu. and us.store.bambulab.com,
us.polymaker.com, shop.polymaker.com, us.elegoo.com, store.sunlu.com, overture3d.com, store.anycubic.com, qidi3d.com,
us.snapmaker.com; added 2026-12-01 with Dols's approval). A store whose host is missing is left as it is and reported. It runs `python -I tools/filaments.py src/filaments.tsv`, rebuilds, runs `tools/check.py` and, when the
list changed, opens a pull request into `preprod` (merged by `merge-preprod.yml` once green) with what came and went.
It changes nothing when a source can't be read (that brand keeps its colours) or when the list would lose more than
a quarter of its colours at once: it reports instead.

Run it by hand: `python -I tools/filaments.py src/filaments.tsv` (stores reachable), `--no-stores` (SpoolmanDB and
Bambu's table only; Bambu keeps its colours), `--bambu FILE` (Bambu's store saved from a browser, JSON: handle →
"Name|code;…").

The stores are read once a week, a few pages each, with a user agent that names the tool; nothing is bought and no
block is worked around. A store that refuses is left as it is and said in the report.
