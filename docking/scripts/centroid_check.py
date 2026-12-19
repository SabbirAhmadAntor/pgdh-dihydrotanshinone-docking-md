import numpy as np
from cross_conformation_rmsd import STRUCTS, POSES, REFERENCE, read_ca_by_resnum, read_pose_heavy_atoms, kabsch

ca_sets = {name: read_ca_by_resnum(path) for name, path in STRUCTS.items()}
common_resnums = set(ca_sets[REFERENCE].keys())
for name in STRUCTS:
    common_resnums &= set(ca_sets[name].keys())
common_resnums = sorted(common_resnums)
ref_coords = np.array([ca_sets[REFERENCE][r] for r in common_resnums])

transformed_poses = {}
for name in STRUCTS:
    pose_coords = read_pose_heavy_atoms(POSES[name])
    if name == REFERENCE:
        transformed_poses[name] = pose_coords
    else:
        mobile_coords = np.array([ca_sets[name][r] for r in common_resnums])
        R, t = kabsch(mobile_coords, ref_coords)
        transformed_poses[name] = pose_coords @ R.T + t

names = list(STRUCTS.keys())
print("Centroid positions (after backbone superposition, common frame):")
for name in names:
    c = transformed_poses[name].mean(axis=0)
    print(f"  {name}: {c}")

print()
print("Pairwise centroid-to-centroid distance (translation only, no reorientation):")
for i, n1 in enumerate(names):
    for n2 in names[i+1:]:
        c1 = transformed_poses[n1].mean(axis=0)
        c2 = transformed_poses[n2].mean(axis=0)
        print(f"  {n1} vs {n2}: {np.linalg.norm(c1 - c2):.3f} A")
