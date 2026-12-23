"""Stand every runner stopper through its module's side wall (README "Runners").

  python -I fix_stoppers.py <placements.json> <vault download> [--check]

The stopper is a snap-in plug: a countersunk stadium head (17.9 x 7.7 mm, 0.8 mm deep) and a split body (16.5 x 6.4 mm,
its two prongs flaring to 7.1 mm at the tip), 8.2 mm long; the file has its axis along z, head down. It goes through
the module's side hole (16.7 x 6.3 mm, countersunk on the outside) from outside, head in the countersink, prongs
through the 3 mm wall and into the slot of the runner guide's outer wall. The first recipes laid it flat (its axis
up, head down, 0.29 mm behind the hole); this turns each one a quarter turn about the unit's z axis (the depth), head
outwards, keeps its outer face where it was (0.16 mm inside the module's side) and centres it on the hole (0.29 mm
forward). The recipes (make_recipes.py, make_recipe_L.py) place it so now. Stoppers already standing are left alone.
"""
import json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vault_geom as vg  # noqa: E402

STOPPER = "01. DRAWERS/07. Universal/Runners/Runner Stopper.stl"
FORWARD = 0.29   # mm: the old placement's offset behind the hole's centre


def corners(lo, hi):
    return np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])


def fix(pl, download):
    P = vg.read_stl(os.path.join(download, STOPPER)).reshape(-1, 3)
    C = corners(P.min(0), P.max(0))   # the matrices only permute axes: the vertices' box turns with them
    done = kept = 0
    for unit in pl["units"].values():
        for p in unit["parts"]:
            if p[0] != STOPPER:
                continue
            m = np.array(p[3], float).reshape(3, 4)
            A, t = m[:, :3], m[:, 3]
            axis = A @ [0, 0, 1]
            if abs(axis[1]) < 0.5:
                kept += 1
                continue
            B = C @ A.T + t
            lo, hi = B.min(0), B.max(0)
            # which way its wall's outside is: the old recipes turned the left one half a turn about the vertical, so
            # the file's x tells (not the side of the unit: an L²'s middle wall holds the left drawer's at x < 0)
            s = 1.0 if A[0, 0] > 0 else -1.0
            # a quarter turn about z taking the head (file -z, now -y) outwards (+x on the right, -x on the left)
            c = s * axis[1]                               # Rz(90 deg * c): y -> -c x, the head (-y) -> c x
            Rz = np.array([[0, -c, 0], [c, 0, 0], [0, 0, 1]], float)
            A2 = Rz @ A
            B2 = C @ A2.T
            lo2, hi2 = B2.min(0), B2.max(0)
            t2 = np.array([
                (hi[0] - hi2[0]) if s > 0 else (lo[0] - lo2[0]),        # the outer face stays
                (lo[1] + hi[1]) / 2 - (lo2[1] + hi2[1]) / 2,            # same height
                (lo[2] + hi[2]) / 2 + FORWARD - (lo2[2] + hi2[2]) / 2,  # centred on the hole
            ])
            head = A2 @ [0, 0, -1]
            assert round(head[0]) == s, (p, head)
            p[3] = [round(float(v), 3) for v in np.hstack([A2, t2[:, None]]).ravel()]
            p[3] = [0.0 if v == 0 else v for v in p[3]]
            done += 1
    return done, kept


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    pl = json.load(open(a[0], encoding="utf-8"))
    done, kept = fix(pl, a[1])
    print(f"{done} stoppers stood up, {kept} already standing")
    if "--check" not in sys.argv and done:
        with open(a[0], "w", encoding="utf-8", newline="\n") as f:
            json.dump(pl, f, ensure_ascii=False, separators=(",", ":"))
