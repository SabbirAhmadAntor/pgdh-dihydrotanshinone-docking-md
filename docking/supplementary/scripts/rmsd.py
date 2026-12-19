import sys
import numpy as np

def read_pdbqt_atoms(path, model=1):
    atoms = []
    in_model = (model == 1)
    current_model = 1
    with open(path) as f:
        for line in f:
            if line.startswith("MODEL"):
                current_model = int(line.split()[1])
                in_model = (current_model == model)
                continue
            if line.startswith("ENDMDL"):
                continue
            if not in_model:
                continue
            if line.startswith("ATOM") or line.startswith("HETATM"):
                name = line[12:16].strip()
                x, y, z = float(line[30:38]), float(line[38:46]), float(line[46:54])
                atype = line[76:78].strip()
                atoms.append((name, atype, np.array([x, y, z])))
    return atoms

ref_path = sys.argv[1]      # crystal_ligand.pdbqt (reference / input pose)
pose_path = sys.argv[2]     # redocked poses file
model = int(sys.argv[3]) if len(sys.argv) > 3 else 1

ref_atoms = read_pdbqt_atoms(ref_path, model=1)
pose_atoms = read_pdbqt_atoms(pose_path, model=model)

# drop hydrogens (H, HD) - heavy atom RMSD
ref_heavy = [a for a in ref_atoms if a[1] not in ("H", "HD")]
pose_heavy = [a for a in pose_atoms if a[1] not in ("H", "HD")]

print(f"ref heavy atoms: {len(ref_heavy)}, pose heavy atoms: {len(pose_heavy)}")
assert len(ref_heavy) == len(pose_heavy), "Atom count mismatch!"

diffs = np.array([r[2] - p[2] for r, p in zip(ref_heavy, pose_heavy)])
rmsd = np.sqrt((diffs ** 2).sum(axis=1).mean())
print(f"Heavy-atom RMSD (model {model} vs crystal pose): {rmsd:.3f} A")
