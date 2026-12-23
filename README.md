# 3D Vault Configurator for Vault by USSA

A free, unofficial, fan-made 3D configurator for [Vault by USSA](https://www.ussadesign.com/products/vault), the 3D-printable modular storage system. This is a fork of [Romy Macasieb's Vault Print Planner](https://github.com/rmacasieb/vault-print-planner) ([vault.romy.io](https://vault.romy.io)), named 3D Vault Configurator since 2026-11-23, that adds a 3D view of your stacks, colours, several drawers per module and a redesigned page. Everything it changes is listed in **[Differences from the original planner](docs/differences-from-upstream.md)**.

Open it at **https://doooools.github.io/vault-print-planner/** (nothing to install).

**Video walkthrough, in French:** a tour of the whole configurator (then named Vault Print Planner), from Design to Assemble, [on YouTube](https://www.youtube.com/watch?v=bfZt8lSKntk).

<a href="https://www.youtube.com/watch?v=bfZt8lSKntk"><img src="https://img.youtube.com/vi/bfZt8lSKntk/hqdefault.jpg" width="480" alt="Video walkthrough of the configurator, in French, on YouTube"></a>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/design-dark.png">
  <img src="docs/images/design.png" alt="The Design step: a stack of drawers with coloured fronts in the 3D view, one drawer open, the selected level's settings on the right">
</picture>

<sub>A six-level L7 stack with coloured fronts, its blue drawer open, drawn by the page from a Vault download on the maintainer's computer. The repository holds these screenshots only, never the files.</sub>

Design your stacks and the configurator tells you exactly which STL files to print and how many. It checks every part against your printer's bed, packs the parts onto plates, and makes a Bambu Studio project with one plate per tab (or plate files for other slicers).

> This project is not made, endorsed or supported by USSA. It contains no Vault files: it works only with your own copy of the Vault STL download, [bought from USSA](https://www.ussadesign.com/products/vault). Vault, its designs and its files belong to USSA.

## What it does

1. **Design:** build stacks level by level: drawers or top-opening cases, S to XL, L² and two modules side by side, 1F to 4F, several drawers in one 2F or 4F module, locks, interiors, roofs, a base with wheels, a foot bar or casters, handles. Start from a template or a blank stack.
   - **3D view** of the stack, made from your own Vault files: every part where the assembled unit puts it, with its bolts. Turn it, spread the units apart, hide the roof. A **double-click** opens a drawer (its key turns, the racks slide) or a case (latches, then the lid, with the roof on it). **Ctrl** + click (Cmd on a Mac) and **Shift** + click select several levels, and the panel then sets what they share all at once. Press **?** for the keyboard shortcuts: arrows to pick a level, **O** to open its drawer, **D** to copy it, and more.
   - **Colors:** the Paint tool gives each kind of part (shells, fronts, boxes, latches, labels…) a filament, for the whole stack or for one module, from your filaments or Bambu Lab's PLA and PETG colours.

   ![The Paint tool: a brush bar with the stack's filaments under the 3D view, and the colors by kind of part on the right](docs/images/paint.png)

2. **Print:** pick the stacks to print. Parts are packed onto plates by colour, under one 1 kg spool each, kept apart when they need supports. Press **Download the Bambu Studio project**: one `.3mf` with every plate as its own tab, with supports, walls and brims already set where the parts need them. Other printers get a zip with one `.3mf` per plate, or STL folders.

   ![The Print step: plates grouped by colour, the selected plate drawn on the right with its parts](docs/images/print.png)

3. **Hardware:** one shopping list for the whole build, each bolt with its head shape, a tick when bought, copy or CSV.

   ![The Hardware step: bolts grouped by kind, each with its head shape, what it holds and a store link](docs/images/hardware.png)

4. **Assemble:** a checklist that follows USSA's manuals, stack by stack.

Save a design to a file and open it again later (Chrome and Edge save it straight into your Vault folder, next to the part files).

## Your files stay on your computer

The page runs entirely in your browser. It reads the part files from your Vault folder on your own computer and never uploads them. Your stacks, colours and progress are saved in your browser; simplified 3D parts are cached there too. The 3D view loads three.js and meshoptimizer from jsDelivr when you open it; nothing else is fetched.

## Requirements

- The Vault STL download, release **261021** (folder `261021_VAULT_USSA_S`). Other releases may rename files: the configurator matches names loosely and tells you which parts it can't find.
- A desktop browser:

  | | Chrome, Edge (and other Chromium browsers) | Firefox, Safari |
  |---|---|---|
  | Open the Vault folder | Remembered between visits | Asked each visit (folder upload) |
  | 3D view, Print files | Yes | Yes |
  | Save a design | Into the Vault folder, or anywhere | Downloaded |
  | Open a design | File picker, starting in the Vault folder | File picker |

- Bambu Studio projects come with settings for the P1S, P2S, X1C, X2D, P1P, A1, A1 mini, A2L, H2S, H2D, H2D Pro, H2C and H3C (0.4 mm nozzle, 0.20 mm Standard, PLA Basic; dual-nozzle printers use the left nozzle). Other printers get bed-fit checks, plate plans and plate files.

Linux, macOS and Windows all work: file names are matched without regard to case, Unicode form or folder separators, and the files macOS adds to a copied folder (`__MACOSX`, `._name`) are ignored.

## Changing it

The page is one HTML file, `index.html`, built from `src/` (Python 3, no dependencies):

```bash
python3 src/build.py --public src/stl-measurements.tsv index.html previews/index.tsv
```

| File | What it holds |
|---|---|
| `src/rules.js` | Which files and how many each unit needs, and its bolts |
| `src/template.html` | The page itself |
| `src/stl-measurements.tsv` | Footprint, height, volume and export angle of every STL, measured from the files |
| `src/stl-placements.json` | Where each part goes in an assembled unit, for the 3D view (numbers only, made with `tools/placements/`) |
| `src/bambu-settings/<printer>.json` | The full project settings Bambu Studio saves for each printer |
| `src/filaments.tsv`, `src/printer-beds.tsv` | Twelve brands' filament colours (`tools/filaments.py`, refreshed every week: `docs/filaments.md`); bed sizes from OrcaSlicer's printer profiles |
| `previews/` | Small pictures of every part, listed in `previews/index.tsv` |

`node src/validate.js <file with one STL path per line>` checks every unit's files against a list of the download's files. `python3 tools/check.py` (Python 3 and Node.js) runs the checks every pull request gets on GitHub: `index.html` is the build of `src/`, `validate.js` finds no problem, the page's scripts parse, and no mesh file is in the repository. `tools/placements/README.md` explains how the 3D placements are measured and regenerated (Blender).

## Credits and license

The original planner, Vault Print Planner, is [Romy Macasieb's](https://github.com/rmacasieb/vault-print-planner); this fork, 3D Vault Configurator, is maintained by [Dols](https://github.com/doooools/vault-print-planner). The code is MIT licensed (see `LICENSE`). Vault, its designs and its STL files belong to USSA and are not covered by this license.
