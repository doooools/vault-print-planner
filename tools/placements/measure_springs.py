"""A drawer lock's two springs (01. DRAWERS/07. Universal/Springs.stl), measured on the files (numpy, no Blender).

  VAULT_RENDER=<Vault download or its decimated copy> python -I measure_springs.py <stl-placements.json>

Adds both springs to every drawer|* unit and to each of its layouts, one pair per key joint (key, key_left, key_d0…),
other parts untouched (an earlier run's springs are replaced). Measured on the fronts S1F, S2F, M1F, L1F, L4F and
XL Facade 1F (Dols's download of 2026-10-21) and on the key:
- every front has the same lock pocket behind the key: a recess 5.26 mm deep (its floor 5.70 mm into the front, the
  front's back face at z = 0) and two bolt bosses, r 6.80, at the key's axis ± 51.50 mm along x, level with it
  (the bosses of the M4 × 14 bolts that fix the front to the box, Drawer Assembly 6/8);
- each spring (Drawer Assembly 2/8) is a 5.16 mm zigzag 37 mm tall with, at its outer end, a half-round notch of the
  bosses' radius (6.80) and, at the other end, a finger 36.83 mm from the notch's centre; one face is flat (the
  printed one, 1,051 mm² against 325 on the other): "flat side up", towards the box;
- so each spring lies in the recess, its notch round a boss, flat face 0.54 mm from the front's back face (it fills
  the recess), its finger towards the key;
- the key's flange (r 17.0 at the spring's height, behind the front) meets the finger 2.3 mm before its free end:
  fitted, the spring is pressed 6.3 % shorter. The matrix holds that pressed length (a scale along the spring),
  `spring` gives what the page needs to show it pressed in Assemble: [axis (unit frame), notch centre (unit frame),
  scale fitted] (the free spring is the matrix with the scale undone along the axis, about the notch).
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vault_geom as vg  # noqa: E402
import hw_geom as hg  # noqa: E402
from measure_column import mat  # noqa: E402

SPRINGS = "01. DRAWERS/07. Universal/Springs.stl"
KEYS = ("01. DRAWERS/07. Universal/Key (Turn On Supports).stl", "01. DRAWERS/07. Universal/Hidden Key (Turn On Supports).stl")
BOSS_X, BOSS_R = 51.50, 6.80      # bosses either side of the key's axis (every front)
FLOOR, BACK = 5.70, 0.44          # the recess's floor and the bosses' tops, mm into the front from its back face
FLANGE = 16.99                    # the key's flange, its x reach at the spring's height and level (key closed)


def circle(p):
    A = np.c_[2 * p[:, 0], 2 * p[:, 1], np.ones(len(p))]
    cx, cy, k = np.linalg.lstsq(A, (p[:, :2] ** 2).sum(1), rcond=None)[0]
    return cx, cy, float(np.sqrt(k + cx * cx + cy * cy))


def spring_shapes():
    """Each piece: bbox centre (file), notch centre (file, x y), unit direction notch -> finger (file, x y), finger
    reach from the notch's centre, the flat face's z."""
    rng = np.random.default_rng(0)
    out = []
    for t in vg.pieces(hg.file_tris(SPRINGS)):
        P = np.unique(t.reshape(-1, 3).round(4), axis=0)
        # the notch is at one end of the spring's length (its bbox's long side), round as the bosses
        k = int(np.argmax(np.ptp(P[:, :2], 0)))
        lo, hi = P[:, k].min(), P[:, k].max()
        Q = P[(P[:, k] < lo + 0.3 * (hi - lo)) | (P[:, k] > hi - 0.3 * (hi - lo))]
        best = None
        for _ in range(6000):
            s = Q[rng.choice(len(Q), 3, replace=False)]
            try:
                cx, cy, r = circle(s)
            except np.linalg.LinAlgError:
                continue
            if not 6.5 < r < 7.1:
                continue
            inl = np.abs(np.hypot(Q[:, 0] - cx, Q[:, 1] - cy) - r) < 0.02
            if best is None or inl.sum() > best.sum():
                best = inl
        cx, cy, r = circle(Q[best])
        c = vg.piece_centre(t)
        d = np.array([c[0] - cx, c[1] - cy])
        d = d / np.linalg.norm(d)
        reach = float(((P[:, :2] - [cx, cy]) @ d).max())
        out.append({"c": c, "n": np.array([cx, cy]), "r": r, "d": d, "reach": reach, "z0": float(P[:, 2].min()),
                    "thick": float(np.ptp(P[:, 2]))})
    return sorted(out, key=lambda s: s["c"][1])


def pair(springs, O, tags, group):
    """The two springs round the bosses either side of the key's axis O (unit frame)."""
    parts = []
    for sp, side in zip(springs, (-1.0, 1.0)):
        want = np.array([-side, 0.0])                     # finger towards the key
        a = np.arctan2(want[1], want[0]) - np.arctan2(sp["d"][1], sp["d"][0])
        c, s = np.cos(a), np.sin(a)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        boss = np.array([O[0] + side * BOSS_X, O[1], O[2] + FLOOR - sp["thick"]])
        t = boss - R @ np.array([sp["n"][0], sp["n"][1], sp["z0"]])
        fit = (BOSS_X - FLANGE) / sp["reach"]               # pressed by the key's flange
        ax = np.array([-side, 0.0, 0.0])
        S = np.eye(3) + (fit - 1) * np.outer(ax, ax)        # about the notch's centre, along the spring
        at = np.array([boss[0], boss[1], O[2] + (FLOOR + BACK) / 2])
        M = S @ R
        T = S @ (t - at) + at
        o = {"piece": [round(float(v), 3) for v in sp["c"]], **tags,
             "spring": [*ax.tolist(), *[round(float(v), 3) for v in at], round(float(fit), 4)]}
        parts.append([SPRINGS, "accent", group, mat(M, T), o])
    return parts


def springs_for(parts, joints, springs):
    """A pair per key joint, tagged as that key is (drawer, side) and in its group."""
    out, seen = [], set()
    for p in parts:
        o = p[4] if len(p) > 4 else {}
        j = o.get("joint")
        if p[0] not in KEYS or not j or j in seen or j not in joints:
            continue
        seen.add(j)
        tags = {k: o[k] for k in ("drawer", "side") if k in o}
        out += pair(springs, joints[j]["turn"]["origin"], tags, p[2])
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    path = sys.argv[1]
    pl = json.load(open(path, encoding="utf-8"))
    sp = spring_shapes()
    for s in sp:
        print("spring", s["c"].round(2).tolist(), "notch", s["n"].round(3).tolist(), "r", round(s["r"], 3),
              "reach", round(s["reach"], 2), "thick", round(s["thick"], 2))
    n = 0
    for key, u in pl["units"].items():
        if not key.startswith("drawer|"):
            continue
        u["parts"] = [p for p in u["parts"] if p[0] != SPRINGS]
        add = springs_for(u["parts"], u["motion"]["joints"], sp)
        u["parts"] += add
        for name, lay in (u.get("layouts") or {}).items():
            lay["parts"] = [p for p in lay["parts"] if p[0] != SPRINGS]
            joints = {**u["motion"]["joints"], **((lay.get("motion") or {}).get("joints") or {})}
            for d in lay.get("drawers") or []:
                joints.update((d.get("motion") or {}).get("joints") or {})
            lay["parts"] += springs_for(lay["parts"], joints, sp)
        n += 1
        if key in ("drawer|S|3|1", "drawer|L2|3|2"):
            print(key, len(add), "springs")
    print(n, "drawer units")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(pl, f, ensure_ascii=False, separators=(",", ":"))
