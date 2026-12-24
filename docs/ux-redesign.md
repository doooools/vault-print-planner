# UX redesign brief

Mockups (interactive, press Play): private link, in `CLAUDE.local.md` (not committed).
Approved by the user on 2026-11-11. Talk to the user in French. Work on `feat/3d-stack-viewer` or a branch off it; commit only when asked.

This brief replaces the UI described in steps 2 and 3 of `docs/colors-3d-redesign.md` (Colors panel, 3D toolbar). Step 1 of that brief (the single filament picker) stays valid as the "Add a filament" catalogue.

## Artboards

| Artboard | File in the canvas | What it shows |
|---|---|---|
| 0 · First launch | `Start.dc.html` | Printer, Vault folder, first stack |
| 1 · Design | `Main.dc.html` | Stacks rail, stack view, inspector of the selected level |
| 1b · Design, Paint tool | `Colors.dc.html` | Filaments as brushes, part list, catalogue |
| 1c · Design, footprint and wide levels | `Wide.dc.html` | Footprint strip, "Across the width" |
| 1d · Design, loose parts | `Loose.dc.html` | Parts outside any stack |
| 2 · Print | `Print.dc.html` | Plate sheet with nesting, selected plate, Printed group |
| 2b · Print, plate options and export states | `PrintStates.dc.html` | Options menu, other printers, folder and fit errors |
| 3 · Hardware | `Hardware.dc.html` | One shopping list |
| 4 · Assemble | `Assemble.dc.html` | One section at a time, cases included |
| Dark variants | `*Dark.dc.html` | The same screens with the dark tokens |

In the mockups the stack is a flat CSS drawing. It stands in for the real three.js view (`open3d`, `v3sync`): keep the real view, with the behaviours below.
Figures in the mockups (plates, grams, hardware, steps, nesting) were read from the current page for two presets, "Rolling tool cart" and "Small-parts stack", on a P1S.

## Problems with what is there now (src/template.html)

- Step 1 holds two objects: a draft unit in the settings column (`c`, `renderUnit`, `renderControls`) and the stacks further down. Hence the destination menu (`currentDest`), the ghost in 3D (`v.ghost`), the "Preview" toggle and the "Won't sit on…" errors (`stackProblem`, `stackMatch`).
- Step 1 is one page of about 6,700 px with ten blocks, and 148 visible controls before anything is built.
- Colours expose the Bambu project's logic: a role × N slot matrix, slots numbered 1, 3, 4. Step 2 has its own plate colour modes (`plateColors`) on top.
- The shopping list sits under all the plates in step 2 (`hwTable` at the end of `renderPrint`); step 3 has no consolidated list.
- Step 2 mixes progress, plate settings, export and a wall of open plate cards.
- The Vault folder is asked for in three places; the header still carries upstream's links.

## Target model

A **stack** owns what is the same for all its levels or exists once:
- footprint: width (S, M, L, XL) and depth (x3 to x7);
- roof, and the top handle of a grid roof;
- base, wheels, foot bar, pull-out handle, stationary handle.

A **level** is what sits across the width at one height:
- on S and M: one module;
- on L: one L module, or one L² module (one shell, two drawers side by side), or two S modules side by side;
- on XL: one XL module (1F only), or one XL² module (1F only, an S and an M drawer in one shell), or an S and an M module side by side.

A **module** has: type (drawer or case), shell height (1F, 2F, 4F), the drawers inside it (see "Drawers per module"), and its options (inside, lock, geared rails, print aid, wall mount, pegboard). Options apply to every drawer of the module.

Storage can stay `towers[].levels[][]`:
- the footprint setter writes `w` and `d` on every unit of the stack;
- the roof stays on the top unit as today (`roofOf`), but is edited in the stack's settings and follows when levels are reordered;
- a unit gains a list of drawer heights, top to bottom, that add up to its shell height. A missing list means one drawer of the shell's height.

There is no draft unit any more. Remove `currentDest`, the Add destination menu, the ghost and the "Preview" toggle. `stackProblem` and `stackMatch` become unnecessary for width and depth, since a stack cannot hold mixed footprints.

## Decisions taken with the user

- **Saved builds**: convert automatically on first load (roof and footprint to the stack, one drawer per module). Keep stacks, colours, printed plates and plate numbers.
- **Backbones**: ticking a handle adds a backbone to every 1F and 2F module of the stack. Backbones do not exist in 4F: show an alert on the stack naming the 4F module that has none.
- **Sizes that do not fit the printer**: never offered. On a P1S this leaves S and M in x3 to x5 (today the page flags L, L², XL, XL², x6 and x7 there). A level added before a change of printer may stop fitting: keep it, and show the alert drawn in `PrintStates.dc.html` and on the level. The "Only show what fits" switch (`onlyFits`) goes away.
- **Plate colour modes** of step 2 (`plateColors`: "Like the renders", "Big & small", "One color"): removed. Plates always follow the colours of Design. "Two-tone" and "One color" remain as colour presets (`applyColorPreset`).
- **Painting a role "everywhere"** clears the per-module colours for that role.
- **Colour exceptions** are per module, not per drawer: in a module with several drawers, all fronts change together.
- **Theme**: follows the system setting (`prefers-color-scheme`) until the header's Light / Dark buttons are used;
  then the theme picked stays, saved in the browser (changed 2026-11-14 at the user's request; it was "No switch").
- **Phones**: not a target. Do not spend time on touch layouts.
- **Name** (Dols, 2026-11-23): **3D Vault Configurator**, in title case, in the tab's title and the header (the
  preprod keeps its "Preprod · " prefix). Page text says "the configurator" for this page; "planner" only for Romy's
  original ("Romy's planner", "the original planner").
- **Branding**: one credit line "A fork of Romy's Vault Print Planner" linking to the original. Remove the Ko-fi and YouTube buttons. The store links must stop being upstream's affiliate links (see "Open points"); the "As an Amazon Associate…" line goes with them. (Changed 2026-11-13 at the user's request: Amazon.com links are upstream's affiliate links again, other stores take the fork's own tags; see CLAUDE.md.)
- **Opening drawers and cases**: no "Drawers" tool. A double-click on a drawer or a case opens or closes it, in both tools, and so do O and the level's menu. A plain click selects (Select tool) or paints (Paint tool). (Ctrl / Shift / Cmd + click opened them until 2026-11-14; they now select several levels, see "Several levels selected".)
- **Several levels selected** (Dols, 2026-11-14): with Select, Ctrl + click (Cmd on a Mac) on a level in the 3D view adds it to the selection or takes it out, Shift + click selects the levels from the anchor (the last one clicked alone or with Ctrl) to it, Ctrl + Shift + click adds that range. Levels of the stack shown only (the view shows one stack). In Paint a click with Ctrl or Shift paints as a plain one. Each selected level is outlined in the view. The panel (`multiInspector`) says "3 levels of 5 selected", "Levels 1, 3 and 4", the modules, parts and grams together, the levels as small buttons (top first; one picks that level alone) and one line on what it does; then only the settings every module of every selected level has (Module: across the width, type, height; Inside or Drawers: the layout, inside, cut-outs, divider height, at a wall, lock, geared rails for drawers, every drawer of a module holding several; body style and floor for cases; Back: wall mount, pegboard, backbone), each offering only the options every one of them can take. Drawers mixed with cases share the Module and Back sections only. A setting set differently on them has no button pressed and a grey "Mixed" pill beside its name (the fold's summary says "mixed heights", "mixed locks"…). A change goes to every module of every selected level at once and says so with "Undo" ("Lock: Key lock, levels 1, 3 and 4 · Undo"): one Undo takes it all back. Labels (Dols, 2026-11-15): a folded "Labels" section, after Inside, with one "Text" field "on all N fronts" (every front of the levels selected: each drawer of a module holding several, each module of a pair). It shows the text when they all read the same; else it is empty, says "Mixed" and its placeholder reads "Mixed: type to give them all one text" (the fold's line: "1 of 4 named, mixed"). Typing draws it on every front in the view; leaving the field (or Enter) saves it with "Label “M6 bolts” on 4 fronts, levels 1, 2, 3 and 4 · Undo"; typed then wiped out, it clears them all ("Labels cleared…"); Esc puts each front's own text back. A module holding several drawers gets the text on each, and a line says to set them up one level at a time to name them apart. Since 2026-12-01 it has the two lines and the icon of the one-level panel, each "Mixed" on its own (typing a second line gives every front that second line and keeps their first lines; an icon picked goes on every front), and "Number them, paste a list" folded under it, in reading order, to name the fronts apart. The font, letter height and relief (`labelLook`, for the whole project) sit under it as in the one-level panel. What is set per drawer box or per module (divider plans, the drawer tabs, one side of a pair) stays in the one-level panel, as the panel's line says; copies made with D, Shift + D or Ctrl/Cmd + V keep their labels, as one level's do. The "⋯" and a right-click on one of the selected levels open their menu: Open / Close their drawers and cases (O), Add copies of the N above (D) / below (Shift + D: the copies are then selected), Copy N levels, Paste above the top one, Move up / down (each one step, Alt + ↑ ↓), Remove N levels (one click, Delete, "Levels 1, 3 and 4 removed · Undo"). Ctrl/Cmd + C copies them all and Ctrl/Cmd + V pastes them all, the pasted levels then selected. A plain click, ↑ ↓, Esc, the level panel's buttons or another stack go back to one level (or none). Not kept over a reload.

## Drawers per module

Today `drawerInsert` (rules.js) adds one box and one front of the module's height. The redesign lets a shell hold several drawers:
- 2F shell: one 2F drawer, or two 1F;
- 4F shell: one 4F, two 2F, four 1F, or one 2F with two 1F (the 2F at the top, in the middle or at the bottom).

What USSA's manuals say (folder `261021_VAULT_USSA_S`):
- Drawer Assembly 4/8: geared rails go "into a box", and "you should use them for extra locking force, or if you are using more than one box per 2F or 4F module". So several boxes per module is supported, rails are one pair per box, and they should default to on when a module holds more than one drawer.
- Drawer Assembly 8/8: the latch is pushed into the underside of the module. Count it per module (S and M one, L and XL two, as measured), whatever the number of drawers. Today it is counted inside `drawerInsert`, per insert: move it.
- Instructions Manual, "S, M, L, XL – 50 Size Variants": "no 3F to avoid gaps, everything divides by 2". The mixed layouts (2F + 1F + 1F) are not shown anywhere: mark them `inferred`, like the L² contents.

Counts that follow:
- per module, unchanged: shell, runner guides, runner slides and stoppers (already a pair per 48 mm level), latch;
- per drawer: box and front of the drawer's height, key lock and key cap (or hidden key), springs, label, front bolts and facade caps from `frontBolts(w, h)`, geared rails, interior.

`validate.js` must cover the new layouts. The 3D view needs placements for a 1F or 2F box at each level of a taller shell: `stl-placements.json` has none. The user chose to **measure them with the Blender tooling** (`tools/placements/`) before the feature is switched on, not to compute offsets.

## Screens

### Header (all screens)
Logo and name, the four steps (Design, Print, Hardware, Assemble), then "File", the Light / Dark buttons, the printer (name and bed size, opens the printer picker with the custom bed fields of `renderPrinter`; with several printers "3 × H2C + P1S" and "4 printers", see "Several printers" under Print), the Vault folder (file count when connected, "Choose…" when not) and "Support me" (Ko-fi; the cup alone from 1240 to 1599 px). The folder is asked for here and in the first launch only: remove `renderFolderHero`, `unitFolderBar` and step 2's folder row.
One row from 1420 px, so at 1440 (UX audit A10, 2026-11-14); below, the buttons go on a second row. Under the name, small links: "What's new" and "Report a bug or an idea" (Dols, 2026-11-14: back at the top after session 8 had put them in the footer), "Shortcuts", and "About" (Dols, 2026-11-15). They are not file actions, so they stay out of "File", and as a second line under the name they take no width of their own on the row (12 px, no wider than the name). The fork's credit to Romy's planner is the first section of What's new, "About this fork" (framed): who made the original, its link and its MIT licence, what the fork adds, and that Amazon.com links stay Romy's affiliate links. The page has no footer any more (Dols, 2026-11-15: "toute la partie du bas est gênante"): its four notices are in the "About" window, opened by the last link under the name, in this order: Not affiliated with USSA, Store links (who earns from which Amazon store, naming Romy's original planner), Visit count (what GoatCounter gets, and "Don't count this browser"), Where the numbers come from. Hardware keeps its own one-line disclosure under the store picker, where the affiliate links are. The page's source starts with the upstream MIT notice.
- **File** (UX audit A9, session 8): a menu on every step, the same `role="menu"` list as the 3D view's. Its head: "Design file", the file's name (the last one saved or opened, "Not saved to a file yet" before), and how it stands: "Kept in this browser. The file has every change." / "… The file is 3 changes behind." Then Save (where it goes on the right: "in the Vault folder", "to downloads"), Save as…, Open…. The file is the whole project (Dols, 2026-11-15): the design, the printer, Print's options, stacks left out and progress, the label look, Hardware's ticks and stacks left out, Assemble's steps, the step and selection shown; opening it puts all of that back (a file saved before only the design, progress here kept). The person's own settings stay out: theme, store, Vault folder, visit count. The head's "The file has every change" compares all of it, progress included. Save as… (Dols, 2026-12-24) first opens a window, "Save as": the stacks that go in (toggle buttons, dark = in the file, all at first, "All" / "Only the one shown", loose parts as one more) and what goes in, "Whole project" or "Design only" (what a share link holds: whoever opens it keeps their printers and starts with nothing printed). Some stacks with the whole project: the parts printed go in as far as those stacks use them, and their plates are laid out again where the file is opened. A file holding less than the whole project is a copy: it never becomes the file the head names. Then "Save…" opens the browser's save window (Chrome, Edge), started in the Vault folder; a browser without one gets a name prompt, then the download. A save window that won't open, or a file that can't be written, never ends in a silent download: the toast says why ("Saved X to your downloads: the browser didn't open its save window (…)"). Under a line, "Export the stack as STL" and "Export the stack as GLB, with colors" (the 3D export, below). Design's rail no longer has a "Design file" group; the first launch keeps "Open a saved design…".
- **Tab counters** (UX audit A10): none on Design; Print in % printed; Hardware "11 to buy" (lines not ticked, following Hardware's rail); Assemble in % assembled.

### 0 · First launch
Shown when there is no stack. Three rows: printer, Vault folder (same text and "Later: plan without the files" as today), first stack (empty, or one of the presets of `presetsBlock`, filtered by `presetFits`). Print, Hardware and Assemble are disabled until a stack exists.

### 1 · Design
- Left rail: one card per stack (width letter, name, footprint, level count), "New stack", "Start from a template…", then "Loose parts", an entry like the stacks (solid border, "spares, single parts", its part count or "none yet" on the right; UX audit A9). Print's "Already printed" has the same look.
- Centre: the 3D view of the selected stack, always shown. Toolbar: tools "Select" and "Paint", then "Rotate" (a toggle, dark while on: the stack turns slowly, one turn in 24 s, until pressed again; Dols, 2026-11-15), "Spread levels", "Hide roof", "Bolts" (two swatches, raw steel or zinc / stainless, the same setting as Hardware's "Bolt finish") and "?" (how to move the view: drag, scroll, right-drag). Over the view's header: the stack's name as the big title, with a pencil button that turns it into the name field (Enter or leaving the field keeps it, Esc puts it back; UX audit B3); "Add a level on top" (`title` "Adds a level like the top one"); a "Stack settings" button, which opens them and does not toggle (A8). No "Footprint" button nor strip (UX audit A8, B2, 2026-11-14): width and depth are in Stack settings.
- In the view (UX audit 2026-11, session 3): with Select, the level under the pointer is outlined and named beside it ("Level 3 · M5 · 1F drawer", "Click to set it up · right-click for actions"). A right-click on a level (let go less than 5 px from where it was pressed; a right-drag still pans) selects it and opens its menu: Open or Close drawer / case (the drawer under the pointer in a module holding several), Add a level above, Add a level below (copies of the level), Move up, Move down, Remove level (a plain click, then "Level 3 removed · Undo"). A right-click on the background, the roof or the base opens the stack's: Fit the stack in the view, Add a level on top, Stack settings. Under a line: Export as STL, Export as GLB, with colors. Both are `role="menu"` lists (arrow keys, Home, End, Enter, Esc) that close on a click outside, a scroll or the camera moving. The hint under the view is one line: "Click a level to set it up · right-click for its actions · double-click opens a drawer"; the first-visit tip about opening a drawer stays. Double-click keeps opening drawers and cases (Ctrl / Shift + click did too until 2026-11-14: they now select several levels). The hint reads "Click a level to set it up · Ctrl+click for several · right-click for actions · double-click opens a drawer", the label beside a level "Click to set it up · Ctrl+click to select several · right-click for actions".
- **While parts are simplified** (Dols, 2026-11-23): a window over the view, "Making the 3D view lighter", opens as
  soon as a part file is really simplified (after 0.4 s, so a quick one doesn't flash it; never for parts this browser
  already keeps). It opens by itself only once per browser session (Dols, 2026-11-25: sessionStorage, so a reload
  doesn't bring it back; where that storage fails, never by itself): later batches only count in the strip's button,
  which still opens it. An ink ring turns beside the title, then "Simplifying part files: 3 of 13 done. The big ones take a
  while." and a striped bar. It says why ("too many triangles for a browser to turn smoothly… a lighter copy of each
  part, within 0.15 mm of the original") and, framed, that what is printed doesn't change: "Print's plates and downloads
  always use your original STL files, as they are. Only Export from the 3D view takes the lighter copies." Then "This
  browser keeps the copies: next time, these parts show at once." It takes no focus and blocks nothing: the view turns
  meanwhile. Done, it says "Done. The view shows 24k triangles, from 1.8M in your files." for a moment, then flies
  into its button in the strip under the view, beside the triangle count ("Simplifying 3 of 13…" with a small ring
  while it works, "Why simplified?" after), which opens it again; × or Esc tucks it away too. The fold is one stroke of
  about two thirds of a second, gathering speed, with no pause nor slowing down (Dols), and stays visible all the way into the button, which then flashes yellow, even with less motion asked (Dols,
  2026-11-23: "c'est important qu'on voit la page se replier dans son encart").
  In the window, "Parts in the 3D view" (Dols, 2026-11-23: "l'actuel sera super low, ajoute low medium et high (+
  natif)"): five segmented buttons, each with its tolerance under the name: Super low (0.15 mm, at most 150k triangles
  a part: the default, "Super low is recommended" beside the label), Low (0.05 mm, 400k), Medium (0.02 mm, 1M), High
  (0.005 mm, no cap) and Native ("original": every triangle, welded and cleaned, not simplified). This browser's own
  setting (localStorage `meshLevel`; the old `meshFull` = Native), not the project's. Super low, Low and Medium are kept
  in this browser; High and Native are made again at each visit ("At this level the copies are too big to keep").
  Above Super low the text adds that a finer level is closer to the files, turns slower and takes more memory. Native's
  window says "Parts at native resolution", what it costs (a stack can pass 15 million triangles: slower, several GB of
  memory, read again at each visit) and "Reading part files at native resolution: 3 of 13 done.". The strip's button
  reads "Why simplified?" at Super low, "Detail: Medium" at the others, "Native resolution" at Native. Export from the
  3D view takes the parts at the level shown.
- **Share links and codes** (Dols, 2026-11-23, issue #84): the File menu's "Copy a share link", "Copy the share code" (greyed with nothing to share) and "Open a share link or code…" (asks for it with `prompt()`). The link is the page's address with `#d=<code>`; the code holds the stacks, loose parts, colors, Print's plate options and stacks left out, the print settings by part and the label look, compressed (one stack ≈ 800 characters). Never the printer (whoever opens it keeps theirs), nor what is printed, bought or assembled. Copied: a long toast with its length and what it holds. Opened (the link loaded, pasted in the address bar, or the code pasted): it replaces the project, asked first when there is one ("To keep yours, cancel and save it first"), then "Opened the shared design"; the address loses its `#d=…`; the File menu says "Not saved to a file yet". A code cut short: "This share link or code is cut short or damaged: ask for it again, or copy all of it".
- **The stack in 3D, to a file** (Dols, 2026-11-15: renders in Blender): "Export as STL" and "Export as GLB, with colors", at the end of the stack's right-click menu and of the File menu (there "Export the stack as …"). What the view shows, as it stands: drawers and cases open or closed, levels spread or not, the roof hidden or not, the bolts and casters; never the shadow or the outlines. The parts are the ones the view draws, at the level of detail it shows (Super low: 0.15 mm). STL: one solid, in mm, Z up, the floor at 0 and the footprint centred, no colour nor label. GLB: one object per part named after its file, grouped by level (and roof, base, column), one material per colour named after the filament ("Orange #e8742f", "Bolts, grey (zinc-plated or stainless)"), the labels as textured planes, in metres. Both greyed until the parts are in, with the reason as the tooltip ("Choose your Vault folder first: until then the view shows boxes, not the parts", "Wait until every part is in the view"): boxes are never exported. Made in the browser and downloaded; the toast: "Saved Test stack.glb to your downloads (4.1 MB). USSA's parts: for your own renders, not to share." The GLB's `asset.copyright` and the STL's header say the same.
- **Stacks side by side** (Dols, 2026-12-01: "avoir côte à côte dans le viewport plusieurs stacks, avec un mode
  déplacement de stack", then "je veux juste faire un MAJ click ou ctrl click sur un ou plusieurs stack dans le panneau
  de gauche pour les afficher": the toolbar's toggle, its key S and the row of pills under the toolbar went). In the
  rail, Ctrl/Cmd + click on another stack shows it in the 3D view beside the one picked, or takes it out; Shift +
  click shows the stacks from the one picked to it (Ctrl/Cmd + Shift adds them); a plain click picks a stack and shows
  it alone, as before. The stacks shown beside it have a dashed blue border in the rail (the picked one keeps its blue
  fill); their title says what a Ctrl/Cmd + click does. Part of the selection (`dsel.w`): kept over a reload and in
  the design file, not an Undo step. Only in Design (Assemble shows the stack alone). Each stands at its place on the
  floor; a stack with no place yet stands in a row to the right of the others, 20 mm apart, fronts in line. The stack
  picked stays the one every tool, the panel, Spread levels and opening drawers work on, and its footprint is framed
  on the floor in the stack's blue. The others are drawn still (closed, never spread; Hide roof hides theirs too), in
  their own colours, from the same parts (a file is read and simplified once for all of them). With Select, the
  pointer over another stack outlines it and names it ("Click to show this stack · right-click for actions"); a click
  makes it the one picked (the others stay beside it), and the camera stays where it is over the floor. The view is
  then the floor's, so moving any stack never moves the camera. Paint never paints another stack.
  - **The gizmo** (Dols, 2026-12-01: "les disposer différemment dans le viewport à l'aide d'un guizmo"): shown on the
    floor at the middle of the stack picked as soon as other stacks are beside it (with Select and Move, not while
    painting): two arrows (red along the width, blue along the depth) and a green square slide the stack, the green
    arrow lifts it (Dols, 2026-12-01: "le guizmo doit marcher en Z aussi", Z up as in Blender; the two upright squares
    slide and lift at once), a green ring turns it a quarter at a time about its middle (three.js's TransformControls, loaded with the view). A press on it
    never selects what is under it. It snaps against the sides of the stacks nearby and in line with their fronts,
    backs or middles within 40 mm, and never goes into another (pushed out the shorter way); Shift held places it
    freely. Lifted, it snaps onto the top of a stack nearby, level with another's bottom or back on the floor within
    40 mm, and never goes into a stack or under the floor (pushed up or down, the shorter way); a stack lifted above
    another slides over it, and its shadow stays on the floor. The camera never moves.
  - **Move** (a third tool after Select and Paint, shown while other stacks are beside the one picked; key M, Esc back
    to Select): a click on a stack puts the gizmo on it, and a stack can be dragged by itself, snapped the same way.
  - The places are the project's: each stack's `at` (the middle of its footprint in mm, quarter turns, and its height
    when lifted), saved with
    the stacks, in the design file and the share links, undone by Ctrl/Cmd + Z. The first move gives every stack shown
    its place as it stands, so the row doesn't close up behind it. A duplicated or pasted stack takes the next place in
    the row.
  - Menus: another stack's right-click in the view: Show this stack, Fit every stack in the view (Shift + F), Turn it a
    quarter, to the left / to the right (about its middle, pushed out of the others), Set it down on the floor (a stack
    lifted, pushed out of the others there), Put every stack back in a row
    (with "Undo"), Take it out of the view. The stack picked's menu (right-click the background) adds Fit every stack,
    the two turns, Set it down on the floor and Put every stack back in a row. A stack card's menu in the rail has "In the 3D view beside
    <stack picked>" (ticked while shown, Ctrl/Cmd + click).
- **Objects for scale** (Dols, 2026-12-01: "des assets for scale… une chaise, une table, un établi, un mur, un bureau, un
  meuble TV… il faudra évidemment une banane aussi"; "ne génère pas les modèles mais télécharge-les sur des sites ou dans
  des banques open source"; the rival configurators' audit, idea 10). Real objects beside the stack, to judge its size:
  Table, Wall, Desk, TV stand, Steel shelves, Banana (no chair nor workbench for now: Dols, 2026-12-02, after an outdoor
  monobloc, a dining chair and two workbenches that didn't do; a CGTrader workbench was refused, its licence forbids
  shipping the model to the browser). Each is a free model downloaded from an open bank
  (Poly Haven, CC0, at their real size; Kenney's Furniture Kit, CC0, for the wall), simplified to 12 to 2,000 triangles, its colours taken from its own
  textures (`tools/scale_objects.mjs` → `src/scale-objects.json`, about 67 KB for the six, decoded only when first put in
  the view). Credits: About, "Objects for scale"; each object's menu names its model, author and licence.
  - Added from the stack's right-click menu (the view's background, the rail's stack card, the stack's card):
    "Add an object for scale…" opens a second menu with the six (their size as the tooltip) and, when there are any,
    "Remove the N objects for scale" (held, Undo). No button on the toolbar (Dols wants it sober).
  - Where it goes: on the floor to the right of the stack, 15 cm away, fronts in line, past those already there; the
    wall behind the stack; the banana on its top. It is selected and the gizmo goes on it; the camera does not move
    ("Fit the stack in the view", F, now frames the objects too). A toast: "Table added beside <stack>: its gizmo places
    it".
  - Placed with the stacks' gizmo (the same, never a second one): a click on an object puts the gizmo on it (Select or
    Move, the stack alone or beside others), a click anywhere else takes it back off. The arrows and the square slide it,
    snapped within 40 mm against the stack's sides, front and back, the stacks beside it and the other objects (Shift:
    freely); it never goes into a stack (it may go under a desk or a table: objects don't push each other); the green
    arrow lifts it onto a top (a banana on a table, on the stack); the ring turns it a quarter. With Move, an object can
    be dragged by itself. Hover: its outline thickens and the label says "Table · 113 × 71 × 80 cm" and what a click does.
  - A right-click on one: Turn it a quarter, to the left / to the right, Set it down on the floor (lifted only), Add an
    object for scale…, Remove the <object> (held, Undo). The menu's head names its model, author, bank and licence.
  - Kept by the stack (`t.props`: the object, the middle of its footprint in the stack's own frame, its height above the
    floor, quarter turns), so it moves and turns with the stack when stacks stand side by side, is saved with the
    project, the design file and share links, and every change is one Undo step. A duplicated or pasted stack doesn't
    take them. Only in Design (Assemble shows the stack alone); never in the STL / GLB export, nor in Print or Hardware.
  - Drawn in their own colours in all three looks (outlined in Ink like the parts, dotted in Halftone); the stacks shown
    beside the one picked show theirs too, still (a click on one shows that stack).
- The "Paint" tool button carries the stack's filaments as small swatches (up to four, then "+N"; the names in its `title`), so the toolbar says where colours are set (UX audit C7, 2026-11-14).
- Right: the inspector.
  - Both panels are cut into foldable sections (UX audit A7, 2026-11-14): each header gives the section's name and, on the right, what is set in a few words ("Drawer · 1F", "Empty · key lock · geared rails", "nothing on the back", "18 parts · ≈ 570 g"). A section stays open or folded as the user left it, for the page's life.
  - A level selected: position ("Level 3 of 4"), then "Level below" and "Level above" (they move the selection) and "⋯", which opens the level's menu under itself, the same as the right-click (level actions are in that menu, not in the panel's header; "Duplicate" went, "Add a level above" does it). Sections: **Module** (open: "Across the width" on L and XL stacks, type, module height), **Inside** (open; named **Drawers** when the module can hold several: "Drawers in this module" as small diagrams, inside, lock, geared rails, or a case's body and floor), **Back of this module** (folded: wall mount, pegboard, backbone), **Parts and bolts** (folded: the part list and hardware). A new case starts with its floor "Empty" (UX audit X3, decided 2026-11-14).
  - What a module holds (Dols, 2026-12-01): under the level's size, parts and grams, one more muted line, "Inside 130 × 132 × 35 mm · Gridfinity 3 × 3 · 0.6 L" (inside the drawer box or the case, wall to wall, floor to the box's rim or the lid; the cells of its baseplate; litres), "Inside: 3 drawers · 13 L in all" for a module holding several (with "of 130 × 132 × 83 mm" when they are all alike), "Inside: 2 cells…" for a sealed case (no Gridfinity: it takes no baseplate), "Inside the left module…" in a pair. Each drawer's frame opens on "This drawer: …". The stack's header, its settings and the template cards end on "· 27 L inside". Information only: no setting, nothing to click; the pieces of the line never break inside.
  - Labels (Dols, 2026-11-14): a section of its own after **Inside** / **Drawers**, folded at first so it doesn't weigh on the panel (Dols, 2026-11-15): "Label", or "Labels" in a module holding several drawers, with one text field per front ("Text, on the drawer front" / "on the case front", or the drawer's name; placeholder "e.g. M6 bolts", 24 characters). Its summary gives the text in quotes ("“M6 bolts”"), "2 of 3 named", or "None". The text shows on the Label part in the 3D view as it is typed (dark letters on a light label, light on a dark one), replaces a drawer tab's second line, and is named under the level in the view's hover tip. It is saved, as one Undo step, when the field is left or Enter pressed; Esc puts the text back. Under the fields, "For every label in the project" (Dols, 2026-11-15): Font (Sans · Inter, Narrow · Roboto Condensed, Rounded · Nunito, Mono · Roboto Mono, Slab · Roboto Slab, Stencil · Stardos Stencil, in 3 columns), "Letter height, mm" (4 to 8, 6 "recommended"), "Raised text, mm" (None "blank", 0.4, 0.6 "recommended", 0.8, 1), and a note that the text's colour is the Label text filament, painted with a click on a text in the view like any part. Copies of a level (Add a level above / below, copy and paste) keep their labels; "Add a level on top" starts without. A new piece of free text: escaped wherever it is shown.
    Two lines and an icon (Dols, 2026-12-01, from the rival configurators' audit, VAULTaway's labels): each front has two fields, "e.g. M6 bolts" and "Second line, if you want one" (24 characters each; Enter goes to the second, then out), and on their left a square button, "Add icon" (dashed, "+") or the icon chosen. It opens the icons under the fields: "None" then 33 icons from Lucide (lucide.dev, ISC licence, credited in About), the strokes thickened to 2.4 units and filled so they print (`tools/label_icons.py` → `src/label-icons.json`): screws, nuts and bolts, magnets, screwdrivers, wrenches, hammer, drill, gears, measuring, scissors, filament, 3D printer, electronics, chips, cables, plugs, USB, batteries, bulbs, painting, pens, office, tags, keys, boxes, games, medicine, glue, heat, garden, heart, star, warning. On the label (3D view and Print's raised text alike, `labelLayout`): the icon on the left, the lines centred beside it, 80 % of the label's length in all; two lines take capitals of at most a third of the label's height. A text too long for the letter height gets smaller letters, as before, and now says so under its fields, on a pale orange line: "Too long for 6 mm letters: they come out about 4.1 mm tall.", adding "hard to read and to print. Shorten it(, or split it over the two lines)(, or take the icon off)" under 3 mm. The summary, the drawer tab and the view's tip give "“M6 bolts / 20 mm”", or "Screws icon" for an icon alone. With several drawers, a folded line "Number them, paste a list" under the fields holds the tools below for these drawers. A right-click on a front's fields: Add an icon… / Change the icon… / Hide the icons, Take the icon off, Clear this label (held). The icons end with the person's own (a thin line under each) and a dashed "+ Upload SVG…" (Dols, 2026-12-01: "ajoutes une option upload svg pour l'icone"): any SVG file, traced in the page (`svgOutline`: drawn as a picture, its scripts never run, what is drawn on a transparent background, or what differs from its own background, traced at 240 px, simplified, fitted in the icons' box), goes on the label (or on every front selected) and joins the icons, kept in the project with the colours (`colorPrefs.icons`, 30 at most, named after the file): design files, share links, Undo. A file that isn't an SVG, draws nothing or is too detailed says why in a toast, the label unchanged. A right-click on one of them: Put it on the label, Remove it from the project (held, "<name> icon removed · Undo": every label that had it loses it).
  - Number them, paste a list (Dols, 2026-12-01, VAULTaway's "Numéroter" and "Coller une liste"): in Stack settings' folded "Labels" section ("4 of 7 fronts named": every front of the stack, top level first, left module first, each module's drawers top to bottom), in a level holding several drawers and with several levels selected. "Number them": "Before the number" (e.g. A, 8 characters), "From" (1), "From the top" / "From the bottom", "Number the 7 fronts": the number goes on each front's first line (A1, A2…), second lines and icons stay. "Paste a list": one front per line, top to bottom, a | or a tab (cells pasted from a spreadsheet) starting the second line, a blank line leaving that front blank; the button says "Write them on the 7 fronts" or "on the first 3 fronts of 7", the note "2 lines more than there are fronts: left out". "Clear the N labels" (held) empties texts and icons. Each is one Undo ("Fronts numbered, the stack · Undo"). The label look (font, letter height, relief) follows them in Stack settings too.
  - Several drawers in one module (UX audit X4): one tab per drawer ("Top", "2F · dividers", or its label in quotes) over a frame holding what is the drawer's own (label, inside, baseplate and divider settings, lock, geared rails) and, at its foot, "Same settings in every drawer". Under it: "In the frame: this drawer only. Outside it: the whole module." A click on a drawer in the view picks its tab too.
  - The stack selected: name as plain text (it is renamed at the centre) and a button to the top level, then "Duplicate stack" and "Remove stack" (press and hold) under its size, at the top of the panel (Dols, 2026-11-23; they were at its bottom), the stack's alerts (`stackAlerts`) or "Everything in this stack fits together" at the top, each alert that names a level with a "Show level N" link (UX audit B1). Sections: **Size and roof** (open: width and depth as segmented buttons, "For every level. Sizes too big for the <printer> aren't offered.", roof — None, Grid, Table, Bowl, Under-table, Heavyweight where it exists — and the grid roof's carry handle), **Under the stack** (folded: base, wheels, casters, foot bar), **Back of the stack** (folded: the two handles, the handle lock, module connectors). An option that needs another stays in place, greyed, its reason on the right of its name: Wheels and Casters "needs a base" (Casters "not with wheels"), Foot bar "needs wheels", Handle lock "needs the trolley handle", Carry handle "needs the grid roof" (UX audit B4); sizes the printer can't make stay hidden. A new empty stack opens on its settings, like a template (B6).
  - A stack that needs attention shows a dot on its letter badge in the rail.
- With two modules side by side (S + S, S + M) each module is selected and set up on its own; with L² or XL² both drawers share the module's settings.

### 1b · Paint tool
Replaces `colorsPanel`, the brush bar of `v3tools` and the "Selected" card's colour actions. Reworked by UX audit session 5 (2026-11-14, mockups `5-design-paint.png` and `6-details.png` column 3).
- **One rule: the Paint tool shows Colors** in the right panel (C1). Picking a stack in the rail, "Stack settings" or the background menu's "Stack settings" goes back to Select, and the panel then shows what was asked for. There is no "Paint is on in the view · Show the colors" strip any more. While painting, "Stack settings" is not shown pressed.
- **Brush bar** under the stack, in the view (C3): "Brush", one swatch button per filament (its name in `title` and `aria-label`; the brush in use is wider and says its name, without its Bambu line), a dashed "+" that opens the catalogue; on the right "A click paints" and "Whole stack" / "This module only". A click in the view paints the clicked part's role, for the whole stack or only that module (UX audit C2; writes the unit's `cfg.colors`, as `v3owner` decides). A double-click still opens a drawer, to paint its box.
- **Colors panel** (C5): "Colors", the stack's name, one line of help ("Pick a brush under the view, then click a part there or a line here…"), "Start from" (USSA render, Two-tone, One color). Then the roles of `R.ROLES` in foldable groups (`ROLE_GROUPS`: Outside open at first, Inside, Mechanics, Other), each header with the group's colours as swatches and "N part types"; inside, "Paint these N <brush>" and one line per role (a click paints it with the brush). Then "Modules with their own color" (open, with its count), each with "Back to the stack color". Then "Your filaments", folded ("N in use · add, remove"): one card per palette colour, which is also the brush, with how many part types and modules use it and what it weighs over the whole project with its 1 kg spools ("≈ 2.60 kg, 3 spools"; Dols, 2026-12-01), the project's total in the fold's summary and in one line above the cards; a small cross removes it with press and hold (parts go back to their role's colour, per-module colours using it are dropped, the last filament cannot be removed), and "Add a filament". TPU is fixed, for the tires.
- **The catalogue opens in the right panel**, in place of Colors (C4): "‹ Colors" to go back, "Add a filament", the filament catalogue (`filaments.tsv`, twelve brands, `docs/filaments.md`: brand list, search, material and line filters, swatches by shade), the colour picked with its line and code, "Add it and paint with it" (a colour already in your filaments: "Paint with it"), "Your own color…". Nothing opens under the view any more.
- Every stroke, part type, group, preset, filament removed and "Back to the stack color" says what it did, with "Undo" (C5, C6).
- The filament's cross shows its press-and-hold progress as the stack cross does, a ring that fills (Dols, 2026-11-14: with a mouse the red fill didn't show over its red hover).
- Slot numbers are not shown here. `trayUse` and `buildProject` keep assigning them for the export.

### 1d · Loose parts
Today's "Extra parts" (`extrasPanel`), as an entry of the rail: search among the 733 parts, quantity steppers, "Print only these" (`printScope`), "Clear".

### 2 · Print
- Top: progress (parts, plates left, grams) of the stacks picked in the rail, and one export button. Parts that no longer fit the printer are on no plate and in none of these figures; the warning about them counts pieces (UX audit D8). On a Bambu printer "Download the Bambu Studio project" (`buildProject`); otherwise "Download the plate files" (`buildPlateFiles`). "STL folders (.zip)" (`buildFolders`) sits beside it, "for any other slicer" under its name (UX audit D5).
- **Several printers** (Dols, 2026-12-23: "si l'utilisateur en a plusieurs, il peut distribuer ses impressions sur
  toutes les imprimantes… la distribution doit être dynamique"). The header's printer window is a list: one row per
  model (how many, "− 3 +" with the number typed in too; the model; its bed or a custom one's fields; "Remove" held, for
  the row's printers), then "Add another model" (the first model not listed, its list dropped down) and a line on what
  it does. Dols, the same day: "plusieurs versions de la même imprimante… 1, 2, 3 H2C. Et pourquoi on se limite que
  jusqu'à 8": no limit (99 only guards against a broken design file). The header says "3 × H2C + P1S". Design offers
  every size one of them prints, and its sentences say "any of your N printers". Print shares the parts out
  (`shareOut`): a part goes to the printers that print it the best way (flat over diagonal over USSA's angle); the
  parts one printer alone takes go to it first; the others filament by filament (the plates' groups), the one with the
  most hours first, parts fewer printers take before those any takes, longest parts first: a filament stays on its
  printer while that printer is under its share of the hours (all hours ÷ printers, +2 %), then goes on on the printer
  with the fewest hours; USSA's manual supports follow the roofs they stand against. Then the evening out (Dols, the same day:
  "l'imprimante rajoutée ne récupère pas assez de travail"): while the printer finishing last is ahead of another by 3 %
  and half an hour, it hands over a part that one can print at all (diagonally too), the emptier printer first; a
  printer left well under the others because its bed takes none of their parts says so in the panel. Each printer's plates are laid
  out on its bed (`planPlates(lines, base, printer)`) and numbered printer after printer, so a number names one plate.
  The sheet groups plates under each printer (a numbered heading with plates left, hours, bed) then by filament; the
  pills add one per printer before the filaments; a card says its printer only in Printed and Parts not found; the
  selected plate and its menu name it. The export is one button per printer ("Bambu Studio project for the P1S", or
  plate files), each its own file; a plate's "Download this plate alone" and the ticked plates make one file per
  printer, one after the other; STL folders stay one zip (plate folders named with their printer). A "Printers" panel
  (`fleetPanel`, right column, above Filament): "All done in ≈ 31 h", each printer's plates and hours left as a bar
  against the longest, its filaments, "How the parts are shared", Change printers… / Add another model. With one printer
  nothing changes but a line in Plate options: "Several printers? Say how many you have" (opens the window on the count). A change of printers lays out what
  is left again (`stablePlates`: printed plates fold into the plan's base), so the share is always the current one.
  Hours are USSA's H2S figures for every printer: a slower one finishes later (said in the panel).
- Filter pills on one line (All, one per filament, Printed) filter the sheet. Each shows its plate count only; the
  weight and "N left" are in each group's header (UX audit D2). A pill names the colour without its line ("Cobalt
  Blue") unless two colours share that name.
- The plate sheet: one small card per plate with its nesting (`plateSvg` data: bed, no-print corner, parts, front edge), its number, part count, grams, a checkbox that ticks it for the download, and "Up next" on the first unprinted plate. Grouped by filament.
- Ticked plates (Dols, 2026-11-13): a bar above the sheet counts them, shown only while a plate is ticked (UX audit D3,
  D4: the card's two targets say what they do in their `title`, "Show this plate" and "Tick it for the download"); the Bambu project and the STL folders hold only them (every plate left when none is ticked), and its "Mark as printed" / "Put back on the list" acts on them all. A tick never marks a plate printed.
- Printed plates leave their filament group and move to a "Printed" group at the end, dimmed. "Printed. Undo" (or ticking it and "Put back on the list") puts it back. Plate numbers never change (`stablePlates`).
- The selected plate, at the top of the right column (UX audit D1): its title with previous and next, "Mark as printed"
  right under it (then selects the next unprinted plate), its tags, the large nesting with numbered parts, the numbered
  part list with file name and settings (walls, supports).
- Filament (Dols, 2026-12-01, idea 2 of the rival configurators' audit, seen on VAULTaway), a panel under the
  selected plate: the weight of the parts on these plates ("≈ 4.30 kg") and the 1 kg spools they take ("6 spools of 1
  kg · 3 colors"); one line per filament, in tray order, with its swatch, name, spools and weight, and "≈ 1.24 kg left"
  (or "all printed") once some of it is printed. Spools are counted per colour, a spool started counting as one.
  Supports, brims and purge are not counted, and it says so. "Copy the filament list" (also in its right-click menu)
  copies it as text. Same estimate as the top line (`gramsOf`, `filamentUse`).
- Plate options, under the Filament panel in the right column (Dols, 2026-11-14, "double bandeau" like Design: a rail on the left, a column of settings on the right), always shown: one folded line per setting with its value (`popt`: "Parts with supports · plates of their own"), which opens on its segmented buttons: "Parts with supports" (`mixSupports`), "Manual supports" (`printAids`), "Labels" (`labelsApart`; its hint sends the text's settings to Design's Label section, where they moved on 2026-11-15); then the folded "How plates are laid out" text and "Reset all progress" on one row (no clear button since UX audit D7). It was a "Plate options…" popover before.
- A plate's menu (Dols, 2026-11-23, issue #93): a right-click on a plate card (or the context menu key), or the
  selected plate's "⋯" (beside its filament tag), opens the menu the 3D view's levels have: "Plate 03 · Light grey · 2
  parts · ≈ 400 g", then Show this plate, Tick it for the download (Untick it), Tick the N <filament> plates left,
  Untick all (while some are ticked); Download this plate alone (the Bambu Studio project or the plate file, whatever is
  ticked), Download its STL folder (.zip), both greyed with the reason when a part is missing; Mark as printed (Put it
  back on the list); Print settings of its parts… (opens its kinds of part below and scrolls there), Plate options….
- Print settings by part (Dols, 2026-11-23, issue #83), a panel under Plate options: one folded line per kind of part
  on these plates (the colour roles of Paint, and "Tires (TPU)"), its value on the right ("default", or "4 walls ·
  gyroid · supports off"). Open, it says how many parts it holds and what the configurator gives them ("Default: 2 or 3
  walls · 15% infill · supports on some"), then five rows of segmented buttons, each starting with "Default": Walls
  (2 to 6), Infill (10 to 60 %), Infill pattern (grid, gyroid, cubic, lightning), Top and bottom layers (3 to 8),
  Supports (off, on), and "Back to the defaults" once one is set. A kind with parts that bend (latches, springs) warns
  that more than 2 walls can make them crack. Written per object into the Bambu Studio project, the plate files
  (PrusaSlicer and OrcaSlicer keys) and the STL folders' notes; supports also move the part to or off the plates with
  supports. Saved in this browser (`partSettings`) and in the design file.
- Already printed (Dols, 2026-11-14): under the rail's stacks, a dashed button "Already printed" (like Design's
  "Loose parts") shows, in place of the filters and the sheet, a list of parts printed before: search among the parts
  on these plates only (the picked stacks' lines that fit the printer), "Add" or "All N" on each, then "Your parts
  already printed" with a stepper per part (no more than the plates need), "Back to the plates" and "Clear" (press and
  hold, with "Undo"). They count as printed and come off the plates, which are laid out again without them. Kept per
  part like the plates' progress (`onHand`, apart from `printed`); "Reset all progress" clears them too.
- States in `PrintStates.dc.html`: printer without a Bambu preset, folder not chosen, parts missing from the folder (today's "not found in" errors, shown before the download starts), parts that no longer fit after a change of printer.

### 3 · Hardware
A step of its own, fed by the same data as `hwTable` for the whole build.
- Lines grouped by what is bought: M4 bolts, M6 bolts and inserts, axle rods and bearings.
- Per line: a "bought" checkbox, quantity, head shape drawing, name, spare note, what it is for, which stack, store link. A click anywhere on the line ticks it, the store link excepted (UX audit E1).
- What holds for every line is said once, in two pills under the title: the bolt finish ("Every bolt and rod:
  zinc-plated or stainless") and the store ("Links open Amazon.fr"). Names on the lines are short, without the
  finish; Copy and CSV keep the full name (UX audit E2). The store link says what it opens, "Product page" or
  "Search"; the store and the search are in its `title` (E3). Group headers say "1 of 3 bought".
- Laid out like Print (Dols, 2026-11-14, "double bandeau"): a left rail "Hardware for" with each stack as a button
  (dark = in the list, a click leaves it out or puts it back; its line count under it; saved as `hwSkip`). Nothing
  picked is allowed, as in Print: "Nothing picked" in the middle, no Copy or CSV (Dols, 2026-11-14). Then "Jump to",
  always shown, even with one group: the groups as plain links with "1 of 3" bought on the right, a click scrolls to
  the group (UX audit E6). Centre:
  the title, progress, "Copy the list" (orange) and "Export as CSV", then the list. Right column, a "List options"
  panel titled with the list's line count ("12 lines", UX audit E4): "Where you buy", "Bolt finish", the head shape
  legend. Copy and CSV hold what the list shows, and so does the tab's count (it follows Hardware's rail, `hwSkip`,
  not Print's: UX audit E5).

### 4 · Assemble
`GUIDE` and `stepsDone` as today, shown one section at a time. Laid out like Design (Dols, 2026-12-01: "pour le
layout de la vue assemble j'aimerais que ce soit le plus proche de l'onglet design possible pour que l'utilisateur soit
familier"): the same three columns, classes and sizes (`.design`, `.drail`, `.dcenter`, `.dinsp`, folds), and from
1200 px the page fills the window as Design does, only the rail and the inspector scrolling.
- Left, Design's rail: the sections the build needs ("Sections"), each with its progress and the stack it concerns;
  under them, when the build has several stacks, "Stack in 3D" with the stacks as Design's stack cards (letter badge,
  name, footprint and levels; blue = the one shown). Right-click a stack: Show it in 3D, Change it in Design.
- Centre, Design's stack card: the section's title (where Design has the stack's name), its intro and the stacks it
  concerns, the "Inferred order" note; on the right, where Design has its buttons, the counter of sections repeated
  per unit (drawers, cases): "Drawer 1 of 8", and the orange "Drawer done, next one" that clears the ticks and counts
  one more. Under it the 3D view, as large as Design's, with the steps' strip at its foot.
- Right, Design's inspector (`#asmInsp`): its head names the section and the step shown ("Step 3 of 12", the steps
  done), then two folds: "Steps" (the steps of the section, with a checkbox, the printed parts, the hardware and the
  manual page; the step shown has the accent bar) and "Have ready for this section" (the hardware it needs, a link to
  Hardware). The step shown is scrolled into the inspector.
- Step texts can use the build: "Cut the M16 rod to 338 mm, the length for an M base" instead of listing the four lengths.
- Cases keep the "Inferred order" badge and its note.
- **The stack built in 3D** (Dols, 2026-12-01, idea 2 of the rival configurators' audit): the section's card holds
  the same 3D view as Design (`#v3view` moved into the step's `.v3-slot`), showing the stack being built: the parts of the steps done so far (of the whole guide,
  in its order: drawers, cases, base, stacking, backbones), the parts of the step shown lit in the highlight colour
  and coming in (from below, from the sides, from the front, bolts along their own axis), drawers sliding in, lids
  closing, levels stacked from the bottom up. A strip under the view: Previous, Play / Pause (each step plays, holds
  a moment, then the next, to the section's end), Next, "Step N of M" and the step's text, "Show this step again";
  a line says what the step adds that the view doesn't draw ("Not in the 3D view: …") or that it is done by hand.
  The step shown is the row with the accent bar (`.astep.cur`); a click on a row or its number shows it (again: its
  parts come in again); ticking the step shown goes on to the next one. A click on a part shows the step it comes in
  at; right-click: Show step N, where this part comes in, Previous / Next, Play, Show this step again, Fit the stack
  in the view, Rotate. ← → previous and next step. Drawers and lids are shut while Assemble shows them, and back as
  Design had them after. The camera never moves by itself (Rotate and Fit, asked for, as in Design). The step shown
  per section is kept in this browser (`asmAt`), not in the design file. The stack shown is picked in the rail when
  the build has several.
- **One at a time, as USSA's PDFs do it** (Dols, 2026-12-01, on the first version: "Ne fais pas tous à la fois mais
  seulement un seul à la fois", the geared rails through the box's slots, re-read the PDFs; the order and method of
  the Claude Doc "Assemble en 3D : ordre et méthode proposés" approved with "tu peux lancer", and "pour les ressorts,
  j'aimerais qu'on les voit se précontraindre"). Drawers and cases are built one at a time: the one the counter names
  ("Drawer 2 of 3"), bottom up, left before right, each drawer of a module holding several in turn; those already
  built stand in place, the others aren't there yet, and "Drawer done, next one" moves the view to the next (to its
  stack when it is in another). Between their own sections and the step that stacks them the units are out of the
  way: the base is built alone, then the first module comes down on it, then the others one at a time. In a step,
  the parts come in one after the other (left then right, bottom up; at most about 4 s in all), bolts last, each
  turning along its axis; the springs are pressed, pushed into the back of the front, then let go onto the key. The
  drawer's front is put together off its place, laid face down with its back up (key lock from behind, key cap,
  springs), and brought onto the box when it is bolted; the case's lid gets its hinge tops beside the case, then is
  lowered onto it; the stationary handle is bolted to the top backbone behind the stack before that backbone goes on.
  The drawer being built has its lock open (Dols, 2026-12-01: "quand on met la façade elle doit être en position
  ouverte, les geared rails aussi"): the key turned and the geared rails drawn in from the first step until it has
  slid into its module; then the key turns back and the rails go out (`asmUnlocked`: the drawer's `u.t` with every
  opening step before the slide done). Directions from the PDFs: key lock from behind the front, geared rails through their slots in the box's sides (the
  top one first), runner slides from the front, label from the side, latch from below, the first backbone between the
  base and the first module (Modifications 10/15), the inside (baseplate, dividers) at the end of each drawer or case,
  the drawer opening for it and closing after. A drawer (or case) the step's parts aren't in says "This drawer has
  none: nothing to do here." USSA has no step-by-step for cases: their order stays inferred.

## The look: the workshop sheet again (Dols, 2026-11-29, issue #117)

The Giscard Punk "encre" look (next section) was taken off the page a week after it went live: issue #117, opened by
a visitor and approved by Dols, found the old look easier on the eyes and black parts unreadable on the black 3D
background. The page is drawn as before 2026-11-22 again; "One look for each kind of thing" (orange = action, dark fill
= selected, blue = the whole stack, rounded corners, soft shadows) holds as written, and what was added since (the
simplification window, the 3D looks' buttons, menu ticks, print settings by part, Design filling the window…) is drawn
in that look. Where this section and the next disagree, this one wins.
- **Tokens**: the pre-redesign ones at the top of the `<style>` (`--ground`, `--sheet`, `--ink`, `--accent` orange…),
  light by default, dark under `prefers-color-scheme` and `[data-theme="dark"]`; `:root` says `color-scheme: light`.
  Three for the 3D view: `--vp-bg`, the stage behind the clear canvas (`--sheet-2` in light, a mid-grey `#4a4f51` in
  dark, so black and dark filaments keep their shape: issue #117), `--vp-shadow` (the Ink and Halftone looks' hard
  shadow) and `--vp-select` (the selection ring and the paint highlight: the accent orange).
- **Type**: Archivo (one variable file, weight and width) and IBM Plex Mono 400/500, the old look's fonts, now embedded
  as the redesign's were (`src/fonts/`, Fontsource 5.3.0, latin, OFL 1.1; `build.py` `/*FONTS*/`): the old page asked
  Google Fonts for them, this one asks nobody. About says so.
- **Gone with the redesign**: the key figure (`kfig`): a level's parts and grams are back on the line under its title,
  the hardware's line count in List options' title. Paper and ink, yellow, pink, the taped cards, the three fonts.
- **Kept, since they aren't the look**: Design filling the window from 1200 px, the plain viewport (no grid), the 3D
  view's clear canvas, its stencil selection ring (now 4 px orange, no ink ring round it) and the hover's thicker
  outline, and the three looks of the 3D view with **Plain first and the default** (a browser that picked a look keeps
  it). Ink and Halftone keep the redesign's flavour where it costs nothing.
- **No switch between the two page looks** (Dols asked whether one could be kept cheaply, 2026-11-29): the redesign
  rewrote nearly the whole stylesheet (about 1,180 changed lines for a 1,000-line sheet), so a switch would mean two
  full stylesheets, every new button, panel or window drawn twice and checked in four combinations (two looks, two
  themes). Dols agreed to stay on the old one in that case.

## The Giscard Punk "encre" look (Dols, 2026-11-22; taken off the page 2026-11-29)

History: the page's part of this section was undone on 2026-11-29 (section above). What it says about the 3D view
still describes the view's Ink look, and its tokens are now `--vp-*`.

The page took the look of Claude Design's handoff `vault-giscard-punk-handoff.zip` (brief, design guide, shader notes
and mockups; not committed). It changes how things are drawn, not what they do: every control, setting and gesture
stays. Where this section and the rules below disagree, this section wins.
- **Paper and ink**: the ground is paper (`#f1eee7`) with ink (`#111111`) in light, and the two swap in dark
  (`#070707` / `#f1eee7`). Tokens `--gp-*` at the top of the `<style>`, light by default, dark under
  `prefers-color-scheme` and `[data-theme="dark"]`; the planner's names (`--ground`, `--ink`, `--accent`…) point at
  them. Hex only: three.js can't read `oklch`. The Light / Dark switch, its storage and the system default are as
  before. A faint scanline overlay covers the page (`body::after`, not clickable).
- **Colours and their one meaning each**: yellow (`--accent`, `#f2d935`) = selected or done, a block with ink text
  stuck on a little crooked (tabs, segmented buttons, toggles, filter chips, "Bought", the folder once picked);
  pink (`--accent-btn`, `#fc65b6`) = the screen's one main action, with a hard 4 px black shadow (`--gp-shadow`); red
  block with white text = a problem (`.issue.bad`, `.pflag`); blue = the whole stack (as before: "Stack settings"
  and its inspector). The old orange is gone, and so is the dark "selected" fill.
- **Type**: three fonts, embedded in the page (Dols, 2026-11-22: no request to Google Fonts): Anton for titles, in
  capitals (step titles 48 px, panel titles 36 px, section heads 24 px); Special Elite for labels, buttons and tabs;
  Courier Prime 400/700 for text and figures (tabular). `src/fonts/` holds the woff2 files (Fontsource 5.3.0, latin)
  and their licences (OFL 1.1, Apache 2.0); `build.py` inlines them as `data:` URLs (`/*FONTS*/`). About says so.
- **Shapes**: no rounded corners; borders 2 px in ink; shadows only hard (4, 6, 10 px black), never blurred. Dashed =
  left out, new or disabled ("New stack", disabled buttons and tabs, a plate printed); dotted = separators between
  rows; 45° hatching = progress (Print's and Assemble's bars).
- **The taped card**: one per screen, the key thing on it, on `--raised` (ink in light, paper in dark), turned 1° with
  a strip of tape (`::before`): the inspector's head (`.ihead`, blue for the stack), Print's selected plate (`.psel`),
  Assemble's inspector head, Hardware's list options. The screen's key figure sits on it big (`kfig`: a
  level's parts, the selected levels' parts, the hardware lines; Assemble's first item; Print's title says "22%
  printed"). In the rail, the stack shown is a taped card too.
- **Design fills the window** from 1200 px (Dols, 2026-11-22): the page doesn't scroll; the 3D view takes all the
  height under the stack's title, and only the rail and the inspector scroll, each in itself. Narrower, the page
  scrolls as before.
- **Header**: one row from 1440 px (the printer's bed is hidden from 1240 to 1599 px, it is in the printer's window),
  the name as a taped label, the four steps two by two on a phone.
- **The 3D view ("encre", `open3d`)**: the canvas is transparent over the stage's plain paper
  (`--gp-vp-bg`; the dot grid went, Dols 2026-11-22). Flat colours in two tones (`MeshToonMaterial`, a 2 × 1 ramp): one light from the
  front, left and above, so fronts and tops are lit and right sides in shade, at about 70 %; the shade hatched at 45°
  in screen space (7 px, ink at 28 %). Every part is outlined in ink, 2.5 px at any zoom (an inverted hull: back faces
  pushed out along normals averaged at the corners, `hullMat`, `inked`; parts are drawn on both sides and the hull is
  pushed behind them, so the hairline gaps of the simplified parts show the part's colour, not ink), plus 1 px ink creases on edges sharper than
  30° between two faces. Since Dols's "fausses arêtes" (2026-11-23) the creases and the shading normals of a part read
  from the folder come from the file's own triangles, worked out before simplifying (`meshJob`: `ink`, `nrm`): a
  simplified flat face draws no line and no hatching however its thin facets turn, and engraved logos, text and round
  holes keep their true outline. Simplifying opens no hole and keeps a closed part closed (Dols, 2026-11-24): nothing
  of the file is moved or dropped before, and what the simplifier presses together is mended after; the shading
  normals come from the simplified faces round each corner, within 30° (no more fans of thin faces on fronts). The
  outline pushes a face under 1 mm across in one piece, so a thin face reaching a hole's rim can't turn over into a
  black wedge. The lines are drawn 0.5 mm nearer the eye along the line of sight (`creaseMat`), since
  the file's edge can lie under the simplified surface. `creaseLines` (30°, each face 0.2 mm off the other's plane)
  only serves the shapes made in the page (bolts). Simplifying more finely to keep the edges (PR #102) was undone the
  same day: too slow. Keeping the normals while simplifying (`simplifyWithAttributes`, PR #90) was tried and
  undone (Dols, 2026-11-23): slower, and the fronts and backs of the modules kept their lines. A hard shadow of the footprint, back and to the right (`--gp-vp-shadow`). The
  level under the pointer: its ink outline thickens to 4 px (no box any more). The selected level(s): a yellow ring
  (`--gp-vp-select`) around the whole module, drawn over the stack outside the module's own shape (stencil mask), with
  an ink ring outside it in light. What a click would paint is tinted halfway to that yellow. Picking, the camera,
  the tools, the menus and the mesh pipeline are untouched. The theme switch re-reads the shadow and the rings
  (`v.retheme`).
- **Three looks for the 3D view** (Dols, 2026-11-24: "choisir entre le shader actuel, le shader de base et un autre
  dans la vibe fanzine"): segmented buttons "Look" in the strip under the view (`#v3dLook`, a small sample of each
  beside its name), the same as ticked items in the toolbar's right-click menu and in the buttons' own, and the key L
  (the next one). This browser's own setting (localStorage `look3d`, like the parts' level of detail), not the
  project's; Ink at first, Plain at first since 2026-11-29. `open3d` reads `v3look`; `v.relook` swaps lights, shadow and outlines and makes every
  material again, without rebuilding the model (the camera, the drawers and the selection stay).
  - **Ink**: the look above.
  - **Plain**: the view before the redesign: smooth lit shading (`MeshStandardMaterial`; bolts a little shiny), a sky
    and ground light with a sun from the right and a fill from behind, a soft round shadow, no ink outlines nor creases.
    The level under the pointer still gets its ink outline, the selection its yellow ring, and what a click would paint
    glows a little yellow.
  - **Halftone**: each part printed flat in its filament's colour, the shade as a screen of ink dots at 45° (6 px
    apart, `MeshLambertMaterial` only to know how much each point faces the sun) that grow as the face turns away:
    fronts stay clean, tops get small dots, right sides heavy ones. A dark filament (under ~8 % luminance), where ink
    dots wouldn't show, gets paper dots on its lit faces instead (reversed out). Toner grain over everything (±4 %),
    the hard shadow printed as dots, Ink's outlines and creases.
  - The GLB export no longer reads its metal and roughness from the view's materials (Ink's had none, so glTF took
    every part as metal): bolts 0.5 / 0.4, the rest 0 / 0.72, whatever the look.

What the handoff changes in the rules below: orange actions became pink, the dark "selected" fill became the yellow
block, step titles went from 28 px to 48 px, the mono font is now the text font too (Courier Prime). Kept against the
handoff: sentence case in the page's words (capitals come from CSS on titles and labels only), the Bolts swatches, no
footer.

## One look for each kind of thing (Dols, 2026-11-13)

The pass of thread "Unifier l'interface de tout le planner" set these rules for every step, popup and panel:
- **Buttons** (orange then, pink since the look of 2026-11-22): a filled button (`.btn.primary`, `--accent-btn`) does the screen's main action (Add a level on
  top, Empty stack, Download, Mark as printed, Copy the list, Drawer done). Dark fill (`--ink`; the yellow block since 2026-11-22) only ever means
  *selected*: tabs, segmented buttons, toggles of the 3D toolbar. There is no dark action button (`.btn.ink` is gone).
- **The stack colour**: blue (`--stack`, `--stack-soft`, light and dark) means *the whole stack* in Design (Dols,
  2026-11-14): the stack picked in the rail (card and badge), the "Stack settings" button while it is on, and the
  inspector while it shows the stack's settings (`.dinsp.istack`: blue panel and border). A level's settings, or
  Colors, stay on the plain panel, so the panel's colour says at a glance whether the whole stack or one level is being
  edited. Blue is for that only: not an action (orange), not a selection elsewhere (dark).
- **Controls**: a setting is a row of segmented buttons (`.seg`: `useg`/`ubool` for a module, `sbool` for the stack,
  `pbool` for plate options), with sublabels in `<small>`. A dropdown only where the choices don't fit (printers,
  stores). A tick box marks an item of a list (plates, hardware bought, assembly steps), never a
  setting (Dols, 2026-11-14: "on enlève tout ce qui se coche"). What to print is a choice, not a list to tick: each
  stack (and the loose parts) is a button in Print's rail, dark when it is in the plates, plain when it is left out,
  a click toggles it, and the button says its state in words: "In the plates" / "Left out" (Hardware's: "In the list"
  / "Left out"; UX audit D6, `railState`). Nothing picked is allowed: no plates, "Nothing picked to print" in the middle (Dols,
  2026-11-14). Print removes nothing: stacks and loose parts are removed in Design (UX audit D7, 2026-11-14; the
  plate options' "Remove <stack>" and "Clear loose parts" went). A case's floor is Empty / Dividers / Gridfinity
  (`caseFloor`; Empty sets `caseEmpty`, which keeps the dividers placed but counts none); a drawer's grid dividers
  "At a wall": Divider alone / Closed (recommended).
- **Headings**: each step's main title is 28 px display (`.dtitle`, `.ptop-prog`, `.hwtitle`, `.asm-title`, `.xtitle`);
  a side panel has an eyebrow saying what it is (`.v3-sec`: Stack settings, Level 2 of 4, Colors, Selected plate)
  over a 22 px title naming which one. Inside a panel: foldable sections (`fold`, `.ifold`: a chevron, the name in bold,
  what is set on the right, a rule above), then field labels (`.field > .lbl`, small capitals). The stack's sections:
  Size and roof, Under the stack, Back of the stack; the level's: Module, Inside (or Drawers), Back of this module,
  Parts and bolts.
- **Type**: the mono font for figures (sizes, counts, grams), never for names or sentences.
- **Words**: "Remove" (not "Delete") for stacks, levels and filaments.
- **Removing or clearing** is pressed and held for half a second (`holdButton`, `HOLD_MS`), the button filling in red;
  let go sooner and a toast says to hold it: a stack (its cross and "Remove stack"), a filament, the loose
  parts, a divider plan, the plates, the print progress, an assembly count (Dols, 2026-11-14). A click that comes from
  no pointer and no key (a screen reader, voice control: `detail` 0) can't be held, so it asks for a confirmation
  instead.
- **Undo** (UX audit 2026-11, session 1): every change to the stacks, the colours or the loose parts can be taken back
  with Ctrl/Cmd + Z, and put back with Ctrl/Cmd + Y or Ctrl/Cmd + Shift + Z (not while typing in a field: the field
  keeps its own undo). A gesture that overwrites or removes says what it did with an "Undo" button for about 6 s
  ("Level 3 removed · Undo", "Two-tone applied to Rolling tool cart · Undo", "Footprint M5 → S3, 2 levels changed ·
  Undo"); other changes show nothing but are undone the same way. The selection comes back with what is undone; the
  camera stays where it is. A gesture that overwrites asks no question first: the colour presets apply, then offer
  "Undo" (the "USSA render" confirmation is gone). Print's "Reset all progress" and "Clear" keep press and hold and
  offer "Undo" too. Undo lives in memory only: a reload or a design file opened starts with nothing to undo.
- **Keyboard shortcuts** (Dols, 2026-11-14): `?` or the header's "Shortcuts" link (beside What's new and Report a bug
  or an idea) opens the list ("Keyboard shortcuts", `#keys`). Everywhere: 1 to 4 go to the steps (by the key's place,
  so AZERTY works with or without Shift), Ctrl/Cmd + S saves the design (Save), Ctrl/Cmd + O opens one, Ctrl/Cmd + Z /
  Y undo and redo. In Design: ↑ ↓ the level above or below (from Stack settings, ↓ picks the top level and ↑ the
  bottom one), Esc back to Stack settings (or from Paint back to Select), Shift + ↑ ↓ the stack above or below in the
  rail, Alt (Option on a Mac) + ↑ ↓ move the level, D a copy of the level above it, Shift + D below it, A a level on top, Delete (or
  Backspace) removes the level, one press with "Undo" like the menu's "Remove level"; M the Move tool
  (with stacks side by side), Shift + F fits every stack in the view (Dols, 2026-12-01); Ctrl/Cmd + C copies the selected
  level, or the stack when its settings are shown, and Ctrl/Cmd + V pastes a level above the selected level (on top
  from Stack settings) or a stack right after the selected one in the rail, named "… copy" (Dols, 2026-11-14; the copy
  is taken when copied and kept for the page's life, in this page only; a level pasted into a stack of another
  footprint is made to it; a paste says what it did, with "Undo"; text selected on the page is copied as usual; the
  level menu has "Copy level" / "Paste a level above", the stack menu "Copy stack" / "Paste …"); in the 3D view O opens or closes
  the level's drawer or case, P Paint on or off, F fits the stack in the view (the one reframing, asked for), E Spread
  levels, H Hide roof, R Rotate, L the next look (Ink, Plain, Halftone); in Assemble ← → the previous and next step in the 3D view; Ctrl/Cmd + click and Shift + click select several levels (listed in the 3D view's group, "click" not drawn as a key), and with several selected Alt + ↑ ↓, D, Shift + D, Delete, O, Ctrl/Cmd + C and V act on all of them. Rules: never while typing in a field or with a menu, a dialog, the filament picker or the
  printer list open; bare keys take no Ctrl, Cmd or Alt, so the browser's own shortcuts stay theirs (only Ctrl/Cmd + S
  and O are taken, for the design file); a key held down acts once (but the arrows repeat); no shortcut removes
  anything that is pressed and held with the mouse. Discoverable where the action is: the menus show the key on the
  right ("Remove level · Delete", "Save · Ctrl+S"), the buttons say it in their tooltip ("Spread levels (E)") and
  `aria-keyshortcuts`, the view's "?" names the main ones.
  "Remove level" is a plain click with "Undo" in the level's menu (right-click in the 3D view, or "⋯" in the level
  panel: UX audit session 3); every other removal keeps press and hold.
- **Rails**: Design, Print and Hardware also have a right column (Design's inspector; Print's selected plate over the
  plate options, `.pside`; Hardware's list options, `.hwside`). Design, Print, Hardware and Assemble each have a left
  rail with an eyebrow naming its items (Stacks, What to print, Hardware for, Sections). Every tab past Design shows its progress (Print and Assemble in %, Hardware the lines to buy).
- The 3D view has no Front / ¾ / Side buttons any more (Dols, 2026-11-14): a stack opens from three quarters, then
  one drags to turn it. The camera never reframes by itself (a level added, the footprint changed, "Spread levels",
  "Hide roof": it stays where it is); "Fit the stack in the view", on a right-click on the background, reframes it when
  asked (UX audit 2026-11, decisions 1 and 3). "Rotate" (Dols, 2026-11-15) is the one camera motion that goes on by
  itself, and only once asked: the camera goes round the vertical axis (never closer, never another point looked at),
  a drag holds it and it goes on from where it was let go; off at every page load, kept while the stack changes and
  onto another stack.

## Right-click menus, everywhere (Dols, 2026-11-23)

"On doit avoir un clic droit custom de partout, et il doit être pertinent." A right-click anywhere on the page opens
the page's own menu (`.vmenu`, the one the 3D view's levels and the plates had), never the browser's, with what can be
done with what is under the pointer; nothing more precise under it: the step's own menu. Section "right-click menus,
everywhere" in `src/template.html`: one `contextmenu` listener on the document; the element under the pointer and each
one holding it are matched against the step's rules (`CTXV[view]`, made by `renderPrint`, `renderHardware`,
`renderAssemble` with their plates, rows and steps), then the page's (`CTX`, `ctxRule`); a handler that made its own
menu first (the 3D view, a plate card) is left alone. What each menu holds:

- **Header**: a step tab: the four steps (the one shown ticked, keys 1 to 4). File: the File menu. Light / Dark: the
  two themes. The printer: Choose another printer… (Change your printers… with several), Add a printer, See its plates in Print. The Vault folder: Open <folder>, Choose
  another folder…. The page's name and its links: What's new, Report a bug or an idea, Keyboard shortcuts, About, the
  steps.
- **Design**: a stack in the rail: Stack settings, Rename…, Add a level on top, Duplicate stack, Copy stack, Paste,
  Export (the stack shown), Remove stack (held). The rail's space, New stack, Start from a template…: New stack, Start
  from a template…, Paste the stack copied, Loose parts. Loose parts: show them, Print only these, Clear (held); a part
  in their list: One more, One fewer, Take it out of the list (held); in the search: Add it. The stack's card (name,
  size, buttons, the strip under the view): Rename… then the 3D view's stack menu. The view's toolbar and hint bar: the
  tool (Select, Paint), Rotate, Spread levels, Hide roof, the bolt finish (ticked when on), the look (Ink, Plain,
  Halftone, ticked when on), Fit the stack in the view, How to move the view. The Look buttons under the view: the
  three looks. Paint's brush bar: one brush per filament, Add a filament…, what a click paints, Back to Select.
  The view's list of units: that level's menu (it gets selected). The panel: the level's menu (with Select the level
  below / above first), the levels' menu with several selected, the stack's menu on Stack settings; on a drawer tab:
  Set up this drawer, Same settings in every drawer; on a divider plan: its None / Every other / All / Clear; on a front's label: Add an icon… (or Change the icon…, Hide the icons), Take the icon off, Clear this label (held); on one of your own icons: Put it on the label, Remove it from the project (held); on Number them / Paste a list: their buttons; on a
  section: Fold or Unfold it, Fold every section, Unfold every section. The 3D view's stack menu also has Add an object for scale… (a second
  menu: the eight objects, then Remove the objects for scale, held); an object for scale in the view: Turn it a quarter,
  to the left / to the right, Set it down on the floor, Add an object for scale…, Remove the <object> (held). While painting: a part type: Paint them
  <filament> for each filament (the one in use ticked), Another filament…; a group's "Paint these": the same for the
  group; a filament: Paint with it, Add a filament…, Remove it from your filaments (held); a module's own colour: Back
  to the stack color; elsewhere: Start from (the three presets), Add a filament…, Back to Select. A swatch of the
  filament catalogue (issue #121): Pick this color, Show only <brand> <line>.
- **Print**: a plate: its menu (issue #93), also on the selected plate's buttons. A filament's pill or heading: Show
  only these plates, Show every plate, Tick these N plates, Untick them. A stack in the rail: Leave it out of the plates
  / Put it in the plates, Print only this one, Print everything, Show it in Design. Already printed: Show the list /
  Back to the plates; a part in its list: its own buttons. The downloads: the two downloads, Tick every plate shown,
  Untick all. The selection bar: its buttons. Print settings by part: Back to the defaults, the folds. Plate options:
  the folds, Reset all progress (held).
- **Hardware**: a line (its store link too): Mark it bought / Not bought yet, Open its product page (or Search for it on
  <store>), Copy this line, then its group's. A group's heading or its "Jump to" link: Mark the N <group> bought, None
  of the <group> bought yet. A stack in the rail: Leave it out of the list / Put it in the list, List only this one,
  List every stack, Show it in Design. The bolt finish: the two finishes.
- **Assemble**: a step: Done / Not done yet, Done, with the N before it, Not done, nor those after it, Open the hardware
  list (a step with bolts), Show it in 3D. The 3D view and its strip: Show step N, where this part comes in, Previous
  step, Next step, Play, Show this step again, Fit the stack in the view, Rotate. A section in the rail: Show it, Tick all its steps, Untick all its steps (held). A stack in the rail: Show it in 3D, Change it in Design.
- **Windows** (What's new, About, a template…): Close (Esc); a template card: Add this stack. **A link**: Open it (in a
  new tab when it opens one), Copy the link; a link within the page ("Jump to"): Go there.
- **The step's own menu**, anywhere else: Undo: <what> and Redo: <what> (greyed when there is none), what the step
  does (Design: New stack, Start from a template…, Paste the stack copied, Stack settings, Add a level on top; Print:
  the downloads, tick all / untick all, Already printed…, Reset all progress (held); Hardware: Copy the list, Export as
  CSV, Mark everything bought, Untick everything (held), the bolt finish; Assemble: Previous section, Next section,
  "<Unit> done, next one", Open the hardware list), Save, Open a design file…, Keyboard shortcuts.

Rules: a menu acts on what was right-clicked (a stack in the rail, a plate, a line), whether or not it is the one
selected; acting on a level selects it. A removal in a menu is pressed and held like its button (the item fills in red,
"Hold it down to remove stack" when let go sooner); "Remove level" stays a plain click with Undo. The menu's settings
show a tick on the one in use (`menuitemcheckbox`). Kept for the browser: text fields (search, names, labels: paste,
spelling) and a right-click with **Shift** held, the browser's own menu for whoever needs it. Text selected under the
pointer adds "Copy" first. The context menu key and Shift + F10 open the same menu under the element that has the focus,
on its first item. Inside a window the menu opens in the window (the page under it can't be clicked). A new element
with things to do gets its rule (`ctxRule`, or the step's `CTXV`), a removal `hold: true`, a label holding a name `u`.

## What is counted (Dols, 2026-11-16)

Dols wants to know what serves, what doesn't and what to improve, with no cookie, nothing in the way of the person and
nothing that tells a person apart. The page sends GoatCounter (account `dols`) its own requests, with no script
loaded: one per visit (the page, the site the visitor came from, the screen width, the address's query, so
`?utm_source=youtube&utm_campaign=video` or `?ref=reddit` on a shared link shows under Campaigns), then events, each
**at most once per visit** (`use()` in `src/template.html`, section "what is used"). Never from a local copy, a test
browser (`navigator.webdriver`, a headless user agent) or after "Don't count this browser" in About, which says what
is counted. Never a stack, file, folder or design name, a label's text, the person's part counts, nor any id. Never from
the preprod site either (`/vault-print-planner/preprod/`, CLAUDE.md "Preprod"): it sends nothing.

In the dashboard, events are the paths without a leading "/"; type the prefix in the filter to see a group.

- `tab/…`: the step shown (design, print, hardware, assemble), also the one a visit opens on.
- `design/…`: start screen, templates window, `design/template/<name>`, new stack, rail stack, loose parts, rename,
  stack settings, add a level on top, duplicate stack, level below / above, "⋯", drawer tab, "Same settings in every
  drawer", copy (level, stack), paste, part preview, print a part on its own, `design/inside-read` (the pointer went
  over a module's or a stack's inside: the level panel's "Inside" line, "This drawer", "N L inside").
- `module/<setting>=<value>`, `stack/<setting>=<value>` (width, depth, roof, handle lock…), `levels/…` (several levels
  selected: how they were selected, the settings changed, up / down / dup / del), `level/<op>` (top, dup, up, del…),
  `label/…` (text typed, `second-line`, `icon=<id>` (`icon=mine` for an uploaded one), `icon-button`, `icon-upload-button`, `icon-upload` / `icon-upload-failed`, `too-long` (a text came out smaller), `number`, `number-from=…`, `paste-a-list`, `clear-all`, relief, letter, font), `dividers/…` (case slot, all, grid click, grid clear).
- `3d/…`: tool (select, paint), rotate, spread levels, hide roof, help, bolts finish, right-click on a level or the
  background, a drawer or case opened, the real parts shown, parts not in the folder or not simplified, the viewer
  not loaded, `3d/simplifying` (the window opened by itself), `3d/why-simplified` (its button under the view),
  `3d/simplifying-hide` (its ×), `3d/resolution=superlow` / `=low` / `=medium` / `=high` / `=native` (the window's setting), `3d/look=ink` / `=plain` / `=halftone` (the Look buttons under the
  view), `3d/look-in-use/<look>` (the look of a visit's Design step, once per visit).
  Stacks side by side (Dols, 2026-12-01): `3d/stack-with-ctrl-click`, `3d/stacks-with-shift-click` (the rail),
  `3d/tool=move`, `3d/move-stack` (a stack dragged), `3d/turn-stack`, `3d/line-up-stacks`, `3d/show-other-stack` (a
  click on another stack), `3d/leave-stack-out`, `3d/right-click-other-stack`, `3d/gizmo-move`, `3d/gizmo-lift`,
  `3d/gizmo-turn` (the gizmo let go after a change), `3d/set-stack-down`.
  Objects for scale (Dols, 2026-12-01): `3d/scale-add=<table|wall|desk|tvstand|shelves|banana>`,
  `3d/scale-pick` (a click puts the gizmo on one), `3d/scale-gizmo-move`, `3d/scale-gizmo-lift`, `3d/scale-gizmo-turn`,
  `3d/scale-drag` (Move), `3d/scale-turn`, `3d/scale-set-down`, `3d/scale-remove`, `3d/scale-remove-all` (the menus),
  `3d/right-click-scale-object`, `3d/scale-not-decoded` (an error: the browser couldn't unpack one).
- `paint/…`: a click in 3D, brush, "A click paints", add a filament, part type or group painted, module exception,
  the presets ("Start from"), the filament picker (opened, scope, brand, catalogue colour with its brand, material and line filters, tray colour, "Use it"),
  the Selected card's buttons.
- `menu/<item>`: any menu item used (level, levels, stack, File menus, the right-click menus), digits as N; an item
  whose label holds a name (a filament, a stack) counts under a fixed word (`menu/brush`, `menu/paint-part-type`…).
- `right-click/<where>`: a right-click menu opened (Dols, 2026-11-23): `tab`, `file`, `theme`, `printer`, `folder`,
  `brand`, `template`, `window`, `rail-stack`, `loose`, `stacks`, `start`, `loose-part`, `3d-brush`, `3d-toolbar`, `3d-look`,
  `3d-unit`, `3d-selected`, `stack-card`, `paint-type`, `paint-group`, `filament`, `own-color`, `panel`, `link`,
  `print/plate`, `print/filament`, `print/filament-use`, `print/group`, `print/stack`, `print/already-printed`, `print/part-row`,
  `print/downloads`, `print/selection`, `print/part-settings`, `print/options`, `hardware/line`, `hardware/group`,
  `hardware/jump`, `hardware/stack`, `hardware/finish`, `assemble/step`, `assemble/section`, and the step's own menu
  `page-build`, `page-print`, `page-hardware`, `page-assemble`. The 3D view's and the plates' keep theirs.
- `key/<key>`: a shortcut that did something (`key/mod+z`, `key/step-number`, `key/r`…).
- `file/…`: menu, save, save as, open, opened (or opened an older file), export STL / GLB, share link or code copied,
  "Open a share link or code…", a shared design opened (`file/opened-share`). The code itself is never sent: it is
  after the `#`, which the visit count leaves out.
- `folder/…`: the Vault folder open during the visit, "later" on the start screen, the header button, the folder
  window closed with no folder (a cancel or a folder the browser refused: `folder/no-folder`), a folder with no STL
  (`folder/no-stl`).
- `print/…`: stacks to print, filter, plate select / tick / previous-next, tick all, mark (un)printed, the downloads
  (Bambu project, plate files, STL folders), choose a folder, already printed (opened, add, stepper), plate options
  (`print/<option>=<value>`), print settings by part (`print/part-settings/<setting>`), a plate's menu opened (`print/plate-menu`, its items as `menu/…`), "Where the hours come from" opened (`print/hours-where-from`), copy the part list, copy the filament list (`print/copy-filament-list`), reset all progress; `printer/<id>` once Print is shown (one per printer), `printer/count=<n>` with several, `printer/add`, `printer/remove`, a printer's own download (`print/download-one-printer`), the Printers panel's buttons (`print/printers-change`, `print/printers-add`) and its "How the parts are shared" (`print/printers-how-shared`).
- `hardware/…`: stacks in the list, jump to, bolt finish, ticked bought, copy, CSV; `store/<id>` once Hardware is
  shown or a store is picked; `buy/<store>` (each store link opened, as before).
- `assemble/…`: a step ticked, a unit done; in 3D `assemble/3d=previous` / `=play` / `=next` / `=again` (the strip's
  buttons), `assemble/3d-play` (playing started, buttons or menu), `assemble/3d-stack` (the stack picker),
  `assemble/show-step-in-3d` (a row or its number), `assemble/3d-click-part`, `assemble/3d-right-click`, and
  `right-click/assemble/3d-steps` (the strip's menu).
- `link/…`: What's new, Report (bug, idea), Shortcuts, About, the steps' "Go to …" buttons; `kofi` as before.
- `news/…`: the "New since your last visit" window: `news/shown` when it opens by itself, `news/read-one` (a change unfolded), `news/got-it`, `news/every-change` (What's new opened from it).
- What the visit comes with: `theme/dark` or `light` (`-system` when not chosen), `lang/<language>`,
  `window/<width range>` (the page's breakpoints: under 860, 860–1239, 1240–1599, 1600 up), `device/touch`,
  `device/no-folder-window` (a browser without the folder window).
- `error/line-<n>`: an error in the page, the line in `index.html`, its message with quoted names taken out (five per
  visit at most).

A new button gets its rule in `USES` (a selector and a name, or a function of the element), a gesture with no button
a `use('group/name')` where it acts.

## Steps, each testable on its own

1. **Hardware**: new tab, list moved out of step 2, bought ticks, copy and CSV. Branding changes in the header.
2. **Print**: plate sheet with nesting, selected plate, Printed group, single export button, plate options menu, export states. Remove `plateColors`.
3. **Assemble**: section rail, per-unit counter, section hardware.
4. **Design model**: stack-level footprint and roof, level inspector, no draft unit, migration of saved builds, first launch, hide what does not fit, backbones from the handles.
5. **Wide levels and loose parts**: "Across the width", footprint strip, loose parts in the rail.
6. **Paint tool**: filaments as brushes, role list, catalogue under the view, exceptions list, double-click to open.
7. **Drawers per module**: rules, `validate.js`, hardware and assembly counts, then placements measured with Blender, then the 3D view.

Steps 1 to 3 do not depend on the new Design model and can ship first.

## Keep

- The hard rules in CLAUDE.md: one HTML file, three.js only when the 3D view is shown, no USSA geometry in the repository, rebuild after any change in `src/` and check the page.
- `paintLines`, plate grouping, filament totals and the Bambu project keep following the colour choices.
- A build with no colour choices and one drawer per module must plan exactly as before: same files, same counts, same plates.
- Test with real files in Chrome or Firefox (Claude's built-in browser cannot pick a folder).

## Open points

- Store links: the table near l.1507 of `src/template.html` holds upstream's affiliate short links (`link.amazon/…`). There is no tag to strip. Either replace each with the plain product page or drop the links: ask the user which.
- Roof on a pair of side-by-side modules, and the heavyweight roofs' limits by width: keep today's rules (`roofOf`, `normalize`), nothing was redesigned.
- ~~On XL, a level taller than 1F has to become S + M side by side.~~ Settled by the files (2026-11-12): every XL and
  XL² piece exists in 1F only (drawer module, box, front, case body, case front, backbone, wall mount, pegboard
  attachments; there is no XL 2F or 4F file anywhere in the download), so an XL width taller than 1F can only be an S
  and an M side by side, the same height. The page does that: an XL or XL² level set to 2F or 4F becomes S + M with
  the unit's options, and says so (toast); "Across the width" back to XL or XL² makes the level 1F again.
- The mockups do not show the picker for a custom bed size, nor the "What's new" dialog: keep them as they are.

## Later (not now)

- Assemble: a short animated GIF for each action (a drawer slid in, a latch fitted, a bolt driven), next to its step. Asked by the user on 2026-11-11; the 3D view in Assemble (2026-12-01) shows each step's parts coming in, which covers most of it.
