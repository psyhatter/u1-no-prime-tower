"""Render two sliced G-code files side by side, coloured by filament, with their filament use.

Usage: python3 render_compare.py tower.gcode no_tower.gcode out.png
Needs matplotlib and numpy. Assumes relative extrusion (M83) and 1.75 mm PLA
when it converts extrusion to grams.
"""
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection

COLOURS = ["#E8332A", "#2B2B2B", "#FFFFFF", "#F2D22E"]
DENSITY = 1.24 * 3.14159 * 1.75 ** 2 / 4 / 1000  # g per mm of 1.75 mm PLA


def read(path):
    segs, cols = [], []
    use = {"model": 0.0, "tower": 0.0, "purge": 0.0}
    x = y = z = 0.0
    tool, role, tower, purge = 0, "", False, False
    for line in open(path):
        if line.startswith(";TYPE:"):
            role = line[6:].strip()
        elif line.startswith("; WIPE_TOWER_START"):
            tower = True
        elif line.startswith("; WIPE_TOWER_END"):
            tower = False
        elif line.startswith("; NO_TOWER_PURGE T"):
            purge = True
        elif line.startswith("; NO_TOWER_PURGE_END"):
            purge = False
        m = re.match(r"T(\d)\s*$", line)
        if m:
            tool = int(m.group(1))
        if not line.startswith(("G1 ", "G0 ")):
            continue
        nx, ny, nz, e = x, y, z, 0.0
        for k, v in re.findall(r"([XYZE])(-?[\d.]+)", line.split(";")[0]):
            if k == "X":
                nx = float(v)
            elif k == "Y":
                ny = float(v)
            elif k == "Z":
                nz = float(v)
            else:
                e = float(v)
        part = "tower" if tower or role == "Prime tower" else "purge" if purge else "model"
        use[part] += e * DENSITY
        if e > 0 and not purge and role not in ("", "Custom") and (nx, ny) != (x, y):
            segs.append(((x, y, z), (nx, ny, nz)))
            cols.append(COLOURS[tool % 4])
        x, y, z = nx, ny, nz
    return segs, cols, use


def main():
    tower, notower, out = sys.argv[1:4]
    fig = plt.figure(figsize=(12, 6.4), facecolor="white")
    panels = [(tower, "Stock: with a prime tower"), (notower, "This preset: no prime tower")]
    data = [read(p) for p, _ in panels]
    pts = [pt for segs, _, _ in data for seg in segs for pt in seg]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    side = max(hi[0] - lo[0], hi[1] - lo[1], hi[2]) / 2 * 0.8
    mid = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2]
    for i, ((_, title), (segs, cols, use)) in enumerate(zip(panels, data)):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d", facecolor="#D5DADF")
        ax.add_collection3d(Line3DCollection(segs, colors=cols, linewidths=0.25))
        ax.set_xlim(mid[0] - side, mid[0] + side)
        ax.set_ylim(mid[1] - side, mid[1] + side)
        ax.set_zlim(0, 2 * side)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=22, azim=-60)
        ax.set_axis_off()
        total = sum(use.values())
        waste = use["tower"] + use["purge"]
        what = "prime tower" if use["tower"] else "purge in the chute"
        ax.set_title("%s\n%.0f g in all, %.0f g of it %s" % (title, total, waste, what), fontsize=13, pad=4)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=0.9, wspace=0.02)
    fig.savefig(out, dpi=110, facecolor="white")


if __name__ == "__main__":
    main()
