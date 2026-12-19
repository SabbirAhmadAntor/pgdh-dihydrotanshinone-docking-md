import sys
import numpy as np

xvg_path, out_path = sys.argv[1], sys.argv[2]

rows = []
for line in open(xvg_path):
    if line.startswith(("#", "@")):
        continue
    parts = line.split()
    if parts:
        rows.append([float(x) for x in parts])
arr = np.array(rows)
t = arr[:, 0]
coords = arr[:, 1:].reshape(len(t), -1, 3)  # (n_frames, 8, 3)

rmsd = np.zeros(len(t))
for i, pts in enumerate(coords):
    c = pts.mean(axis=0)
    p = pts - c
    _, _, Vt = np.linalg.svd(p)
    normal = Vt[2]
    dist = p @ normal
    rmsd[i] = np.sqrt(np.mean(dist ** 2))

with open(out_path, "w") as f:
    f.write("# time(ps) planarity_rmsd(nm)\n")
    for ti, ri in zip(t, rmsd):
        f.write(f"{ti:.18e} {ri:.18e}\n")
