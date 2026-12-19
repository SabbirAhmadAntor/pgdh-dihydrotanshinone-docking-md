import numpy as np

STRUCTS = {
    "9PFL": "receptor/protein_A_prep.pdb",
    "9PFM": "receptor/9PFM/protein_A_prep.pdb",
    "8CVN": "receptor/8CVN/protein_A_prep.pdb",
}

POSES = {
    "9PFL": "poses/dihydrotanshinone_I_top1.pdbqt",
    "9PFM": "poses/9PFM/dihydrotanshinone_I_top1.pdbqt",
    "8CVN": "poses/8CVN/dihydrotanshinone_I_top1.pdbqt",
}

REFERENCE = "9PFL"


def read_ca_by_resnum(path):
    d = {}
    for l in open(path):
        if not (l.startswith("ATOM") or l.startswith("HETATM")):
            continue
        name = l[12:16].strip()
        if name != "CA":
            continue
        resnum = int(l[22:26])
        x, y, z = float(l[30:38]), float(l[38:46]), float(l[46:54])
        d[resnum] = np.array([x, y, z])
    return d


def read_pose_heavy_atoms(path):
    atoms = []
    for l in open(path):
        if l.startswith("MODEL"):
            model = int(l.split()[1])
            if model != 1:
                break
        if l.startswith("ATOM") or l.startswith("HETATM"):
            atype = l[76:78].strip()
            if atype in ("H", "HD"):
                continue
            x, y, z = float(l[30:38]), float(l[38:46]), float(l[46:54])
            atoms.append(np.array([x, y, z]))
        if l.startswith("ENDMDL"):
            break
    return np.array(atoms)


def kabsch(mobile, reference):
    # returns R, t such that reference ~= mobile @ R.T + t
    mobile_c = mobile - mobile.mean(axis=0)
    ref_c = reference - reference.mean(axis=0)
    H = mobile_c.T @ ref_c
    U, S, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1, 1, d])
    R = Vt.T @ D @ U.T
    t = reference.mean(axis=0) - R @ mobile.mean(axis=0)
    return R, t


ca_sets = {name: read_ca_by_resnum(path) for name, path in STRUCTS.items()}
common_resnums = set(ca_sets[REFERENCE].keys())
for name in STRUCTS:
    common_resnums &= set(ca_sets[name].keys())
common_resnums = sorted(common_resnums)
print(f"Common CA residues across all three structures: {len(common_resnums)}")

ref_coords = np.array([ca_sets[REFERENCE][r] for r in common_resnums])

transformed_poses = {}
for name in STRUCTS:
    pose_coords = read_pose_heavy_atoms(POSES[name])
    if name == REFERENCE:
        transformed_poses[name] = pose_coords
        rmsd_fit = 0.0
    else:
        mobile_coords = np.array([ca_sets[name][r] for r in common_resnums])
        R, t = kabsch(mobile_coords, ref_coords)
        # backbone superposition fit quality
        fitted = mobile_coords @ R.T + t
        rmsd_fit = np.sqrt(((fitted - ref_coords) ** 2).sum(axis=1).mean())
        transformed_poses[name] = pose_coords @ R.T + t
    print(f"{name}: backbone superposition CA-RMSD onto {REFERENCE} = {rmsd_fit:.3f} A "
          f"({len(pose_coords)} ligand heavy atoms)")

print()
names = list(STRUCTS.keys())
print("Pairwise DHT-I top-pose heavy-atom RMSD after backbone superposition (A):")
header = "        " + "".join(f"{n:>8}" for n in names)
print(header)
for n1 in names:
    row = f"{n1:>8}"
    for n2 in names:
        a, b = transformed_poses[n1], transformed_poses[n2]
        if a.shape != b.shape:
            row += f"{'N/A':>8}"
            continue
        d = np.sqrt(((a - b) ** 2).sum(axis=1).mean())
        row += f"{d:8.3f}"
    print(row)
