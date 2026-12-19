import re
import numpy as np

KEY_CONTACTS = {138: "Ser138", 151: "Tyr151", 155: "Lys155", 185: "Phe185", 217: "Tyr217"}
CONTACT_CUTOFF = 4.0
CLUSTER_CUTOFF = 2.0  # Angstrom, for "within 2 A of consensus"

STRUCTS = {
    "9PFL": {
        "receptor_protein": "receptor/protein_A_prep.pdb",
        "seed_dir": "seed_robustness/9PFL",
        "reported_top1": "poses/dihydrotanshinone_I_top1.pdbqt",
        "reported_affinity": -8.94,
    },
    "9PFM": {
        "receptor_protein": "receptor/9PFM/protein_A_prep.pdb",
        "seed_dir": "seed_robustness/9PFM",
        "reported_top1": "poses/9PFM/dihydrotanshinone_I_top1.pdbqt",
        "reported_affinity": -9.56,
    },
    "8CVN": {
        "receptor_protein": "receptor/8CVN/protein_A_prep.pdb",
        "seed_dir": "seed_robustness/8CVN",
        "reported_top1": "poses/8CVN/dihydrotanshinone_I_top1.pdbqt",
        "reported_affinity": -10.5,
    },
}

SEEDS = list(range(1, 16))


def parse_top_affinity(log_path):
    text = open(log_path).read()
    m = re.search(r"-----\+------------\+----------\+----------\s*\n\s*1\s+(-?\d+\.?\d*)", text)
    if not m:
        raise RuntimeError(f"could not parse affinity from {log_path}")
    return float(m.group(1))


def read_pdbqt_model_atoms(path, model=1):
    atoms = []
    in_model = (model == 1)
    started = False
    with open(path) as f:
        for line in f:
            if line.startswith("MODEL"):
                current = int(line.split()[1])
                in_model = (current == model)
                started = True
                continue
            if line.startswith("ENDMDL"):
                if in_model and started:
                    break
                continue
            if started and not in_model:
                continue
            if line.startswith("ATOM") or line.startswith("HETATM"):
                atype = line[76:78].strip()
                if atype in ("H", "HD"):
                    continue
                x, y, z = float(line[30:38]), float(line[38:46]), float(line[46:54])
                atoms.append(np.array([x, y, z]))
    return np.array(atoms)


def rmsd(a, b):
    return np.sqrt(((a - b) ** 2).sum(axis=1).mean())


def read_protein_heavy_atoms_by_residue(path, chain, resi):
    atoms = []
    with open(path) as f:
        for line in f:
            if not (line.startswith("ATOM") or line.startswith("HETATM")):
                continue
            if line[21] != chain:
                continue
            try:
                this_resi = int(line[22:26])
            except ValueError:
                continue
            if this_resi != resi:
                continue
            name = line[12:16].strip()
            if name.startswith("H") or name in ("H",):
                # crude element guess from column 76-78 if present, else skip pure H
                pass
            elem = line[76:78].strip() if len(line) >= 78 else name[0]
            if elem == "H":
                continue
            x, y, z = float(line[30:38]), float(line[38:46]), float(line[46:54])
            atoms.append(np.array([x, y, z]))
    return atoms


def min_dist_to_residue(ligand_atoms, residue_atoms):
    best = None
    for la in ligand_atoms:
        for ra in residue_atoms:
            d = np.linalg.norm(la - ra)
            if best is None or d < best:
                best = d
    return best


report_lines = []

for name, cfg in STRUCTS.items():
    report_lines.append(f"=== {name} ===")

    affinities = []
    poses = []
    for seed in SEEDS:
        log_path = f"{cfg['seed_dir']}/seed_{seed}.log"
        pose_path = f"{cfg['seed_dir']}/seed_{seed}.pdbqt"
        aff = parse_top_affinity(log_path)
        atoms = read_pdbqt_model_atoms(pose_path, model=1)
        affinities.append(aff)
        poses.append(atoms)

    affinities = np.array(affinities)
    mean_a, std_a, min_a, max_a = affinities.mean(), affinities.std(ddof=1), affinities.min(), affinities.max()
    report_lines.append(
        f"Affinity across {len(SEEDS)} seeds: mean {mean_a:.3f}, sd {std_a:.3f}, "
        f"range [{min_a:.3f}, {max_a:.3f}] kcal/mol"
    )
    for seed, aff in zip(SEEDS, affinities):
        report_lines.append(f"  seed {seed:>2}: {aff:.3f} kcal/mol")

    # pairwise RMSD matrix
    n = len(SEEDS)
    rmsd_mat = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            d = rmsd(poses[i], poses[j])
            rmsd_mat[i, j] = rmsd_mat[j, i] = d

    neighbor_counts = (rmsd_mat <= CLUSTER_CUTOFF).sum(axis=1)  # includes self (diag=0)
    consensus_idx = int(np.argmax(neighbor_counts))
    consensus_seed = SEEDS[consensus_idx]
    cluster_members = [SEEDS[i] for i in range(n) if rmsd_mat[consensus_idx, i] <= CLUSTER_CUTOFF]
    max_pairwise = rmsd_mat.max()
    max_from_consensus = rmsd_mat[consensus_idx].max()

    report_lines.append(
        f"Dominant cluster: consensus = seed {consensus_seed} (affinity "
        f"{affinities[consensus_idx]:.3f}); {len(cluster_members)} of {n} seeds "
        f"within {CLUSTER_CUTOFF} A of it: {cluster_members}"
    )
    report_lines.append(
        f"Spread within the 15 poses: max distance from consensus = "
        f"{max_from_consensus:.3f} A; max pairwise RMSD among all 15 = {max_pairwise:.3f} A"
    )

    # RMSD of consensus pose to the previously-reported top pose (seed 42 run)
    reported_atoms = read_pdbqt_model_atoms(cfg["reported_top1"], model=1)
    consensus_atoms = poses[consensus_idx]
    rmsd_to_reported = rmsd(consensus_atoms, reported_atoms)
    report_lines.append(
        f"RMSD of consensus pose to previously reported top pose (seed 42, "
        f"affinity {cfg['reported_affinity']}): {rmsd_to_reported:.3f} A"
    )

    # contact check on the consensus pose
    contact_report = []
    for resi, label in KEY_CONTACTS.items():
        res_atoms = read_protein_heavy_atoms_by_residue(cfg["receptor_protein"], "A", resi)
        d = min_dist_to_residue(consensus_atoms, res_atoms)
        kept = d <= CONTACT_CUTOFF
        contact_report.append(f"{label}: {'kept' if kept else 'LOST'} (min {d:.2f} A)")
    report_lines.append("Key contacts in consensus pose: " + "; ".join(contact_report))
    report_lines.append("")

with open("seed_robustness/seed_robustness_report.txt", "w") as f:
    f.write("\n".join(report_lines))

print("\n".join(report_lines))
