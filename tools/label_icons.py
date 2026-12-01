"""Icons for the drawer and case labels -> src/label-icons.json

The labels' icons are Lucide's (lucide.dev, ISC licence, the copyright notice is kept in the JSON and in the page's
About; the package's LICENSE is kept as src/label-icons-LICENSE.txt). Lucide draws with a 2-unit stroke on a 24-unit grid; a label is printed, so each icon is turned here into
filled outlines: every path, circle, line… is flattened, thickened by half the stroke (round ends and corners, as
Lucide draws them) and all of it merged into polygons with their holes. The page fills those outlines on the 3D
view's label (a canvas) and extrudes them with the text in Print's exports, like a font's glyphs.

The stroke is 2.4 units, not Lucide's 2: on a 9 mm icon (6 mm letters) that is 0.9 mm, two lines of a 0.4 mm nozzle.

usage:
  python -I tools/label_icons.py LUCIDE_ICONS_DIR src/label-icons.json
  (LUCIDE_ICONS_DIR: the icons/ folder of the npm package lucide-static, version VERSION below:
   npm pack lucide-static@1.85.0 && tar xzf lucide-static-1.85.0.tgz → package/icons)
needs: pip install shapely svgelements
"""
import json, sys
from pathlib import Path

from shapely.geometry import LineString, Point, MultiPolygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from svgelements import SVG, Shape, Path as SPath, Close, Move

VERSION = "lucide-static 1.85.0"
STROKE = 2.4
# id (kept in design files: never rename one), Lucide's file, the name the page shows. Things kept in a Vault first.
ICONS = [
    ("screw", "screw", "Screws"), ("nut", "bolt", "Nuts and bolts"), ("magnet", "magnet", "Magnets"),
    ("screwdriver", "screwdriver", "Screwdrivers"), ("wrench", "wrench", "Wrenches"), ("hammer", "hammer", "Hammer"),
    ("drill", "drill", "Drill"), ("cog", "cog", "Gears, spare parts"), ("ruler", "ruler", "Measuring"),
    ("scissors", "scissors", "Scissors"), ("spool", "spool", "Filament"), ("printer", "printer-3d", "3D printer"),
    ("zap", "zap", "Electronics"), ("cpu", "cpu", "Chips"), ("cable", "cable", "Cables"), ("plug", "plug", "Plugs"),
    ("usb", "usb", "USB"), ("battery", "battery", "Batteries"), ("bulb", "lightbulb", "Bulbs"),
    ("brush", "paintbrush", "Painting"), ("pencil", "pencil", "Pens"), ("clip", "paperclip", "Office"),
    ("tag", "tag", "Tags"), ("key", "key", "Keys"), ("box", "package", "Boxes"), ("puzzle", "puzzle", "Games"),
    ("pill", "pill", "Medicine"), ("drop", "droplet", "Glue, liquids"), ("flame", "flame", "Heat"),
    ("leaf", "sprout", "Garden"), ("heart", "heart", "Heart"), ("star", "star", "Star"),
    ("alert", "triangle-alert", "Warning"),
]
STEP = 0.25  # flattening step along curves, grid units


def outline(svg_file):
    """The icon's strokes as one shapely geometry, filled"""
    svg = SVG.parse(str(svg_file))
    lines = []
    for el in svg.elements():
        if not isinstance(el, Shape):
            continue
        p = SPath(el) if not isinstance(el, SPath) else el
        p = p.reify()
        for sub in p.as_subpaths():
            sub = SPath(sub)
            pts, closed = [], False
            for seg in sub:
                if isinstance(seg, Move):
                    pts.append((seg.end.x, seg.end.y)); continue
                if isinstance(seg, Close):
                    closed = True
                n = max(1, int(seg.length() / STEP + 0.999)) if seg.start is not None and seg.end is not None else 1
                for k in range(1, n + 1):
                    q = seg.point(k / n)
                    pts.append((q.x, q.y))
            if len(pts) == 1 or (len(pts) == 2 and pts[0] == pts[1]):
                lines.append(Point(pts[0]).buffer(STROKE / 2, quad_segs=8)); continue
            if closed and pts[0] != pts[-1]:
                pts.append(pts[0])
            lines.append(LineString(pts).buffer(STROKE / 2, quad_segs=8, cap_style="round", join_style="round"))
    g = unary_union(lines).simplify(0.03)
    return g


def path_of(g):
    polys = list(g.geoms) if isinstance(g, MultiPolygon) else [g]
    out = []
    for p in polys:
        p = orient(p)
        for ring in [p.exterior, *p.interiors]:
            c = list(ring.coords)[:-1]
            out.append("M" + "L".join(f"{x:.2f} {y:.2f}".replace(".00", "") for x, y in c) + "Z")
    return "".join(out)


def main(src, dst):
    src = Path(src)
    icons = []
    for id_, file, name in ICONS:
        g = outline(src / f"{file}.svg")
        minx, miny, maxx, maxy = g.bounds
        icons.append([id_, name, path_of(g)])
        print(f"{id_:12} {file:14} {len(path_of(g)):6} chars  {minx:5.1f} {miny:5.1f} {maxx:5.1f} {maxy:5.1f}")
    doc = {"source": VERSION + " (lucide.dev), ISC licence: Copyright (c) Lucide Icons and Contributors; "
                     "strokes thickened to %.1f units and filled by tools/label_icons.py" % STROKE,
           "box": [-STROKE / 2, -STROKE / 2, 24 + STROKE / 2, 24 + STROKE / 2], "icons": icons}
    Path(dst).write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(icons)} icons, {Path(dst).stat().st_size} bytes")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
