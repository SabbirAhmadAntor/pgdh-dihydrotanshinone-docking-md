import sys
import math

receptor_pdb = "receptor/protein_A_prep.pdb"  # protein only, for residue contact mapping
ligand_pdb = sys.argv[1]
cutoff = 4.0

KEY_RESIDUES = {("SER", 138), ("TYR", 151), ("LYS", 155), ("PHE", 185), ("TYR", 217)}

def read_atoms(path, hetatm_ok=True):
    atoms = []
    for l in open(path):
        rec = l[:6].strip()
        if rec not in ("ATOM", "HETATM"):
            continue
        if rec == "HETATM" and not hetatm_ok:
            continue
        resname = l[17:20].strip()
        resnum = int(l[22:26])
        chain = l[21]
        x, y, z = float(l[30:38]), float(l[38:46]), float(l[46:54])
        elem = l[76:78].strip() if len(l) >= 78 else l[12:16].strip()[0]
        atoms.append((resname, chain, resnum, elem, (x, y, z)))
    return atoms

prot_atoms = read_atoms(receptor_pdb)
lig_atoms = read_atoms(ligand_pdb)

contacts = {}  # (resname, resnum) -> min distance
for resname, chain, resnum, elem, pcoord in prot_atoms:
    if elem == "H":
        continue
    key = (resname, resnum)
    for lresname, lchain, lresnum, lelem, lcoord in lig_atoms:
        if lelem == "H":
            continue
        d = math.dist(pcoord, lcoord)
        if d <= cutoff:
            if key not in contacts or d < contacts[key]:
                contacts[key] = d

print(f"Residues with any atom within {cutoff} A of ligand ({ligand_pdb}):")
for (resname, resnum), d in sorted(contacts.items(), key=lambda kv: kv[1]):
    flag = " <-- KEY RESIDUE" if (resname, resnum) in KEY_RESIDUES else ""
    print(f"  {resname}{resnum:<5} min_dist={d:.2f} A{flag}")

print()
print("Key-residue contact summary:")
for resname, resnum in sorted(KEY_RESIDUES, key=lambda x: x[1]):
    hit = (resname, resnum) in contacts
    d = contacts.get((resname, resnum))
    status = f"CONTACT (min {d:.2f} A)" if hit else "no contact within 4 A"
    print(f"  {resname}{resnum}: {status}")
