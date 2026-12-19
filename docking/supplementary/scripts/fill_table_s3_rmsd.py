"""
Fills in the per-seed RMSD-to-consensus column of Table S3, using the exact
same read_pdbqt_model_atoms() and rmsd() functions already defined in
seed_robustness_analysis.py, applied to the same 15 already-existing seed
pose files per structure. This does not re-dock or re-derive anything new;
it only prints a value (rmsd_mat[consensus_idx, i]) that the original script
already computed internally but did not print for every i.
"""
import sys
sys.path.insert(0, "scripts")
from seed_robustness_analysis import (
    STRUCTS, SEEDS, read_pdbqt_model_atoms, rmsd, CLUSTER_CUTOFF
)
import numpy as np

for name, cfg in STRUCTS.items():
    poses = []
    for seed in SEEDS:
        pose_path = f"{cfg['seed_dir']}/seed_{seed}.pdbqt"
        poses.append(read_pdbqt_model_atoms(pose_path, model=1))

    n = len(SEEDS)
    rmsd_mat = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            d = rmsd(poses[i], poses[j])
            rmsd_mat[i, j] = rmsd_mat[j, i] = d

    neighbor_counts = (rmsd_mat <= CLUSTER_CUTOFF).sum(axis=1)
    consensus_idx = int(np.argmax(neighbor_counts))
    consensus_seed = SEEDS[consensus_idx]

    print(f"=== {name} (consensus = seed {consensus_seed}) ===")
    for i, seed in enumerate(SEEDS):
        d = rmsd_mat[consensus_idx, i]
        print(f"  seed {seed:>2}: RMSD to consensus = {d:.3f} A")
    print()
